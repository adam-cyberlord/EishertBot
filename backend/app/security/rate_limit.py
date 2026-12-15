"""
EISHERT BOT — Rate Limiting
SlowAPI (Starlette middleware) with per-route limits.
"""
from __future__ import annotations

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[settings.RATE_LIMIT_DEFAULT],
)


def get_limiter() -> Limiter:
    return limiter
