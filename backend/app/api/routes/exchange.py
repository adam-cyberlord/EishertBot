"""
EISHERT BOT — Exchange Routes
Connect/disconnect Bybit, check balance, fetch market data.
API secrets are NEVER returned to the frontend.
Credentials are stored encrypted via the credentials service.
"""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.connection import get_db
from app.database.models import ExchangeAccount
from app.exchange.balance_sync import get_account_summary, sync_balance
from app.exchange.bybit import BybitClient
from app.exchange.market_data import fetch_all_tickers, fetch_current_price, run_full_analysis
from app.security.auth import get_current_user_id
from app.security.credentials import (
    get_bybit_client,
    save_credential,
    PROVIDER_BYBIT,
)
from app.security.encryption import mask_key

log = get_logger("exchange_routes")
router = APIRouter(prefix="/exchange", tags=["Exchange"])


class ConnectRequest(BaseModel):
    api_key: str
    api_secret: str
    is_testnet: bool = True
    label: Optional[str] = None


async def _get_active_account(db: AsyncSession, user_id: UUID) -> ExchangeAccount:
    result = await db.execute(
        select(ExchangeAccount).where(
            ExchangeAccount.user_id == user_id,
            ExchangeAccount.is_active == True,
        )
    )
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(
            status_code=404,
            detail="No active exchange account found. Configure Bybit in Settings → API Keys.",
        )
    return account


async def _get_public_client(db: AsyncSession, user_id: UUID) -> BybitClient:
    """Return an unauthenticated client for public market data endpoints."""
    result = await db.execute(
        select(ExchangeAccount).where(ExchangeAccount.user_id == user_id)
    )
    account = result.scalar_one_or_none()
    is_testnet = account.is_testnet if account else True
    return BybitClient("", "", is_testnet=is_testnet)


# ── Endpoints ─────────────────────────────────────────────────

@router.post("/connect")
async def connect_exchange(
    body: ConnectRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Connect a Bybit account: validates credentials, encrypts and stores them.
    Use Settings → API Keys & Integrations for the primary flow.
    This endpoint also works for direct API consumers.
    """
    # Test before saving
    client = BybitClient(
        api_key=body.api_key,
        api_secret=body.api_secret,
        is_testnet=body.is_testnet,
    )
    test_result = await client.test_connection()
    if not test_result.get("connected"):
        raise HTTPException(
            status_code=400,
            detail=f"Could not connect to Bybit: {test_result.get('error', 'Unknown error')}",
        )

    # Encrypt and persist via credentials service
    await save_credential(
        db,
        user_id=user_id,
        provider=PROVIDER_BYBIT,
        api_key=body.api_key,
        api_secret=body.api_secret,
        extra_config={"is_testnet": body.is_testnet},
        label=body.label or ("Bybit Testnet" if body.is_testnet else "Bybit Mainnet"),
    )

    # Create/update ExchangeAccount record
    result = await db.execute(select(ExchangeAccount).where(ExchangeAccount.user_id == user_id))
    for acct in result.scalars().all():
        acct.is_active = False

    account = ExchangeAccount(
        user_id=user_id,
        exchange="bybit",
        label=body.label or ("Bybit Testnet" if body.is_testnet else "Bybit Mainnet"),
        api_key_hint=mask_key(body.api_key),
        is_testnet=body.is_testnet,
        is_active=True,
        permissions=["read", "spot_trading"],
        connection_status="connected",
    )
    db.add(account)
    await db.commit()
    await db.refresh(account)

    # Immediate balance sync
    await sync_balance(db, account, client)

    log.info("exchange_connected", user_id=str(user_id), testnet=body.is_testnet)
    return {
        "connected": True,
        "exchange": "bybit",
        "is_testnet": body.is_testnet,
        "account_id": str(account.id),
        "label": account.label,
        "permissions": ["read", "spot_trading"],
        "api_key_hint": mask_key(body.api_key),
        "note": "Credentials encrypted and stored. Secret never returned to frontend.",
    }


@router.get("/status")
async def exchange_status(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await get_account_summary(db, user_id)


@router.post("/disconnect")
async def disconnect_exchange(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy import update
    await db.execute(
        update(ExchangeAccount)
        .where(ExchangeAccount.user_id == user_id)
        .values(is_active=False, connection_status="disconnected")
    )
    await db.commit()
    return {"message": "Exchange account disconnected."}


@router.get("/balance")
async def get_balance(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await get_account_summary(db, user_id)


@router.post("/balance/sync")
async def force_balance_sync(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Force an immediate balance sync using encrypted credentials."""
    account = await _get_active_account(db, user_id)
    client = await get_bybit_client(db, user_id)
    if not client:
        return {
            "synced": False,
            "message": "Bybit credentials not configured. Add them in Settings → API Keys.",
            "last_sync": account.last_connected.isoformat() if account.last_connected else None,
        }
    result = await sync_balance(db, account, client)
    return {"synced": True, **result}


@router.get("/market/ticker/{symbol}")
async def get_ticker(
    symbol: str,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    client = await _get_public_client(db, user_id)
    return await fetch_current_price(client, symbol.upper())


@router.get("/market/tickers")
async def get_all_tickers(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    client = await _get_public_client(db, user_id)
    return {"tickers": await fetch_all_tickers(client)}


@router.get("/market/analysis/{symbol}")
async def get_market_analysis(
    symbol: str,
    timeframe: str = "4h",
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    client = await _get_public_client(db, user_id)
    try:
        return await run_full_analysis(client, symbol.upper(), timeframe=timeframe)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
