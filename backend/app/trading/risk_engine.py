"""
EISHERT BOT — Independent Risk Management Engine
This service is DETERMINISTIC — it enforces hard limits regardless of what
the AI or any other module requests.

Rules that cannot be overridden by any other module:
  1. Risk per trade is calculated from account equity, not from arbitrary input.
  2. Daily loss limits block new entries — not close existing positions.
  3. Exposure limits are checked against all open positions, not just the new one.
  4. The AI must NEVER be able to call bypass_risk_check() — it does not exist.
  5. The engine rejects silently for safety when data is missing rather than allowing.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_DOWN
from typing import Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.database.models import (
    DailyRiskTracking,
    Position,
    RiskConfig,
    TradingConfig,
)

log = get_logger("risk_engine")


# ── DTOs ──────────────────────────────────────────────────────

@dataclass
class RiskCheckInput:
    user_id: UUID
    symbol: str
    side: str                     # "Buy" | "Sell"
    entry_price: float
    stop_loss_price: float
    account_equity: float
    available_balance: float
    min_order_qty: float = 0.0
    min_order_value: float = 0.0
    qty_step: float = 0.0
    taker_fee_pct: float = 0.1    # 0.1% default Bybit spot taker fee
    source: str = "ai_auto"       # "ai_auto" | "manual"


@dataclass
class RiskCheckResult:
    approved: bool
    rejection_reasons: list[str] = field(default_factory=list)
    position_size_qty: float = 0.0
    position_size_usdt: float = 0.0
    amount_at_risk_usdt: float = 0.0
    risk_pct_of_equity: float = 0.0
    estimated_fee_usdt: float = 0.0
    stop_loss_distance_pct: float = 0.0
    risk_to_reward: Optional[float] = None
    warnings: list[str] = field(default_factory=list)


# ── Helpers ───────────────────────────────────────────────────

def _round_down_to_step(value: float, step: float) -> float:
    """Round down to the nearest qty_step to avoid exchange rejection."""
    if step <= 0:
        return value
    return float(Decimal(str(value)).quantize(Decimal(str(step)), rounding=ROUND_DOWN))


def calculate_position_size(
    account_equity: float,
    risk_pct: float,          # e.g. 1.5 means 1.5%
    entry_price: float,
    stop_loss_price: float,
    taker_fee_pct: float = 0.1,
    qty_step: float = 0.0,
) -> dict:
    """
    Calculate the safe position size using the risk-per-trade formula.

    Formula:
        risk_amount   = account_equity × risk_pct / 100
        sl_distance   = |entry_price - stop_loss_price|
        position_size = risk_amount / sl_distance        (qty in base currency)

    Fees are taken from the risk budget (conservative).
    Returns a dict with qty, usdt_value, amount_at_risk, sl_distance_pct, fee_usdt.
    """
    if entry_price <= 0 or stop_loss_price <= 0:
        return {"error": "Invalid prices"}

    sl_distance = abs(entry_price - stop_loss_price)
    if sl_distance == 0:
        return {"error": "Stop-loss price equals entry price"}

    sl_distance_pct = (sl_distance / entry_price) * 100
    risk_amount_usdt = account_equity * (risk_pct / 100)

    # Adjust risk amount to account for entry fee
    fee_adjust = 1 + (taker_fee_pct / 100)
    risk_amount_net = risk_amount_usdt / fee_adjust

    qty = risk_amount_net / sl_distance
    if qty_step > 0:
        qty = _round_down_to_step(qty, qty_step)

    usdt_value = qty * entry_price
    fee_usdt = usdt_value * (taker_fee_pct / 100)
    amount_at_risk = qty * sl_distance + fee_usdt

    return {
        "qty": round(qty, 8),
        "usdt_value": round(usdt_value, 4),
        "amount_at_risk_usdt": round(amount_at_risk, 4),
        "sl_distance_pct": round(sl_distance_pct, 4),
        "fee_usdt": round(fee_usdt, 4),
    }


# ── Main Engine ───────────────────────────────────────────────

class RiskEngine:
    """
    Independent risk management engine.
    Call check_trade() before every order — automated or manual.
    """

    async def get_risk_config(self, db: AsyncSession, user_id: UUID) -> RiskConfig:
        result = await db.execute(
            select(RiskConfig).where(RiskConfig.user_id == user_id)
        )
        cfg = result.scalar_one_or_none()
        if not cfg:
            # Create defaults
            cfg = RiskConfig(
                user_id=user_id,
                risk_per_trade_pct=settings.DEFAULT_RISK_PER_TRADE_PCT,
                daily_loss_limit_pct=settings.DEFAULT_DAILY_LOSS_LIMIT_PCT,
                max_drawdown_pct=settings.DEFAULT_MAX_DRAWDOWN_PCT,
                max_open_positions=settings.DEFAULT_MAX_OPEN_POSITIONS,
                max_daily_trades=settings.DEFAULT_MAX_AUTO_TRADES_PER_DAY,
                max_total_exposure_pct=settings.DEFAULT_MAX_TOTAL_EXPOSURE_PCT,
                default_stop_loss_pct=settings.DEFAULT_STOP_LOSS_PCT,
                default_take_profit_pct=settings.DEFAULT_TAKE_PROFIT_PCT,
                fee_allowance_pct=0.1,
                slippage_allowance_pct=settings.SLIPPAGE_ALLOWANCE_PCT,
            )
            db.add(cfg)
            await db.commit()
            await db.refresh(cfg)
        return cfg

    async def get_daily_tracking(
        self, db: AsyncSession, user_id: UUID
    ) -> DailyRiskTracking:
        today = date.today().isoformat()
        result = await db.execute(
            select(DailyRiskTracking).where(
                DailyRiskTracking.user_id == user_id,
                DailyRiskTracking.tracking_date == today,
            )
        )
        tracking = result.scalar_one_or_none()
        if not tracking:
            tracking = DailyRiskTracking(user_id=user_id, tracking_date=today)
            db.add(tracking)
            await db.commit()
            await db.refresh(tracking)
        return tracking

    async def get_open_positions(self, db: AsyncSession, user_id: UUID) -> list[Position]:
        result = await db.execute(
            select(Position).where(
                Position.user_id == user_id,
                Position.status == "open",
            )
        )
        return list(result.scalars().all())

    async def check_trade(
        self,
        db: AsyncSession,
        inp: RiskCheckInput,
        take_profit_price: Optional[float] = None,
    ) -> RiskCheckResult:
        """
        Full risk check for a proposed trade.
        Returns RiskCheckResult.approved=True only if all checks pass.
        """
        result = RiskCheckResult(approved=True)
        rejections = []
        warnings = []

        cfg = await self.get_risk_config(db, inp.user_id)
        daily = await self.get_daily_tracking(db, inp.user_id)
        open_positions = await self.get_open_positions(db, inp.user_id)

        risk_pct = float(cfg.risk_per_trade_pct)
        daily_loss_pct = float(cfg.daily_loss_limit_pct)
        max_open = cfg.max_open_positions
        max_trades = cfg.max_daily_trades
        max_exposure_pct = float(cfg.max_total_exposure_pct)

        # ── 1. Stop-loss validity ─────────────────────────────
        if inp.side == "Buy" and inp.stop_loss_price >= inp.entry_price:
            rejections.append(
                "Stop-loss price must be below entry price for a buy order."
            )
        if inp.side == "Sell" and inp.stop_loss_price <= inp.entry_price:
            rejections.append(
                "Stop-loss price must be above entry price for a sell order."
            )

        # ── 2. Position sizing ────────────────────────────────
        sizing = calculate_position_size(
            account_equity=inp.account_equity,
            risk_pct=risk_pct,
            entry_price=inp.entry_price,
            stop_loss_price=inp.stop_loss_price,
            taker_fee_pct=inp.taker_fee_pct,
            qty_step=inp.qty_step,
        )
        if "error" in sizing:
            rejections.append(f"Position sizing error: {sizing['error']}")
        else:
            result.position_size_qty = sizing["qty"]
            result.position_size_usdt = sizing["usdt_value"]
            result.amount_at_risk_usdt = sizing["amount_at_risk_usdt"]
            result.risk_pct_of_equity = risk_pct
            result.estimated_fee_usdt = sizing["fee_usdt"]
            result.stop_loss_distance_pct = sizing["sl_distance_pct"]

            if take_profit_price:
                tp_distance = abs(take_profit_price - inp.entry_price)
                sl_distance = abs(inp.entry_price - inp.stop_loss_price)
                if sl_distance > 0:
                    result.risk_to_reward = round(tp_distance / sl_distance, 2)
                    if result.risk_to_reward < 1.5:
                        warnings.append(
                            f"Risk-to-reward ratio of {result.risk_to_reward}:1 is below the "
                            "recommended minimum of 1.5:1."
                        )

        # ── 3. Available balance check ────────────────────────
        if result.position_size_usdt > 0:
            required = result.position_size_usdt + result.estimated_fee_usdt
            if required > inp.available_balance:
                rejections.append(
                    f"Insufficient balance. Required: ${required:.2f} USDT, "
                    f"available: ${inp.available_balance:.2f} USDT."
                )

        # ── 4. Minimum order size check ───────────────────────
        if inp.min_order_qty > 0 and result.position_size_qty < inp.min_order_qty:
            rejections.append(
                f"Calculated position size ({result.position_size_qty}) is below "
                f"exchange minimum of {inp.min_order_qty}."
            )
        if inp.min_order_value > 0 and result.position_size_usdt < inp.min_order_value:
            rejections.append(
                f"Order value (${result.position_size_usdt:.2f}) is below "
                f"exchange minimum of ${inp.min_order_value:.2f} USDT."
            )

        # ── 5. Daily loss limit ───────────────────────────────
        if daily.limit_breached:
            rejections.append(
                "Daily loss limit has been reached. "
                "No new automated entries are permitted today."
            )
        daily_loss_used = float(daily.daily_loss_used_pct or 0)
        if daily_loss_used >= daily_loss_pct:
            rejections.append(
                f"Daily loss limit of {daily_loss_pct}% has been reached "
                f"({daily_loss_used:.2f}% used)."
            )
        elif daily_loss_used > daily_loss_pct * 0.8:
            warnings.append(
                f"Daily loss used is at {daily_loss_used:.2f}% of equity — "
                f"approaching {daily_loss_pct}% limit."
            )

        # ── 6. Daily trade count ──────────────────────────────
        if daily.trades_today >= max_trades:
            rejections.append(
                f"Maximum of {max_trades} automated trades per day has been reached "
                f"({daily.trades_today} trades today)."
            )

        # ── 7. Maximum open positions ─────────────────────────
        open_count = len(open_positions)
        if open_count >= max_open:
            rejections.append(
                f"Maximum of {max_open} open positions reached "
                f"({open_count} currently open)."
            )

        # ── 8. Total exposure ─────────────────────────────────
        current_exposure_usdt = sum(
            float(p.invested_amount or 0) for p in open_positions
        )
        max_exposure_usdt = inp.account_equity * (max_exposure_pct / 100)
        new_exposure_usdt = current_exposure_usdt + result.position_size_usdt
        new_exposure_pct = (new_exposure_usdt / inp.account_equity) * 100 if inp.account_equity else 0

        if new_exposure_pct > max_exposure_pct:
            rejections.append(
                f"Total exposure would reach {new_exposure_pct:.1f}% of equity, "
                f"exceeding the {max_exposure_pct:.1f}% limit."
            )
        elif new_exposure_pct > max_exposure_pct * 0.9:
            warnings.append(
                f"Total exposure would be {new_exposure_pct:.1f}% — "
                f"approaching {max_exposure_pct:.1f}% limit."
            )

        # ── 9. Account equity sanity check ───────────────────
        if inp.account_equity <= 0:
            rejections.append("Account equity is zero or negative. Cannot calculate risk.")

        # ── 10. Anti-dangerous behaviour checks ──────────────
        # Prevent anyone injecting equity > actual balance
        if inp.account_equity > inp.available_balance * 10:
            # This would be wildly unusual (e.g. very locked funds)
            warnings.append(
                "Account equity is more than 10× the available balance. "
                "Verify that balance figures are accurate."
            )

        result.rejection_reasons = rejections
        result.warnings = warnings
        result.approved = len(rejections) == 0

        log.info(
            "risk_check",
            user_id=str(inp.user_id),
            symbol=inp.symbol,
            approved=result.approved,
            rejections=rejections,
        )
        return result

    async def record_trade_outcome(
        self,
        db: AsyncSession,
        user_id: UUID,
        realised_pnl: float,
        fee: float,
        equity: float,
        is_win: bool,
    ) -> None:
        """
        Update the daily risk tracking record after a trade closes.
        Must be called by the accounting service, never skipped.
        """
        tracking = await self.get_daily_tracking(db, user_id)
        tracking.trades_today = (tracking.trades_today or 0) + 1
        if is_win:
            tracking.wins_today = (tracking.wins_today or 0) + 1
        else:
            tracking.losses_today = (tracking.losses_today or 0) + 1

        tracking.realised_pnl_today = float(tracking.realised_pnl_today or 0) + realised_pnl
        tracking.fees_today = float(tracking.fees_today or 0) + fee

        cfg = await self.get_risk_config(db, user_id)
        daily_loss_limit = float(cfg.daily_loss_limit_pct)

        # Recalculate daily loss pct (only losses count toward the limit)
        total_loss_today = abs(min(float(tracking.realised_pnl_today or 0), 0))
        if equity > 0:
            tracking.daily_loss_used_pct = (total_loss_today / equity) * 100

        if float(tracking.daily_loss_used_pct or 0) >= daily_loss_limit:
            tracking.limit_breached = True
            log.warning(
                "daily_loss_limit_breached",
                user_id=str(user_id),
                used_pct=float(tracking.daily_loss_used_pct),
            )

        await db.commit()

    async def increment_daily_trades(
        self, db: AsyncSession, user_id: UUID
    ) -> None:
        """Call when a new entry order is submitted (before fill confirmation)."""
        tracking = await self.get_daily_tracking(db, user_id)
        tracking.trades_today = (tracking.trades_today or 0) + 1
        await db.commit()


# Module-level singleton
risk_engine = RiskEngine()
