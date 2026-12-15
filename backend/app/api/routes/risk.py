"""
EISHERT BOT — Risk Configuration Routes
View and update risk limits.
"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.security.auth import get_current_user_id
from app.trading.risk_engine import risk_engine

router = APIRouter(prefix="/risk", tags=["Risk Management"])


class RiskConfigUpdate(BaseModel):
    risk_per_trade_pct: float | None = None
    daily_loss_limit_pct: float | None = None
    max_drawdown_pct: float | None = None
    max_open_positions: int | None = None
    max_daily_trades: int | None = None
    max_total_exposure_pct: float | None = None
    default_stop_loss_pct: float | None = None
    default_take_profit_pct: float | None = None
    fee_allowance_pct: float | None = None
    slippage_allowance_pct: float | None = None


@router.get("/config")
async def get_risk_config(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    cfg = await risk_engine.get_risk_config(db, user_id)
    return {
        "risk_per_trade_pct": float(cfg.risk_per_trade_pct),
        "daily_loss_limit_pct": float(cfg.daily_loss_limit_pct),
        "max_drawdown_pct": float(cfg.max_drawdown_pct),
        "max_open_positions": cfg.max_open_positions,
        "max_daily_trades": cfg.max_daily_trades,
        "max_total_exposure_pct": float(cfg.max_total_exposure_pct),
        "default_stop_loss_pct": float(cfg.default_stop_loss_pct),
        "default_take_profit_pct": float(cfg.default_take_profit_pct),
        "fee_allowance_pct": float(cfg.fee_allowance_pct),
        "slippage_allowance_pct": float(cfg.slippage_allowance_pct),
    }


@router.patch("/config")
async def update_risk_config(
    body: RiskConfigUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    cfg = await risk_engine.get_risk_config(db, user_id)

    # Validate and apply each field
    if body.risk_per_trade_pct is not None:
        if not 0.1 <= body.risk_per_trade_pct <= 10:
            raise HTTPException(400, "risk_per_trade_pct must be between 0.1 and 10.")
        cfg.risk_per_trade_pct = body.risk_per_trade_pct

    if body.daily_loss_limit_pct is not None:
        if not 0.5 <= body.daily_loss_limit_pct <= 20:
            raise HTTPException(400, "daily_loss_limit_pct must be between 0.5 and 20.")
        cfg.daily_loss_limit_pct = body.daily_loss_limit_pct

    if body.max_drawdown_pct is not None:
        if not 1 <= body.max_drawdown_pct <= 50:
            raise HTTPException(400, "max_drawdown_pct must be between 1 and 50.")
        cfg.max_drawdown_pct = body.max_drawdown_pct

    if body.max_open_positions is not None:
        if not 1 <= body.max_open_positions <= 20:
            raise HTTPException(400, "max_open_positions must be between 1 and 20.")
        cfg.max_open_positions = body.max_open_positions

    if body.max_daily_trades is not None:
        if not 1 <= body.max_daily_trades <= 20:
            raise HTTPException(400, "max_daily_trades must be between 1 and 20.")
        cfg.max_daily_trades = body.max_daily_trades

    if body.max_total_exposure_pct is not None:
        if not 5 <= body.max_total_exposure_pct <= 100:
            raise HTTPException(400, "max_total_exposure_pct must be between 5 and 100.")
        cfg.max_total_exposure_pct = body.max_total_exposure_pct

    if body.default_stop_loss_pct is not None:
        if not 0.1 <= body.default_stop_loss_pct <= 20:
            raise HTTPException(400, "default_stop_loss_pct must be between 0.1 and 20.")
        cfg.default_stop_loss_pct = body.default_stop_loss_pct

    if body.default_take_profit_pct is not None:
        if not 0.1 <= body.default_take_profit_pct <= 50:
            raise HTTPException(400, "default_take_profit_pct must be between 0.1 and 50.")
        cfg.default_take_profit_pct = body.default_take_profit_pct

    if body.fee_allowance_pct is not None:
        cfg.fee_allowance_pct = body.fee_allowance_pct

    if body.slippage_allowance_pct is not None:
        cfg.slippage_allowance_pct = body.slippage_allowance_pct

    await db.commit()
    return {"message": "Risk configuration updated.", "updated": body.model_dump(exclude_none=True)}


@router.get("/daily-status")
async def daily_status(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    tracking = await risk_engine.get_daily_tracking(db, user_id)
    cfg = await risk_engine.get_risk_config(db, user_id)
    return {
        "tracking_date": tracking.tracking_date,
        "trades_today": tracking.trades_today,
        "wins_today": tracking.wins_today,
        "losses_today": tracking.losses_today,
        "realised_pnl_today": float(tracking.realised_pnl_today or 0),
        "fees_today": float(tracking.fees_today or 0),
        "daily_loss_used_pct": float(tracking.daily_loss_used_pct or 0),
        "daily_loss_limit_pct": float(cfg.daily_loss_limit_pct),
        "limit_breached": tracking.limit_breached,
        "remaining_trades": max(0, cfg.max_daily_trades - (tracking.trades_today or 0)),
    }
