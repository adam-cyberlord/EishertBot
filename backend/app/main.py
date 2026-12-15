"""
EISHERT BOT — FastAPI Application Entrypoint
Registers middleware, routers and lifespan events.

Run with:
    cd backend
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api import api_router
from app.core.config import settings
from app.core.logging import get_logger
from app.database.connection import init_db
from app.scheduler import start_scheduler, stop_scheduler

log = get_logger("main")

# ── Rate limiter ──────────────────────────────────────────────
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[settings.RATE_LIMIT_DEFAULT],
)


# ── Lifespan ──────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    log.info("eishert_bot_starting", env=settings.APP_ENV, port=settings.APP_PORT)

    # Initialise database tables (dev convenience; use migrations.sql in production)
    if not settings.is_production:
        try:
            await init_db()
            log.info("database_tables_initialised")
        except Exception as exc:
            log.warning("db_init_failed", error=str(exc))

    # Start the background scheduler
    try:
        start_scheduler()
    except Exception as exc:
        log.warning("scheduler_start_failed", error=str(exc))

    log.info("eishert_bot_started")
    yield
    # Shutdown
    stop_scheduler()
    log.info("eishert_bot_stopped")


# ── App instance ──────────────────────────────────────────────
app = FastAPI(
    title="EISHERT BOT API",
    description=(
        "AI-powered cryptocurrency trading and financial management backend. "
        "Intelligent Trading. Disciplined Decisions."
    ),
    version="4.0.0",
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Rate limiting ─────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# ── Global error handler ──────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    log.error(
        "unhandled_exception",
        path=request.url.path,
        method=request.method,
        error=str(exc),
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again."},
    )


# ── Routers ───────────────────────────────────────────────────
app.include_router(api_router, prefix="/api")


# ── Health check ─────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health():
    from datetime import datetime, timezone
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": "4.0.0",
        "env": settings.APP_ENV,
        "bybit_testnet": settings.BYBIT_TESTNET,
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
    }


@app.get("/", tags=["Health"])
async def root():
    return {
        "app": "EISHERT BOT",
        "tagline": "Intelligent Trading. Disciplined Decisions.",
        "docs": "/docs",
        "api": "/api",
    }
