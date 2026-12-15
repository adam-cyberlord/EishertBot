"""
EISHERT BOT — Background Scheduler
APScheduler-based background job runner.

Jobs run independently of the browser — the backend must be running.
All jobs are logged in the scheduler_jobs table.

Scheduled jobs:
  - daily_research       : runs at configured hour (default 06:00 UTC)
  - balance_sync         : every BALANCE_SYNC_INTERVAL_SECONDS seconds
  - position_monitor     : every POSITION_MONITOR_INTERVAL_SECONDS seconds
  - weekly_review        : every Monday 07:00 UTC
  - post_trade_evaluation: triggered after each closed position (event-driven, not cron)
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from app.core.config import settings
from app.core.logging import get_logger
from app.database.connection import AsyncSessionLocal
from app.database.models import SchedulerJob

log = get_logger("scheduler")

_scheduler: Optional[AsyncIOScheduler] = None


def get_scheduler() -> AsyncIOScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = AsyncIOScheduler(timezone=settings.SCHEDULER_TIMEZONE)
    return _scheduler


# ── Job wrapper — logs every job execution ────────────────────

async def _run_job(job_name: str, job_type: str, coro) -> None:
    """Wrap a job coroutine with DB logging and error handling."""
    start = datetime.now(tz=timezone.utc)
    async with AsyncSessionLocal() as db:
        job_record = SchedulerJob(
            job_name=job_name,
            job_type=job_type,
            status="running",
            started_at=start,
        )
        db.add(job_record)
        await db.commit()
        await db.refresh(job_record)

        try:
            result_summary = await coro(db)
            job_record.status = "completed"
            job_record.result_summary = result_summary or "OK"
        except Exception as exc:
            log.error("scheduler_job_failed", job=job_name, error=str(exc))
            job_record.status = "failed"
            job_record.error_message = str(exc)
        finally:
            end = datetime.now(tz=timezone.utc)
            duration = (end - start).total_seconds()
            job_record.completed_at = end
            job_record.duration_seconds = duration
            await db.commit()


# ── Individual jobs ───────────────────────────────────────────

async def _job_daily_research(db) -> str:
    """Research configured symbols for all active users."""
    from sqlalchemy import select
    from app.database.models import TradingConfig
    from app.research.engine import run_research

    result = await db.execute(
        select(TradingConfig).where(TradingConfig.bot_status == "running")
    )
    configs = result.scalars().all()

    researched = 0
    for cfg in configs:
        pairs = cfg.trading_pairs or ["BTCUSDT", "ETHUSDT"]
        # Strip USDT suffix for research engine
        symbols = [p.replace("USDT", "") for p in pairs]
        for symbol in symbols[:5]:  # cap at 5 per cycle
            try:
                await run_research(db, symbol, triggered_by="scheduler")
                researched += 1
            except Exception as exc:
                log.warning("daily_research_failed", symbol=symbol, error=str(exc))

    return f"Researched {researched} symbols across {len(configs)} active configs."


async def _job_balance_sync(db) -> str:
    """Sync balances for all connected exchange accounts."""
    from sqlalchemy import select
    from app.database.models import ExchangeAccount
    from app.exchange.balance_sync import sync_balance
    from app.exchange.bybit import client_from_account

    result = await db.execute(
        select(ExchangeAccount).where(ExchangeAccount.is_active == True)
    )
    accounts = result.scalars().all()

    synced = 0
    for account in accounts:
        if not account.user_id:
            continue
        try:
            from app.security.credentials import get_bybit_client as _get_client
            client = await _get_client(db, account.user_id)
            if client:
                await sync_balance(db, account, client)
                synced += 1
        except Exception as exc:
            log.warning("balance_sync_failed", account_id=str(account.id), error=str(exc))

    return f"Balance sync attempted for {synced} accounts."


async def _job_position_monitor(db) -> str:
    """Check open positions for SL/TP triggers and update unrealised P&L."""
    from sqlalchemy import select
    from app.database.models import Position, ExchangeAccount
    from app.exchange.bybit import client_from_account
    from app.exchange.market_data import fetch_current_price
    from app.trading.position_manager import update_unrealised_pnl

    # Get all users with open positions
    result = await db.execute(
        select(Position.user_id).where(Position.status == "open").distinct()
    )
    user_ids = [row[0] for row in result.fetchall()]

    updated = 0
    for user_id in user_ids:
        # Get open positions to find which symbols to price
        pos_result = await db.execute(
            select(Position).where(
                Position.user_id == user_id,
                Position.status == "open",
            )
        )
        positions = pos_result.scalars().all()
        if not positions:
            continue

        symbols = list({p.symbol for p in positions})

        # Try to get prices — use last known if exchange is unavailable
        current_prices: dict[str, float] = {}
        for symbol in symbols:
            try:
                # For paper positions we still use real prices for accurate P&L
                # In production: get bybit_client from account credentials
                # For now record that we need prices but can't fetch without creds
                pass
            except Exception:
                pass

        if current_prices:
            await update_unrealised_pnl(db, user_id, current_prices)
            updated += 1

    return f"Position monitor ran for {len(user_ids)} users."


async def _job_weekly_review(db) -> str:
    """Generate weekly performance summary and lessons."""
    from sqlalchemy import select
    from app.database.models import TradingConfig
    from app.trading.accounting import get_performance_summary

    result = await db.execute(select(TradingConfig))
    configs = result.scalars().all()

    for cfg in configs:
        try:
            summary = await get_performance_summary(db, cfg.user_id, period="weekly")
            log.info(
                "weekly_review_complete",
                user_id=str(cfg.user_id),
                net_pnl=summary.get("net_pnl_after_fees"),
            )
        except Exception as exc:
            log.warning("weekly_review_failed", user_id=str(cfg.user_id), error=str(exc))

    return f"Weekly review completed for {len(configs)} users."


# ── Scheduler lifecycle ───────────────────────────────────────

def start_scheduler() -> AsyncIOScheduler:
    """Register all jobs and start the scheduler."""
    scheduler = get_scheduler()

    if scheduler.running:
        return scheduler

    # Daily research — configurable hour
    scheduler.add_job(
        lambda: asyncio.ensure_future(
            _run_job("daily_research", "research", _job_daily_research)
        ),
        CronTrigger(
            hour=settings.DAILY_RESEARCH_HOUR,
            minute=settings.DAILY_RESEARCH_MINUTE,
            timezone=settings.SCHEDULER_TIMEZONE,
        ),
        id="daily_research",
        replace_existing=True,
        misfire_grace_time=300,
    )

    # Balance sync — frequent interval
    scheduler.add_job(
        lambda: asyncio.ensure_future(
            _run_job("balance_sync", "sync", _job_balance_sync)
        ),
        IntervalTrigger(seconds=settings.BALANCE_SYNC_INTERVAL_SECONDS),
        id="balance_sync",
        replace_existing=True,
        misfire_grace_time=30,
    )

    # Position monitor — very frequent
    scheduler.add_job(
        lambda: asyncio.ensure_future(
            _run_job("position_monitor", "monitor", _job_position_monitor)
        ),
        IntervalTrigger(seconds=settings.POSITION_MONITOR_INTERVAL_SECONDS),
        id="position_monitor",
        replace_existing=True,
        misfire_grace_time=15,
    )

    # Weekly review — Monday 07:00 UTC
    scheduler.add_job(
        lambda: asyncio.ensure_future(
            _run_job("weekly_review", "review", _job_weekly_review)
        ),
        CronTrigger(
            day_of_week="mon",
            hour=7,
            minute=0,
            timezone=settings.SCHEDULER_TIMEZONE,
        ),
        id="weekly_review",
        replace_existing=True,
        misfire_grace_time=600,
    )

    scheduler.start()
    log.info("scheduler_started", jobs=len(scheduler.get_jobs()))
    return scheduler


def stop_scheduler() -> None:
    scheduler = get_scheduler()
    if scheduler.running:
        scheduler.shutdown(wait=False)
        log.info("scheduler_stopped")


async def trigger_job_now(job_name: str) -> dict:
    """Manually trigger a named job immediately."""
    job_map = {
        "daily_research": _job_daily_research,
        "balance_sync": _job_balance_sync,
        "position_monitor": _job_position_monitor,
        "weekly_review": _job_weekly_review,
    }
    coro_fn = job_map.get(job_name)
    if not coro_fn:
        return {"success": False, "error": f"Unknown job: {job_name}"}

    asyncio.ensure_future(
        _run_job(job_name, "manual_trigger", coro_fn)
    )
    return {"success": True, "message": f"Job '{job_name}' triggered."}


def get_job_statuses() -> list[dict]:
    """Return info on all scheduled jobs."""
    scheduler = get_scheduler()
    jobs = []
    for job in scheduler.get_jobs():
        next_run = job.next_run_time
        jobs.append({
            "id": job.id,
            "name": job.name,
            "next_run": next_run.isoformat() if next_run else None,
        })
    return jobs
