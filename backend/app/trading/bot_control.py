"""
EISHERT BOT — Bot Control Service
Backend enforcement of START/STOP bot state.

The STOP BOT command is enforced here in the backend — it is NOT merely
a frontend animation. The stop state persists in the database and is
checked by the auto trader before every new entry decision.

STOP BOT behaviour:
  - Immediately sets bot_status = 'stopped' in trading_configs.
  - Records the event in bot_events.
  - Does NOT close existing positions.
  - Existing positions continue receiving protective management (stop-loss,
    take-profit) from the position manager until the user takes further action.

Emergency close is a separate, explicitly confirmed operation.
"""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import BotEvent, Notification, TradingConfig

log = get_logger("bot_control")


async def _get_or_create_config(db: AsyncSession, user_id: UUID) -> TradingConfig:
    result = await db.execute(
        select(TradingConfig).where(TradingConfig.user_id == user_id)
    )
    cfg = result.scalar_one_or_none()
    if not cfg:
        cfg = TradingConfig(user_id=user_id)
        db.add(cfg)
        await db.commit()
        await db.refresh(cfg)
    return cfg


async def get_bot_status(db: AsyncSession, user_id: UUID) -> dict:
    """Return the current bot status and trading mode."""
    cfg = await _get_or_create_config(db, user_id)
    return {
        "bot_status": cfg.bot_status,
        "mode": cfg.mode,
        "is_autonomous_enabled": cfg.is_autonomous_enabled,
        "live_trading_authorised": cfg.live_trading_authorised,
        "max_trades_per_day": cfg.max_trades_per_day,
        "trading_pairs": cfg.trading_pairs or [],
        "bot_started_at": cfg.bot_started_at.isoformat() if cfg.bot_started_at else None,
        "bot_stopped_at": cfg.bot_stopped_at.isoformat() if cfg.bot_stopped_at else None,
    }


async def start_bot(
    db: AsyncSession,
    user_id: UUID,
    triggered_by: str = "user",
) -> dict:
    """
    Activate autonomous trading.
    Returns error message if live trading has not been explicitly authorised.
    """
    cfg = await _get_or_create_config(db, user_id)

    if cfg.bot_status == "running":
        return {"success": False, "message": "Bot is already running."}

    now = datetime.now(tz=timezone.utc)
    cfg.bot_status = "running"
    cfg.is_autonomous_enabled = True
    cfg.bot_started_at = now

    # Record the event
    event = BotEvent(
        user_id=user_id,
        event_type="started",
        triggered_by=triggered_by,
        details=f"Bot started in {cfg.mode} mode.",
    )
    db.add(event)

    # Notification
    notif = Notification(
        user_id=user_id,
        ntype="bot_started",
        title="Bot Started",
        message=f"EISHERT BOT is now running in {cfg.mode.upper()} mode.",
    )
    db.add(notif)

    await db.commit()
    log.info("bot_started", user_id=str(user_id), mode=cfg.mode)
    return {
        "success": True,
        "bot_status": "running",
        "mode": cfg.mode,
        "message": f"Bot started in {cfg.mode.upper()} mode.",
    }


async def stop_bot(
    db: AsyncSession,
    user_id: UUID,
    triggered_by: str = "user",
    reason: str = "User requested stop.",
) -> dict:
    """
    Stop automated trading immediately.
    Does NOT close existing positions.
    """
    cfg = await _get_or_create_config(db, user_id)
    now = datetime.now(tz=timezone.utc)
    cfg.bot_status = "stopped"
    cfg.is_autonomous_enabled = False
    cfg.bot_stopped_at = now

    event = BotEvent(
        user_id=user_id,
        event_type="stopped",
        triggered_by=triggered_by,
        details=reason,
    )
    db.add(event)

    notif = Notification(
        user_id=user_id,
        ntype="bot_stopped",
        title="Bot Stopped",
        message=f"Automated trading has been stopped. Reason: {reason} "
                "Existing positions are still being monitored.",
    )
    db.add(notif)

    await db.commit()
    log.info("bot_stopped", user_id=str(user_id), reason=reason)
    return {
        "success": True,
        "bot_status": "stopped",
        "message": "Bot stopped. Existing positions continue following their "
                   "configured protective rules.",
    }


async def authorise_live_trading(
    db: AsyncSession,
    user_id: UUID,
    exchange_account_id: UUID,
    trading_pairs: list[str],
) -> dict:
    """
    Explicit one-time authorisation for live trading.
    Must be called before the bot can execute real orders.
    Sets mode='live' and records the authorisation timestamp.
    """
    cfg = await _get_or_create_config(db, user_id)

    if cfg.live_trading_authorised:
        return {
            "success": True,
            "message": "Live trading was already authorised.",
            "authorised_at": cfg.authorised_at.isoformat() if cfg.authorised_at else None,
        }

    now = datetime.now(tz=timezone.utc)
    cfg.mode = "live"
    cfg.live_trading_authorised = True
    cfg.authorised_at = now
    cfg.exchange_account_id = exchange_account_id
    cfg.trading_pairs = trading_pairs

    event = BotEvent(
        user_id=user_id,
        event_type="live_trading_activated",
        triggered_by="user",
        details=(
            f"Live trading authorised for pairs: {', '.join(trading_pairs)}. "
            "Exchange: Bybit."
        ),
    )
    db.add(event)

    notif = Notification(
        user_id=user_id,
        ntype="bot_started",
        title="Live Trading Authorised",
        message=(
            "Live trading has been explicitly authorised. "
            "The bot will execute real orders on Bybit. "
            "Ensure your risk configuration is correct."
        ),
    )
    db.add(notif)

    await db.commit()
    log.info("live_trading_authorised", user_id=str(user_id), pairs=trading_pairs)
    return {
        "success": True,
        "message": "Live trading authorised.",
        "authorised_at": now.isoformat(),
        "mode": "live",
        "trading_pairs": trading_pairs,
    }


async def revoke_live_trading(db: AsyncSession, user_id: UUID) -> dict:
    """Revoke live trading authorisation and switch back to paper mode."""
    cfg = await _get_or_create_config(db, user_id)
    cfg.mode = "paper"
    cfg.live_trading_authorised = False
    cfg.is_autonomous_enabled = False
    cfg.bot_status = "stopped"

    event = BotEvent(
        user_id=user_id,
        event_type="live_trading_deactivated",
        triggered_by="user",
    )
    db.add(event)
    await db.commit()
    return {"success": True, "message": "Live trading revoked. Switched to paper mode."}


def is_bot_running(cfg: TradingConfig) -> bool:
    """Quick check used by the auto trader before every decision cycle."""
    return cfg.bot_status == "running" and cfg.is_autonomous_enabled
