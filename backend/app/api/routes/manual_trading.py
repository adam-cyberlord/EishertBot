"""
EISHERT BOT — Manual Trading Routes
Validate and submit manual buy/sell orders independently of the AI.
"""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.database.models import ExchangeAccount, TradingConfig
from app.exchange.balance_sync import get_account_summary
from app.exchange.bybit import BybitClient
from app.security.auth import get_current_user_id
from app.trading.manual_trader import submit_manual_order, validate_manual_order

router = APIRouter(prefix="/manual-trading", tags=["Manual Trading"])


class ValidateOrderRequest(BaseModel):
    symbol: str
    side: str           # "Buy" | "Sell"
    order_type: str     # "Market" | "Limit"
    quantity: float
    price: Optional[float] = None
    stop_loss_price: Optional[float] = None
    take_profit_price: Optional[float] = None


class SubmitOrderRequest(ValidateOrderRequest):
    confirmed: bool = False   # Must be True to execute


async def _get_exchange_context(db: AsyncSession, user_id: UUID):
    result = await db.execute(
        select(ExchangeAccount).where(
            ExchangeAccount.user_id == user_id,
            ExchangeAccount.is_active == True,
        )
    )
    account = result.scalar_one_or_none()

    cfg_result = await db.execute(
        select(TradingConfig).where(TradingConfig.user_id == user_id)
    )
    cfg = cfg_result.scalar_one_or_none()
    mode = cfg.mode if cfg else "paper"

    # Public client for market data (no auth needed for prices)
    is_testnet = account.is_testnet if account else True
    public_client = BybitClient("", "", is_testnet=is_testnet)

    # Authenticated client from encrypted credentials store
    from app.security.credentials import get_bybit_client
    auth_client = await get_bybit_client(db, user_id)

    return account, auth_client, public_client, mode


@router.post("/validate")
async def validate_order(
    body: ValidateOrderRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Validate a manual order and return a summary before the user confirms.
    Does NOT submit to the exchange.
    """
    account, auth_client, public_client, mode = await _get_exchange_context(db, user_id)
    balance_info = await get_account_summary(db, user_id)
    account_equity = balance_info.get("total_equity", 10000.0)
    available_balance = balance_info.get("available_balance", 10000.0)

    return await validate_manual_order(
        db=db,
        user_id=user_id,
        symbol=body.symbol.upper(),
        side=body.side,
        order_type=body.order_type,
        quantity=body.quantity,
        price=body.price,
        stop_loss_price=body.stop_loss_price,
        take_profit_price=body.take_profit_price,
        bybit_client=public_client,
        account_equity=account_equity,
        available_balance=available_balance,
    )


@router.post("/submit")
async def submit_order(
    body: SubmitOrderRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Submit a manually confirmed order.
    Requires confirmed=True in the request body.
    """
    if not body.confirmed:
        raise HTTPException(
            status_code=400,
            detail=(
                "Order confirmation required. "
                "Set confirmed=true after reviewing the order summary."
            ),
        )

    account, auth_client, public_client, mode = await _get_exchange_context(db, user_id)

    order = await submit_manual_order(
        db=db,
        user_id=user_id,
        symbol=body.symbol.upper(),
        side=body.side,
        order_type=body.order_type,
        quantity=body.quantity,
        price=body.price,
        stop_loss_price=body.stop_loss_price,
        take_profit_price=body.take_profit_price,
        bybit_client=auth_client,
        exchange_account=account,
        mode=mode,
    )

    return {
        "order_id": str(order.id),
        "client_order_id": order.client_order_id,
        "exchange_order_id": order.exchange_order_id,
        "symbol": order.symbol,
        "side": order.side,
        "order_type": order.order_type,
        "quantity": float(order.quantity),
        "avg_fill_price": float(order.avg_fill_price) if order.avg_fill_price else None,
        "trading_fee": float(order.trading_fee) if order.trading_fee else 0,
        "status": order.status,
        "mode": order.mode,
    }
