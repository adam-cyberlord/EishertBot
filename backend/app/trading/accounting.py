"""
EISHERT BOT — P&L Accounting Service
Accurate financial accounting for all trading activity.

Accounting rules (documented and enforced):
  1. Realised P&L is only recognised when a position is CLOSED.
  2. Unrealised P&L uses the current market price — it is an estimate.
  3. Deposits, withdrawals and transfers are NEVER counted as trading profits.
  4. All amounts include fees as a separate line item.
  5. Partial fills are accounted for proportionally.
  6. If reconciliation data is incomplete, the status is 'estimated' — never 'confirmed'.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import Order, PnLRecord, Position

log = get_logger("accounting")


def _d(val) -> Decimal:
    """Convert to Decimal safely."""
    if val is None:
        return Decimal("0")
    return Decimal(str(val))


def calculate_realised_pnl(
    side: str,
    quantity: float,
    entry_price: float,
    exit_price: float,
    total_fees: float,
) -> float:
    """
    Calculate realised profit or loss for a closed position.
    For SPOT:
      Long:  pnl = (exit - entry) × qty - fees
      Short: pnl = (entry - exit) × qty - fees  (not used in initial spot-only version)
    """
    qty = _d(quantity)
    entry = _d(entry_price)
    exit_ = _d(exit_price)
    fees = _d(total_fees)

    if side.lower() in ("buy", "long"):
        gross = (exit_ - entry) * qty
    else:
        gross = (entry - exit_) * qty

    net = gross - fees
    return float(net.quantize(Decimal("0.00000001"), rounding=ROUND_HALF_UP))


def calculate_unrealised_pnl(
    side: str,
    quantity: float,
    entry_price: float,
    current_price: float,
    fees_paid: float = 0.0,
) -> float:
    """
    Estimate unrealised P&L for an open position.
    This is an estimate — not confirmed until the position closes.
    """
    qty = _d(quantity)
    entry = _d(entry_price)
    current = _d(current_price)
    fees = _d(fees_paid)

    if side.lower() in ("buy", "long"):
        gross = (current - entry) * qty
    else:
        gross = (entry - current) * qty

    net = gross - fees
    return float(net.quantize(Decimal("0.00000001"), rounding=ROUND_HALF_UP))


async def record_trade_pnl(
    db: AsyncSession,
    user_id: UUID,
    position_id: UUID,
    order_id: UUID,
    symbol: str,
    realised_pnl: float,
    fee: float,
    period_date: Optional[str] = None,
) -> PnLRecord:
    """Write a realised P&L record when a position closes."""
    today = period_date or date.today().isoformat()
    record = PnLRecord(
        user_id=user_id,
        position_id=position_id,
        order_id=order_id,
        record_type="realised_trade",
        symbol=symbol,
        amount=realised_pnl,
        currency="USDT",
        description=f"Closed {symbol} — realised P&L: {realised_pnl:+.4f} USDT",
        period_date=today,
    )
    db.add(record)

    # Fee as a separate negative record for transparency
    if fee > 0:
        fee_record = PnLRecord(
            user_id=user_id,
            position_id=position_id,
            order_id=order_id,
            record_type="fee",
            symbol=symbol,
            amount=-abs(fee),
            currency="USDT",
            description=f"Trading fee for {symbol}",
            period_date=today,
        )
        db.add(fee_record)

    await db.commit()
    return record


async def record_non_trading_transaction(
    db: AsyncSession,
    user_id: UUID,
    tx_type: str,       # "deposit" | "withdrawal" | "internal_transfer"
    amount: float,      # positive for inflows, negative for outflows
    description: str,
    period_date: Optional[str] = None,
) -> PnLRecord:
    """
    Record a deposit, withdrawal or transfer.
    These are NEVER counted as trading profits.
    The record_type clearly distinguishes them from trade P&L.
    """
    today = period_date or date.today().isoformat()
    record = PnLRecord(
        user_id=user_id,
        record_type=tx_type,
        amount=amount,
        currency="USDT",
        description=description,
        period_date=today,
    )
    db.add(record)
    await db.commit()
    return record


async def get_performance_summary(
    db: AsyncSession,
    user_id: UUID,
    period: str = "all",   # "daily" | "weekly" | "monthly" | "all"
) -> dict:
    """
    Aggregate P&L summary for the given period.
    Strictly separates trading P&L from deposits/withdrawals.
    """
    today = date.today()

    if period == "daily":
        date_filter = today.isoformat()
    elif period == "weekly":
        from_date = today.replace(day=today.day - today.weekday())
        date_filter = from_date.isoformat()
    elif period == "monthly":
        from_date = today.replace(day=1)
        date_filter = from_date.isoformat()
    else:
        date_filter = None

    # Fetch all records for the period
    q = select(PnLRecord).where(PnLRecord.user_id == user_id)
    if date_filter:
        q = q.where(PnLRecord.period_date >= date_filter)
    result = await db.execute(q)
    records = list(result.scalars().all())

    # Aggregate — keep trading and non-trading separate
    total_realised_profit = 0.0
    total_realised_loss = 0.0
    total_fees = 0.0
    deposits = 0.0
    withdrawals = 0.0
    transfers = 0.0

    for r in records:
        amt = float(r.amount)
        if r.record_type == "realised_trade":
            if amt > 0:
                total_realised_profit += amt
            else:
                total_realised_loss += amt
        elif r.record_type == "fee":
            total_fees += abs(amt)
        elif r.record_type == "deposit":
            deposits += amt
        elif r.record_type == "withdrawal":
            withdrawals += abs(amt)
        elif r.record_type in ("internal_transfer", "payment_send", "payment_receive"):
            transfers += amt

    net_realised_pnl = total_realised_profit + total_realised_loss  # loss is already negative
    net_pnl_after_fees = net_realised_pnl - total_fees

    return {
        "period": period,
        "total_realised_profit": round(total_realised_profit, 4),
        "total_realised_loss": round(total_realised_loss, 4),
        "net_realised_pnl": round(net_realised_pnl, 4),
        "total_fees": round(total_fees, 4),
        "net_pnl_after_fees": round(net_pnl_after_fees, 4),
        "deposits": round(deposits, 4),
        "withdrawals": round(withdrawals, 4),
        "transfers": round(transfers, 4),
        "record_count": len(records),
        "note": (
            "Deposits, withdrawals and transfers are excluded from trading "
            "profit/loss calculations."
        ),
    }


async def get_open_positions_pnl(
    db: AsyncSession,
    user_id: UUID,
    current_prices: dict[str, float],
) -> dict:
    """
    Calculate unrealised P&L for all open positions.
    current_prices: {symbol: last_price}
    """
    result = await db.execute(
        select(Position).where(
            Position.user_id == user_id,
            Position.status == "open",
        )
    )
    positions = list(result.scalars().all())

    total_unrealised = 0.0
    position_summaries = []

    for pos in positions:
        symbol = pos.symbol
        current = current_prices.get(symbol)
        if current is None:
            upnl = None
            note = "Price unavailable — estimate not shown"
        else:
            upnl = calculate_unrealised_pnl(
                side=pos.side,
                quantity=float(pos.quantity),
                entry_price=float(pos.entry_price),
                current_price=current,
                fees_paid=float(pos.total_fees or 0),
            )
            total_unrealised += upnl
            note = "estimated"

        position_summaries.append({
            "position_id": str(pos.id),
            "symbol": symbol,
            "side": pos.side,
            "quantity": float(pos.quantity),
            "entry_price": float(pos.entry_price),
            "current_price": current,
            "stop_loss_price": float(pos.stop_loss_price) if pos.stop_loss_price else None,
            "take_profit_price": float(pos.take_profit_price) if pos.take_profit_price else None,
            "unrealised_pnl": upnl,
            "invested_amount": float(pos.invested_amount or 0),
            "mode": pos.mode,
            "source": pos.source,
            "status_note": note,
            "opened_at": pos.opened_at.isoformat() if pos.opened_at else None,
        })

    return {
        "open_positions": position_summaries,
        "total_unrealised_pnl": round(total_unrealised, 4),
        "position_count": len(positions),
        "note": "Unrealised P&L is estimated and not confirmed until position closes.",
    }
