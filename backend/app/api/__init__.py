"""
EISHERT BOT — API package
Exports the master router that main.py mounts at /api.
"""
from fastapi import APIRouter

from app.api.routes.ai import router as ai_router
from app.api.routes.auth import router as auth_router
from app.api.routes.bot import router as bot_router
from app.api.routes.exchange import router as exchange_router
from app.api.routes.manual_trading import router as manual_trading_router
from app.api.routes.notifications import router as notifications_router
from app.api.routes.payments import router as payments_router
from app.api.routes.risk import router as risk_router
from app.api.routes.settings import router as settings_router
from app.api.routes.trading import router as trading_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(settings_router)
api_router.include_router(exchange_router)
api_router.include_router(bot_router)
api_router.include_router(trading_router)
api_router.include_router(manual_trading_router)
api_router.include_router(risk_router)
api_router.include_router(payments_router)
api_router.include_router(notifications_router)
api_router.include_router(ai_router)
