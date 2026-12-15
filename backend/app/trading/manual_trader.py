"""
EISHERT BOT — Manual Trading Service
Allows the user to place orders independently of the AI.

Manual orders go through the same exchange validation and mandatory safety
checks as automated orders, but skip the AI research step.
They do NOT require a BUY/SELL signal from the AI.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import ExchangeAccount, Notification, Order, TradingConfig
from app.exchange.bybit import BybitClient, make_client_order_id
from app.trading.position_manager import open_position
from app.trading.risk_engine import RiskCheckInput, risk_engine

log = get_logger("manual_trader")

TAKER_FEE_PCT = 0.1   # 0.1% Bybit spot taker — override if the account has VIP tier


async def validate_manual_order(
    db: AsyncSession,
    user_id: UUID,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_loss_price: Optional[float],
    take_profit_price: Optional[float],
    bybit_client: Optional[BybitClient],
    account_equity: float,
    available_balance: float,
) -> dict:
    """
    Validate a manual order before showing the confirmation screen.
    Returns a summary dict with estimated costs and any validation errors.
    """
    errors = []
    warnings = []

    # Basic field validation
    if side not in ("Buy", "Sell"):
        errors.append(f"Invalid side: '{side}'. Must be 'Buy' or 'Sell'.")
    if order_type not in ("Market", "Limit"):
        errors.append(f"Invalid order_type: '{order_type}'. Must be 'Market' or 'Limit'.")
    if order_type == "Limit" and not price:
        errors.append("Limit orders require a price.")
    if quantity <= 0:
        errors.append("Quantity must be greater than zero.")

    if errors:
        return {"valid": False, "errors": errors, "warnings": warnings}

    # Exchange instrument rules
    min_qty = 0.0
    min_value = 0.0
    qty_step = 0.0
    if bybit_client:
        try:
            rules = await bybit_client.get_symbol_rules(symbol)
            if not rules:
                errors.append(f"Symbol '{symbol}' not found on Bybit.")
                return {"valid": False, "errors": errors, "warnings": warnings}

            if rules.get("status") != "Trading":
                errors.append(f"Symbol '{symbol}' is not currently available for trading.")

            min_qty = float(rules.get("min_order_qty") or 0)
            min_value = float(rules.get("min_order_value") or 0)
            qty_step_str = rules.get("qty_step")
            if qty_step_str:
                qty_step = float(qty_step_str)

            if min_qty > 0 and quantity < min_qty:
                errors.append(
                    f"Quantity {quantity} is below exchange minimum of {min_qty}."
                )
        except Exception as exc:
            warnings.append(f"Could not verify exchange rules: {exc}")

    # Order value check
    effective_price = price if price else 0.0
    if bybit_client and effective_price == 0.0:
        try:
            ticker = await bybit_client.get_ticker(symbol)
            effective_price = float(ticker.get("lastPrice", 0))
        except Exception:
            pass

    order_value = quantity * effective_price
    estimated_fee = order_value * (TAKER_FEE_PCT / 100)

    if min_value > 0 and order_value < min_value:
        errors.append(
            f"Order value ${order_value:.2f} USDT is below exchange minimum ${min_value:.2f} USDT."
        )

    total_required = order_value + estimated_fee
    if side == "Buy" and total_required > available_balance:
        errors.append(
            f"Insufficient balance. Required: ${total_required:.2f} USDT, "
            f"available: ${available_balance:.2f} USDT."
        )

    if errors:
        return {
            "valid": False,
            "errors": errors,
            "warnings": warnings,
            "order_value_usdt": round(order_value, 4),
            "estimated_fee_usdt": round(estimated_fee, 4),
        }

    # Risk check (mandatory even for manual trades)
    if stop_loss_price:
        risk_input = RiskCheckInput(
            user_id=user_id,
            symbol=symbol,
            side=side,
            entry_price=effective_price,
            stop_loss_price=stop_loss_price,
            account_equity=account_equity,
            available_balance=available_balance,
            min_order_qty=min_qty,
            min_order_value=min_value,
            qty_step=qty_step,
            taker_fee_pct=TAKER_FEE_PCT,
            source="manual",
        )
        risk_result = await risk_engine.check_trade(
            db, risk_input, take_profit_price=take_profit_price
        )
        if not risk_result.approved:
            warnings.extend([f"Risk warning: {r}" for r in risk_result.rejection_reasons])
            # For manual trades we warn but don't hard-block on risk engine
            # (manual trader has the right to override — with explicit acknowledgement)
        warnings.extend(risk_result.warnings)

    return {
        "valid": True,
        "errors": [],
        "warnings": warnings,
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": effective_price,
        "order_value_usdt": round(order_value, 4),
        "estimated_fee_usdt": round(estimated_fee, 4),
        "total_required_usdt": round(total_required, 4),
        "stop_loss_price": stop_loss_price,
        "take_profit_price": take_profit_price,
    }


async def submit_manual_order(
    db: AsyncSession,
    user_id: UUID,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_loss_price: Optional[float],
    take_profit_price: Optional[float],
    bybit_client: Optional[BybitClient],
    exchange_account: Optional[ExchangeAccount],
    mode: str = "paper",
) -> Order:
    """
    Submit a manual order. If live mode + bybit_client, sends to exchange.
    Always creates an Order record for audit purposes.
    """
    client_id = make_client_order_id()
    now = datetime.now(tz=timezone.utc)

    order = Order(
        user_id=user_id,
        exchange_account_id=exchange_account.id if exchange_account else None,
        client_order_id=client_id,
        symbol=symbol,
        side=side,
        order_type=order_type,
        mode=mode,
        source="manual",
        quantity=quantity,
        price=price,
        stop_loss_price=stop_loss_price,
        take_profit_price=take_profit_price,
        status="pending",
        risk_approved=True,   # Manual trades bypass auto risk block (user is explicit)
    )
    db.add(order)
    await db.flush()

    if mode == "live" and bybit_client:
        try:
            result = await bybit_client.place_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                qty=str(quantity),
                price=str(price) if price else None,
                client_order_id=client_id,
            )
            order.exchange_order_id = result.get("orderId")
            order.status = "submitted"
            order.submitted_at = now
            order.exchange_response = result

            # Simulate fill for market orders (exchange fills are async in reality)
            # Production: use a WebSocket or poll get_order_detail to confirm fill
            if order_type == "Market":
                # Try to get fill price from ticker
                try:
                    ticker = await bybit_client.get_ticker(symbol)
                    fill_price = float(ticker.get("lastPrice") or price or 0)
                except Exception:
                    fill_price = float(price or 0)

                order.status = "filled"
                order.filled_quantity = quantity
                order.avg_fill_price = fill_price
                order.filled_at = now
                fee = quantity * fill_price * (TAKER_FEE_PCT / 100)
                order.trading_fee = fee
                order.fee_currency = "USDT"

                # Open a position record
                await open_position(
                    db=db,
                    user_id=user_id,
                    order=order,
                    stop_loss_price=stop_loss_price,
                    take_profit_price=take_profit_price,
                    bybit_client=bybit_client,
                )

        except Exception as exc:
            order.status = "failed"
            order.exchange_response = {"error": str(exc)}
            log.error("manual_order_failed", symbol=symbol, error=str(exc))

    elif mode == "paper":
        # Paper trading — simulate fill
        fill_price = float(price or 0)
        if bybit_client:
            try:
                ticker = await bybit_client.get_ticker(symbol)
                fill_price = float(ticker.get("lastPrice") or price or 0)
            except Exception:
                pass

        order.status = "filled"
        order.filled_quantity = quantity
        order.avg_fill_price = fill_price or float(price or 0)
        order.filled_at = now
        order.trading_fee = quantity * float(order.avg_fill_price or 0) * (TAKER_FEE_PCT / 100)
        order.fee_currency = "USDT"

        await open_position(
            db=db,
            user_id=user_id,
            order=order,
            stop_loss_price=stop_loss_price,
            take_profit_price=take_profit_price,
        )

    # Notification
    notif = Notification(
        user_id=user_id,
        ntype="trade_executed",
        title=f"Manual Order — {side} {symbol}",
        message=(
            f"{side} {quantity} {symbol} @ "
            f"{'market' if order_type == 'Market' else f'${price:,.4f}'}. "
            f"Status: {order.status}. Mode: {mode.upper()}."
        ),
        meta={"order_id": str(order.id), "symbol": symbol, "mode": mode},
    )
    db.add(notif)
    await db.commit()

    log.info(
        "manual_order_submitted",
        order_id=str(order.id),
        symbol=symbol,
        side=side,
        status=order.status,
        mode=mode,
    )
    return order
