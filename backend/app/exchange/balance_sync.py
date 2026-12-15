"""
EISHERT BOT — Balance Synchronisation Service
Keeps EISHERT BOT's view of the connected exchange account accurate.

Rules:
  - Balance is always fetched from the exchange — never fabricated.
  - If the exchange is unavailable, the last confirmed balance is shown as stale.
  - The sync timestamp is always stored and checked by the trading engine.
  - Withdrawal permissions are never validated here (they should not exist on the key).
"""
from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import BalanceSnapshot, ExchangeAccount

log = get_logger("balance_sync")


async def sync_balance(
    db: AsyncSession,
    exchange_account: ExchangeAccount,
    bybit_client,       # BybitClient
) -> dict:
    """
    Fetch the current balance from Bybit and store a snapshot.
    Returns the snapshot dict.
    """
    try:
        raw = await bybit_client.get_wallet_balance()
        coins_list = []

        # Parse UNIFIED account wallet
        for acct in raw.get("list", []):
            coins_list = acct.get("coin", [])
            break

        asset_balances: dict[str, str] = {}
        total_equity = 0.0
        available_balance = 0.0
        locked_balance = 0.0

        for coin in coins_list:
            sym = coin.get("coin", "")
            wallet_balance = float(coin.get("walletBalance", 0))
            available = float(coin.get("availableToWithdraw", coin.get("availableToBorrow", 0)))
            if wallet_balance > 0:
                asset_balances[sym] = str(wallet_balance)
                # For USDT-quoted totals, use equity from unified account
            # Accumulate totals
            usd_value = float(coin.get("usdValue", wallet_balance))
            total_equity += usd_value

        # Try the unified account equity field directly
        for acct in raw.get("list", []):
            total_equity_raw = acct.get("totalEquity")
            available_raw = acct.get("totalAvailableBalance")
            locked_raw = acct.get("totalInitialMargin")
            if total_equity_raw:
                total_equity = float(total_equity_raw)
            if available_raw:
                available_balance = float(available_raw)
            if locked_raw:
                locked_balance = float(locked_raw)
            break

        if available_balance == 0.0 and total_equity > 0:
            # Fallback: available = equity - locked
            available_balance = max(0.0, total_equity - locked_balance)

        snapshot = BalanceSnapshot(
            exchange_account_id=exchange_account.id,
            total_equity=total_equity,
            available_balance=available_balance,
            locked_balance=locked_balance,
            asset_balances=asset_balances,
            source="sync",
            is_stale=False,
        )
        db.add(snapshot)

        # Update connection status
        exchange_account.connection_status = "connected"
        exchange_account.last_connected = datetime.now(tz=timezone.utc)
        exchange_account.last_error = None

        await db.commit()
        await db.refresh(snapshot)

        log.info(
            "balance_synced",
            account_id=str(exchange_account.id),
            equity=total_equity,
            available=available_balance,
        )
        return {
            "total_equity": total_equity,
            "available_balance": available_balance,
            "locked_balance": locked_balance,
            "asset_balances": asset_balances,
            "is_stale": False,
            "fetched_at": snapshot.fetched_at.isoformat(),
            "connection_status": "connected",
        }

    except Exception as exc:
        # Mark account as error state
        exchange_account.connection_status = "error"
        exchange_account.last_error = str(exc)
        await db.commit()

        log.error("balance_sync_failed", account_id=str(exchange_account.id), error=str(exc))

        # Return the last known balance as stale
        last = await get_latest_snapshot(db, exchange_account.id)
        if last:
            return {
                "total_equity": float(last.total_equity),
                "available_balance": float(last.available_balance),
                "locked_balance": float(last.locked_balance),
                "asset_balances": last.asset_balances,
                "is_stale": True,
                "fetched_at": last.fetched_at.isoformat(),
                "connection_status": "error",
                "error": str(exc),
                "note": "Exchange unavailable. Showing last confirmed balance — may be outdated.",
            }
        return {
            "total_equity": 0.0,
            "available_balance": 0.0,
            "locked_balance": 0.0,
            "asset_balances": {},
            "is_stale": True,
            "connection_status": "error",
            "error": str(exc),
            "note": "No balance data available.",
        }


async def get_latest_snapshot(
    db: AsyncSession,
    exchange_account_id: UUID,
) -> Optional[BalanceSnapshot]:
    """Return the most recent balance snapshot for an account."""
    result = await db.execute(
        select(BalanceSnapshot)
        .where(BalanceSnapshot.exchange_account_id == exchange_account_id)
        .order_by(BalanceSnapshot.fetched_at.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def get_account_summary(
    db: AsyncSession,
    user_id: UUID,
) -> dict:
    """
    Return the latest balance summary for the user's active exchange account.
    If no live exchange is connected, returns a disconnected state.
    """
    result = await db.execute(
        select(ExchangeAccount).where(
            ExchangeAccount.user_id == user_id,
            ExchangeAccount.is_active == True,
        )
    )
    account = result.scalar_one_or_none()

    if not account:
        return {
            "connected": False,
            "connection_status": "disconnected",
            "note": "No exchange account connected.",
        }

    snapshot = await get_latest_snapshot(db, account.id)
    if not snapshot:
        return {
            "connected": False,
            "connection_status": account.connection_status,
            "exchange": account.exchange,
            "is_testnet": account.is_testnet,
            "note": "No balance data yet. Run a sync first.",
        }

    return {
        "connected": account.connection_status == "connected",
        "connection_status": account.connection_status,
        "exchange": account.exchange,
        "is_testnet": account.is_testnet,
        "total_equity": float(snapshot.total_equity),
        "available_balance": float(snapshot.available_balance),
        "locked_balance": float(snapshot.locked_balance),
        "asset_balances": snapshot.asset_balances,
        "is_stale": snapshot.is_stale,
        "last_synced": snapshot.fetched_at.isoformat(),
        "last_connected": account.last_connected.isoformat() if account.last_connected else None,
        "last_error": account.last_error,
        "label": account.label,
        "permissions": account.permissions,
    }
