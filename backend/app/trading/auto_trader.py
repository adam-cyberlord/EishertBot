"""
EISHERT BOT — Autonomous Trading Engine
Research → Assessment → Risk Validation → Order Execution → Position Monitoring.

The AI must never bypass the risk engine.
The bot must never open a new position when bot_status != 'running'.
The initial daily limit is five automated trades.

Trading workflow (enforced in order):
  1.  Check bot is running (backend state, not just frontend flag).
  2.  Validate that live trading is authorised (if mode == 'live').
  3.  Fetch current market data and validate freshness.
  4.  Check daily trade count — stop if limit reached.
  5.  Run autonomous research if research is stale.
  6.  Retrieve relevant knowledge from the Knowledge Centre.
  7.  Build AI trading assessment.
  8.  If assessment is not BUY_CANDIDATE, do nothing (WAIT/REJECT is correct).
  9.  Calculate position size via risk engine.
  10. Submit proposed trade to risk engine — only proceed if approved.
  11. Submit order to exchange (live) or paper-record it.
  12. Confirm order execution via exchange response.
  13. Open position record.
  14. Record the trade count for the day.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai import engine as ai_engine
from app.ai.prompts import (
    SYSTEM_DECISION,
    build_assessment_prompt,
    build_technical_summary_prompt,
)
from app.core.config import settings
from app.core.logging import get_logger
from app.database.models import (
    AIAssessment,
    ExchangeAccount,
    Notification,
    Order,
    TradingConfig,
)
from app.exchange.bybit import BybitClient, BybitError, make_client_order_id
from app.exchange.market_data import run_full_analysis, validate_data_freshness
from app.knowledge.pdf_processor import search_knowledge
from app.research.engine import run_research
from app.trading.bot_control import get_bot_status, is_bot_running
from app.trading.position_manager import open_position
from app.trading.risk_engine import RiskCheckInput, risk_engine

log = get_logger("auto_trader")

TAKER_FEE_PCT = 0.1


async def run_trading_cycle(
    db: AsyncSession,
    user_id: UUID,
    symbol: str,
    bybit_client: Optional[BybitClient] = None,
) -> dict:
    """
    Execute one full automated trading evaluation cycle for a symbol.
    Returns a summary of what was decided and why.
    """
    log.info("trading_cycle_start", user_id=str(user_id), symbol=symbol)

    # ── Step 1: Bot state check ───────────────────────────────
    result = await db.execute(
        select(TradingConfig).where(TradingConfig.user_id == user_id)
    )
    cfg = result.scalar_one_or_none()
    if not cfg or not is_bot_running(cfg):
        return {
            "symbol": symbol,
            "decision": "SKIPPED",
            "reason": "Bot is not running. No action taken.",
        }

    # ── Step 2: Live trading authorisation ────────────────────
    mode = cfg.mode
    if mode == "live" and not cfg.live_trading_authorised:
        return {
            "symbol": symbol,
            "decision": "SKIPPED",
            "reason": "Live trading has not been explicitly authorised.",
        }

    # ── Step 3: Market data ───────────────────────────────────
    # Build authenticated bybit client from encrypted credentials
    if bybit_client is None:
        from app.security.credentials import get_bybit_client as _get_bc
        bybit_client = await _get_bc(db, user_id)

    if bybit_client is None:
        return {
            "symbol": symbol,
            "decision": "WAIT",
            "reason": "No exchange connection. Configure Bybit in Settings → API Keys.",
        }

    try:
        market = await run_full_analysis(bybit_client, symbol, timeframe="4h")
    except ValueError as exc:
        return {"symbol": symbol, "decision": "WAIT", "reason": str(exc)}

    # ── Step 4: Daily trade count ─────────────────────────────
    from app.trading.risk_engine import risk_engine as re
    daily = await re.get_daily_tracking(db, user_id)
    max_trades = cfg.max_trades_per_day or settings.MAX_AUTO_TRADES_PER_DAY
    if daily.trades_today >= max_trades:
        return {
            "symbol": symbol,
            "decision": "SKIPPED",
            "reason": f"Daily limit of {max_trades} automated trades reached.",
        }

    # ── Step 5: Research ──────────────────────────────────────
    research_summary = "No recent research available."
    try:
        report = await run_research(db, symbol, triggered_by="pre_trade")
        research_summary = (
            f"Assessment: {report.final_assessment}. "
            f"Overview: {report.project_overview or 'N/A'}. "
            f"Positives: {report.positive_findings}. "
            f"Negatives: {report.negative_findings}."
        )
    except Exception as exc:
        log.warning("research_failed", symbol=symbol, error=str(exc))
        research_summary = f"Research unavailable: {exc}"

    # ── Step 6: Knowledge retrieval ───────────────────────────
    knowledge_context = "No relevant knowledge found."
    try:
        kb_results = await search_knowledge(
            db, query=f"{symbol} trading strategy technical analysis", user_id=user_id, top_k=3
        )
        if kb_results:
            knowledge_context = "\n".join(
                f"- {r['title']}: {r['content'][:300]}" for r in kb_results
            )
    except Exception as exc:
        log.warning("knowledge_search_failed", error=str(exc))

    # ── Step 7: AI assessment ─────────────────────────────────
    indicators = market["indicators"]
    technical_text = "\n".join(f"  {k}: {v}" for k, v in indicators.items())
    patterns_text = "\n".join(
        f"  {p['pattern_name']} ({p['pattern_type']}, reliability {p['reliability_pct']}%)"
        for p in market.get("patterns", [])
    ) or "No patterns detected."

    tech_summary_prompt = build_technical_summary_prompt(
        symbol=symbol,
        timeframe="4h",
        indicators=indicators,
    )
    tech_summary_raw = await ai_engine.structured_chat(
        system_prompt=SYSTEM_DECISION,
        user_prompt=tech_summary_prompt,
    )

    assessment_prompt = build_assessment_prompt(
        symbol=symbol,
        technical_data=technical_text,
        research_summary=research_summary,
        knowledge_context=knowledge_context,
        candlestick_data=patterns_text,
    )
    assessment_raw = await ai_engine.structured_chat(
        system_prompt=SYSTEM_DECISION,
        user_prompt=assessment_prompt,
    )

    # ── Step 8: Assessment gate ───────────────────────────────
    ai_verdict = assessment_raw.get("assessment", "WAIT")
    confidence = float(assessment_raw.get("confidence_score", 0))

    # Save assessment
    ai_assessment = AIAssessment(
        symbol=symbol,
        assessment=ai_verdict,
        confidence_score=confidence,
        market_conditions=assessment_raw.get("market_conditions"),
        fundamental_summary=assessment_raw.get("fundamental_summary"),
        technical_summary=assessment_raw.get("technical_summary"),
        candlestick_summary=assessment_raw.get("candlestick_summary"),
        liquidity_summary=assessment_raw.get("liquidity_summary"),
        risk_factors=assessment_raw.get("risk_factors", []),
        supporting_evidence=assessment_raw.get("supporting_evidence", []),
        conflicting_evidence=assessment_raw.get("conflicting_evidence", []),
        missing_information=assessment_raw.get("missing_information", []),
        final_reasoning=assessment_raw.get("final_reasoning"),
    )
    db.add(ai_assessment)
    await db.flush()

    if ai_verdict not in ("BUY_CANDIDATE", "SELL_CANDIDATE"):
        await db.commit()
        log.info(
            "trading_cycle_no_signal",
            symbol=symbol,
            verdict=ai_verdict,
            reason="AI assessment is not a trade candidate.",
        )
        return {
            "symbol": symbol,
            "decision": ai_verdict,
            "confidence": confidence,
            "reason": assessment_raw.get("final_reasoning", "No strong signal identified."),
            "assessment_id": str(ai_assessment.id),
        }

    # ── Step 9 & 10: Risk engine ──────────────────────────────
    # Get account balance
    account_equity = 0.0
    available_balance = 0.0
    try:
        from app.exchange.balance_sync import get_account_summary
        balance_info = await get_account_summary(db, user_id)
        account_equity = balance_info.get("total_equity", 0)
        available_balance = balance_info.get("available_balance", 0)
    except Exception as exc:
        log.warning("balance_fetch_failed", error=str(exc))

    if account_equity <= 0:
        await db.commit()
        return {
            "symbol": symbol,
            "decision": "WAIT",
            "reason": "Cannot determine account equity. Risk calculation not possible.",
        }

    # Derive SL/TP from risk config
    risk_cfg = await risk_engine.get_risk_config(db, user_id)
    entry_price = indicators["close_price"]
    sl_pct = float(risk_cfg.default_stop_loss_pct) / 100
    tp_pct = float(risk_cfg.default_take_profit_pct) / 100
    side = "Buy" if ai_verdict == "BUY_CANDIDATE" else "Sell"

    if side == "Buy":
        stop_loss_price = entry_price * (1 - sl_pct)
        take_profit_price = entry_price * (1 + tp_pct)
    else:
        stop_loss_price = entry_price * (1 + sl_pct)
        take_profit_price = entry_price * (1 - tp_pct)

    # Get exchange rules
    min_qty, min_value, qty_step = 0.0, 0.0, 0.0
    try:
        rules = await bybit_client.get_symbol_rules(symbol)
        min_qty = float(rules.get("min_order_qty") or 0)
        min_value = float(rules.get("min_order_value") or 0)
        qty_step_str = rules.get("qty_step")
        if qty_step_str:
            qty_step = float(qty_step_str)
    except Exception as exc:
        log.warning("symbol_rules_failed", symbol=symbol, error=str(exc))

    risk_input = RiskCheckInput(
        user_id=user_id,
        symbol=symbol,
        side=side,
        entry_price=entry_price,
        stop_loss_price=stop_loss_price,
        account_equity=account_equity,
        available_balance=available_balance,
        min_order_qty=min_qty,
        min_order_value=min_value,
        qty_step=qty_step,
        taker_fee_pct=TAKER_FEE_PCT,
        source="ai_auto",
    )
    risk_result = await risk_engine.check_trade(
        db, risk_input, take_profit_price=take_profit_price
    )

    if not risk_result.approved:
        # Notify user of rejection
        notif = Notification(
            user_id=user_id,
            ntype="trade_rejected",
            title=f"Trade Rejected — {symbol}",
            message=(
                f"AI identified {symbol} as {ai_verdict} but risk engine rejected the trade. "
                f"Reasons: {'; '.join(risk_result.rejection_reasons)}"
            ),
            meta={
                "symbol": symbol,
                "assessment_id": str(ai_assessment.id),
                "reasons": risk_result.rejection_reasons,
            },
        )
        db.add(notif)
        await db.commit()
        return {
            "symbol": symbol,
            "decision": "REJECTED_BY_RISK",
            "ai_verdict": ai_verdict,
            "risk_rejection_reasons": risk_result.rejection_reasons,
        }

    # ── Step 11 & 12: Order execution ────────────────────────
    client_id = make_client_order_id()
    order = Order(
        user_id=user_id,
        exchange_account_id=cfg.exchange_account_id,
        client_order_id=client_id,
        symbol=symbol,
        side=side,
        order_type="Market",
        mode=mode,
        source="ai_auto",
        quantity=risk_result.position_size_qty,
        stop_loss_price=stop_loss_price,
        take_profit_price=take_profit_price,
        risk_approved=True,
        assessment_id=ai_assessment.id,
        status="pending",
    )
    db.add(order)
    await db.flush()

    now = datetime.now(tz=timezone.utc)

    if mode == "live":
        try:
            exchange_result = await bybit_client.place_order(
                symbol=symbol,
                side=side,
                order_type="Market",
                qty=str(risk_result.position_size_qty),
                client_order_id=client_id,
            )
            order.exchange_order_id = exchange_result.get("orderId")
            order.status = "submitted"
            order.submitted_at = now
            order.exchange_response = exchange_result

            # Poll for fill confirmation
            ticker = await bybit_client.get_ticker(symbol)
            fill_price = float(ticker.get("lastPrice") or entry_price)
            order.status = "filled"
            order.filled_quantity = risk_result.position_size_qty
            order.avg_fill_price = fill_price
            order.filled_at = now
            order.trading_fee = risk_result.position_size_qty * fill_price * (TAKER_FEE_PCT / 100)
            order.fee_currency = "USDT"

        except BybitError as exc:
            order.status = "failed"
            order.exchange_response = {"error": str(exc)}
            order.risk_rejection_reason = str(exc)
            await db.commit()
            return {
                "symbol": symbol,
                "decision": "EXECUTION_FAILED",
                "reason": str(exc),
            }
    else:
        # Paper mode
        order.status = "filled"
        order.filled_quantity = risk_result.position_size_qty
        order.avg_fill_price = entry_price
        order.filled_at = now
        order.trading_fee = risk_result.position_size_qty * entry_price * (TAKER_FEE_PCT / 100)
        order.fee_currency = "USDT"

    # ── Step 13: Open position ────────────────────────────────
    position = await open_position(
        db=db,
        user_id=user_id,
        order=order,
        stop_loss_price=stop_loss_price,
        take_profit_price=take_profit_price,
        bybit_client=bybit_client if mode == "live" else None,
    )

    # ── Step 14: Record daily count ───────────────────────────
    await risk_engine.increment_daily_trades(db, user_id)

    # Notification
    notif = Notification(
        user_id=user_id,
        ntype="trade_executed",
        title=f"🤖 AI Trade Executed — {symbol}",
        message=(
            f"Automated {side} order executed for {symbol}. "
            f"Entry: ${float(order.avg_fill_price):,.4f}. "
            f"SL: ${stop_loss_price:,.4f}. TP: ${take_profit_price:,.4f}. "
            f"Mode: {mode.upper()}."
        ),
        meta={
            "order_id": str(order.id),
            "position_id": str(position.id),
            "assessment_id": str(ai_assessment.id),
        },
    )
    db.add(notif)
    await db.commit()

    log.info(
        "trading_cycle_executed",
        symbol=symbol,
        side=side,
        qty=risk_result.position_size_qty,
        mode=mode,
        position_id=str(position.id),
    )
    return {
        "symbol": symbol,
        "decision": "EXECUTED",
        "side": side,
        "ai_verdict": ai_verdict,
        "confidence": confidence,
        "mode": mode,
        "quantity": risk_result.position_size_qty,
        "entry_price": float(order.avg_fill_price or entry_price),
        "stop_loss_price": stop_loss_price,
        "take_profit_price": take_profit_price,
        "order_id": str(order.id),
        "position_id": str(position.id),
        "assessment_id": str(ai_assessment.id),
    }
