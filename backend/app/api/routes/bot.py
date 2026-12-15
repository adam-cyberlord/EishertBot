"""
EISHERT BOT — Bot Control Routes
START, STOP, live-trading authorisation, emergency controls.
The stop endpoint is backed by real database state — it is NOT a UI animation.
"""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.security.auth import get_current_user_id
from app.trading.bot_control import (
    authorise_live_trading,
    get_bot_status,
    revoke_live_trading,
    start_bot,
    stop_bot,
)
from app.trading.risk_engine import risk_engine

router = APIRouter(prefix="/bot", tags=["Bot Control"])


class LiveAuthoriseRequest(BaseModel):
    exchange_account_id: UUID
    trading_pairs: list[str]
    confirm: bool  # Must be True


class StopRequest(BaseModel):
    reason: Optional[str] = "User requested stop."


@router.get("/status")
async def bot_status(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await get_bot_status(db, user_id)


@router.post("/start")
async def start(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await start_bot(db, user_id)


@router.post("/stop")
async def stop(
    body: StopRequest = StopRequest(),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    STOP BOT — backend-enforced.
    Does NOT close existing positions.
    """
    return await stop_bot(db, user_id, reason=body.reason or "User requested stop.")


@router.post("/authorise-live")
async def authorise_live(
    body: LiveAuthoriseRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Explicitly authorise live trading. This is a one-time confirmed action.
    After this, the bot may execute real orders without per-trade approval.
    """
    if not body.confirm:
        raise HTTPException(
            status_code=400,
            detail="You must set confirm=true to authorise live trading. "
                   "This enables real-money automated trading.",
        )
    if not body.trading_pairs:
        raise HTTPException(status_code=400, detail="At least one trading pair is required.")

    return await authorise_live_trading(
        db,
        user_id,
        body.exchange_account_id,
        body.trading_pairs,
    )


@router.post("/revoke-live")
async def revoke_live(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await revoke_live_trading(db, user_id)


@router.get("/risk-status")
async def risk_status(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Current risk configuration and daily tracking."""
    cfg = await risk_engine.get_risk_config(db, user_id)
    daily = await risk_engine.get_daily_tracking(db, user_id)
    open_positions = await risk_engine.get_open_positions(db, user_id)

    return {
        "risk_config": {
            "risk_per_trade_pct": float(cfg.risk_per_trade_pct),
            "daily_loss_limit_pct": float(cfg.daily_loss_limit_pct),
            "max_drawdown_pct": float(cfg.max_drawdown_pct),
            "max_open_positions": cfg.max_open_positions,
            "max_daily_trades": cfg.max_daily_trades,
            "max_total_exposure_pct": float(cfg.max_total_exposure_pct),
            "default_stop_loss_pct": float(cfg.default_stop_loss_pct),
            "default_take_profit_pct": float(cfg.default_take_profit_pct),
        },
        "daily_tracking": {
            "tracking_date": daily.tracking_date,
            "trades_today": daily.trades_today,
            "wins_today": daily.wins_today,
            "losses_today": daily.losses_today,
            "realised_pnl_today": float(daily.realised_pnl_today or 0),
            "fees_today": float(daily.fees_today or 0),
            "daily_loss_used_pct": float(daily.daily_loss_used_pct or 0),
            "limit_breached": daily.limit_breached,
        },
        "open_position_count": len(open_positions),
    }
