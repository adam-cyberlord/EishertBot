"""
EISHERT BOT — Trading Routes
Automated trading cycles, position management, trade history, P&L.
"""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.database.models import ExchangeAccount, Order, Position
from app.exchange.bybit import BybitClient
from app.security.auth import get_current_user_id
from app.trading.accounting import get_open_positions_pnl, get_performance_summary
from app.trading.auto_trader import run_trading_cycle
from app.trading.position_manager import (
    close_position,
    get_open_positions,
    get_position_history,
)

router = APIRouter(prefix="/trading", tags=["Trading"])


class TradeCycleRequest(BaseModel):
    symbol: str


class ClosePositionRequest(BaseModel):
    exit_reason: Optional[str] = "manual"


# ── Helpers ───────────────────────────────────────────────────

async def _get_bybit_client(db: AsyncSession, user_id: UUID) -> Optional[BybitClient]:
    """Return a BybitClient using encrypted credentials. Returns None if not configured."""
    from app.security.credentials import get_bybit_client
    return await get_bybit_client(db, user_id)


# ── Endpoints ─────────────────────────────────────────────────

@router.post("/cycle")
async def trigger_trading_cycle(
    body: TradeCycleRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Manually trigger one automated trading cycle for a symbol.
    In production, this is called automatically by the scheduler.
    """
    client = await _get_bybit_client(db, user_id)
    result = await run_trading_cycle(db, user_id, body.symbol.upper(), bybit_client=client)
    return result


@router.get("/positions")
async def list_positions(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return {"positions": await get_open_positions(db, user_id)}


@router.post("/positions/{position_id}/close")
async def close_pos(
    position_id: UUID,
    body: ClosePositionRequest = ClosePositionRequest(),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Position).where(
            Position.id == position_id,
            Position.user_id == user_id,
            Position.status == "open",
        )
    )
    pos = result.scalar_one_or_none()
    if not pos:
        raise HTTPException(status_code=404, detail="Open position not found.")

    exit_price = float(pos.current_price or pos.entry_price)
    client = await _get_bybit_client(db, user_id)
    closed = await close_position(
        db, pos, exit_price, body.exit_reason or "manual", bybit_client=client
    )
    return {
        "position_id": str(closed.id),
        "symbol": closed.symbol,
        "realised_pnl": float(closed.realised_pnl or 0),
        "exit_price": float(closed.exit_price or 0),
        "exit_reason": closed.exit_reason,
        "status": closed.status,
    }


@router.get("/history")
async def trade_history(
    limit: int = 50,
    source: Optional[str] = None,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    history = await get_position_history(db, user_id, limit=limit, source=source)
    return {"trades": history, "count": len(history)}


@router.get("/orders")
async def order_history(
    limit: int = 50,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Order)
        .where(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
        .limit(limit)
    )
    orders = result.scalars().all()
    return {
        "orders": [
            {
                "id": str(o.id),
                "symbol": o.symbol,
                "side": o.side,
                "order_type": o.order_type,
                "mode": o.mode,
                "source": o.source,
                "quantity": float(o.quantity),
                "price": float(o.price) if o.price else None,
                "avg_fill_price": float(o.avg_fill_price) if o.avg_fill_price else None,
                "status": o.status,
                "trading_fee": float(o.trading_fee) if o.trading_fee else 0,
                "risk_approved": o.risk_approved,
                "risk_rejection_reason": o.risk_rejection_reason,
                "created_at": o.created_at.isoformat() if o.created_at else None,
                "filled_at": o.filled_at.isoformat() if o.filled_at else None,
            }
            for o in orders
        ]
    }


@router.get("/performance")
async def performance(
    period: str = "all",
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    if period not in ("daily", "weekly", "monthly", "all"):
        raise HTTPException(
            status_code=400,
            detail="period must be one of: daily, weekly, monthly, all",
        )
    return await get_performance_summary(db, user_id, period=period)


@router.get("/unrealised-pnl")
async def unrealised_pnl(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    # Get current prices where possible
    current_prices: dict[str, float] = {}
    try:
        client = BybitClient("", "", is_testnet=True)
        tickers = await client.get_tickers()
        for t in tickers:
            sym = t.get("symbol", "")
            price = t.get("lastPrice")
            if sym and price:
                current_prices[sym] = float(price)
    except Exception:
        pass

    return await get_open_positions_pnl(db, user_id, current_prices)
