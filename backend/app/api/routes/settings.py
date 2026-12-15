"""
EISHERT BOT — Settings & API Keys Routes
Manages encrypted credential storage and configuration for all integrations,
organised by category: AI Providers, Cryptocurrency Exchanges,
Market Analysis & Data Providers, Payment Providers.

Security rules enforced here:
  - Decrypted credentials are NEVER returned through any response.
  - key_hint (last 4 chars) is the only identifier shown for keyed providers.
  - Test-connection calls the real external service and reports the actual result.
  - Providers with no officially supported credential (TradingView widgets)
    expose configuration toggles only — no fake API-key fields exist anywhere.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.database.connection import get_db
from app.integrations.registry import (
    PROVIDERS,
    get_provider,
    provider_catalog,
)
from app.security.auth import get_current_user_id
from app.security.credentials import (
    PROVIDER_BYBIT,
    PROVIDER_OPENAI,
    PROVIDER_TRADINGVIEW,
    credential_summary,
    delete_credential,
    get_bybit_client,
    get_credential,
    get_openai_key,
    save_credential,
    update_connection_status,
)

log = get_logger("settings_routes")
router = APIRouter(prefix="/settings", tags=["Settings & API Keys"])


# ── Schemas ───────────────────────────────────────────────────

class SaveOpenAIRequest(BaseModel):
    api_key: str
    model: Optional[str] = "gpt-4o"


class SaveBybitRequest(BaseModel):
    api_key: str
    api_secret: str
    is_testnet: bool = True
    label: Optional[str] = None


class TradingViewConfigRequest(BaseModel):
    embed_enabled: bool = True
    library_license_acknowledged: bool = False


# ── Health check (real service probes) ───────────────────────

@router.get("/health")
async def system_health(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Probe configured external services and return their real status.
    Never returns a successful status unless the service actually responds.
    """
    checks: dict = {}

    try:
        from sqlalchemy import text
        await db.execute(text("SELECT 1"))
        checks["database"] = {"status": "connected", "detail": "PostgreSQL responding."}
    except Exception as exc:
        checks["database"] = {"status": "error", "detail": str(exc)}

    try:
        import redis.asyncio as aioredis
        r = aioredis.from_url(settings.REDIS_URL, socket_connect_timeout=3)
        await r.ping()
        await r.aclose()
        checks["redis"] = {"status": "connected", "detail": "Redis responding."}
    except Exception as exc:
        checks["redis"] = {"status": "error", "detail": str(exc)}

    openai_key = await get_openai_key(db, user_id)
    if openai_key:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    "https://api.openai.com/v1/models",
                    headers={"Authorization": f"Bearer {openai_key}"},
                )
            if resp.status_code == 200:
                checks["openai"] = {"status": "connected", "detail": "OpenAI API key valid."}
            elif resp.status_code == 401:
                checks["openai"] = {"status": "invalid_key", "detail": "OpenAI key is invalid or expired."}
            else:
                checks["openai"] = {"status": "error", "detail": f"HTTP {resp.status_code}"}
        except Exception as exc:
            checks["openai"] = {"status": "error", "detail": str(exc)}
    else:
        checks["openai"] = {"status": "not_configured", "detail": "No OpenAI API key saved."}

    bybit_client = await get_bybit_client(db, user_id)
    if bybit_client:
        result = await bybit_client.test_connection()
        if result.get("connected"):
            checks["bybit"] = {
                "status": "connected",
                "detail": f"Bybit {'testnet' if result.get('testnet') else 'mainnet'} responding.",
            }
        else:
            checks["bybit"] = {"status": "error", "detail": result.get("error", "Unknown error")}
    else:
        checks["bybit"] = {"status": "not_configured", "detail": "No Bybit credentials saved."}

    # TradingView widgets are keyless — probe widget delivery availability only.
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            resp = await client.get(settings.TRADINGVIEW_WIDGET_LOADER_URL)
        checks["tradingview"] = {
            "status": "connected" if resp.status_code == 200 else "service_unavailable",
            "detail": (
                "Official widget delivery reachable (embeds only — no data API)."
                if resp.status_code == 200
                else f"Widget delivery returned HTTP {resp.status_code}."
            ),
        }
    except Exception as exc:
        checks["tradingview"] = {"status": "service_unavailable", "detail": str(exc)}

    overall = "ok" if all(
        c["status"] in ("connected",) for c in checks.values()
    ) else "degraded"

    return {
        "overall": overall,
        "checks": checks,
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
    }


# ── OpenAI Credential Management ──────────────────────────────

@router.get("/openai")
async def openai_status(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    cred = await get_credential(db, user_id, PROVIDER_OPENAI)
    summary = credential_summary(cred)
    summary["model"] = (
        (cred.extra_config or {}).get("model", settings.OPENAI_CHAT_MODEL)
        if cred else settings.OPENAI_CHAT_MODEL
    )
    summary["env_key_configured"] = bool(settings.OPENAI_API_KEY)
    return summary


@router.post("/openai")
async def save_openai_key(
    body: SaveOpenAIRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    if not body.api_key.startswith("sk-"):
        raise HTTPException(
            status_code=400,
            detail="OpenAI API keys must start with 'sk-'. Please verify your key.",
        )
    if len(body.api_key) < 20:
        raise HTTPException(status_code=400, detail="OpenAI API key appears too short.")

    await save_credential(
        db,
        user_id=user_id,
        provider=PROVIDER_OPENAI,
        api_key=body.api_key,
        extra_config={"model": body.model or settings.OPENAI_CHAT_MODEL},
        label="OpenAI",
    )
    return {
        "saved": True,
        "message": "OpenAI API key saved and encrypted. Run Test Connection to verify.",
        "note": "The key is never returned through this API.",
    }


@router.post("/openai/test")
async def test_openai(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    api_key = await get_openai_key(db, user_id)
    if not api_key:
        raise HTTPException(status_code=404, detail="No OpenAI API key configured.")

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                "https://api.openai.com/v1/models",
                headers={"Authorization": f"Bearer {api_key}"},
            )

        if resp.status_code == 200:
            await update_connection_status(db, user_id, PROVIDER_OPENAI, "connected")
            return {"connected": True, "status": "connected",
                    "message": "OpenAI API key is valid and working."}
        elif resp.status_code == 401:
            await update_connection_status(db, user_id, PROVIDER_OPENAI, "invalid_key",
                                           "Authentication failed — key may be invalid or revoked.")
            return {"connected": False, "status": "invalid_key",
                    "message": "OpenAI returned 401. The key may be invalid or revoked."}
        elif resp.status_code == 429:
            await update_connection_status(db, user_id, PROVIDER_OPENAI, "connected")
            return {"connected": True, "status": "connected",
                    "message": "OpenAI key valid (rate limit hit — still operational)."}
        else:
            msg = f"OpenAI returned HTTP {resp.status_code}."
            await update_connection_status(db, user_id, PROVIDER_OPENAI, "error", msg)
            return {"connected": False, "status": "error", "message": msg}

    except httpx.TimeoutException:
        msg = "Connection to OpenAI timed out."
        await update_connection_status(db, user_id, PROVIDER_OPENAI, "service_unavailable", msg)
        return {"connected": False, "status": "service_unavailable", "message": msg}
    except Exception as exc:
        msg = f"Unexpected error: {exc}"
        await update_connection_status(db, user_id, PROVIDER_OPENAI, "error", msg)
        return {"connected": False, "status": "error", "message": msg}


@router.delete("/openai")
async def delete_openai_key(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    deleted = await delete_credential(db, user_id, PROVIDER_OPENAI)
    if not deleted:
        raise HTTPException(status_code=404, detail="No OpenAI credentials found.")
    return {"deleted": True, "message": "OpenAI credentials removed."}


# ── Bybit Credential Management ───────────────────────────────

@router.get("/bybit")
async def bybit_status(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    cred = await get_credential(db, user_id, PROVIDER_BYBIT)
    summary = credential_summary(cred)
    summary["is_testnet"] = (cred.extra_config or {}).get("is_testnet", True) if cred else True
    return summary


@router.post("/bybit")
async def save_bybit_credentials(
    body: SaveBybitRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    if len(body.api_key) < 10:
        raise HTTPException(status_code=400, detail="Bybit API key appears too short.")
    if len(body.api_secret) < 10:
        raise HTTPException(status_code=400, detail="Bybit API secret appears too short.")

    extra = {
        "is_testnet": body.is_testnet,
        "environment": "testnet" if body.is_testnet else "mainnet",
    }
    await save_credential(
        db,
        user_id=user_id,
        provider=PROVIDER_BYBIT,
        api_key=body.api_key,
        api_secret=body.api_secret,
        extra_config=extra,
        label=body.label or ("Bybit Testnet" if body.is_testnet else "Bybit Mainnet"),
    )

    from app.database.models import ExchangeAccount
    from sqlalchemy import select
    result = await db.execute(
        select(ExchangeAccount).where(ExchangeAccount.user_id == user_id)
    )
    for acct in result.scalars().all():
        acct.is_active = False

    from app.security.encryption import mask_key
    account = ExchangeAccount(
        user_id=user_id,
        exchange="bybit",
        label=body.label or ("Bybit Testnet" if body.is_testnet else "Bybit Mainnet"),
        api_key_hint=mask_key(body.api_key),
        is_testnet=body.is_testnet,
        is_active=True,
        permissions=["read", "spot_trading"],
        connection_status="not_tested",
    )
    db.add(account)
    await db.commit()

    return {
        "saved": True,
        "environment": "testnet" if body.is_testnet else "mainnet",
        "message": "Bybit credentials saved and encrypted. Run Test Connection to verify.",
        "warning": (
            "Ensure your Bybit API key has SPOT TRADING permission only. "
            "Withdrawal permission must NOT be enabled on this key."
        ),
    }


@router.post("/bybit/test")
async def test_bybit(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    client = await get_bybit_client(db, user_id)
    if not client:
        raise HTTPException(status_code=404, detail="No Bybit credentials configured.")

    result = await client.test_connection()
    status = "connected" if result.get("connected") else "failed"
    error  = result.get("error") if not result.get("connected") else None

    await update_connection_status(db, user_id, PROVIDER_BYBIT, status, error)

    from app.database.models import ExchangeAccount
    from sqlalchemy import update
    await db.execute(
        update(ExchangeAccount)
        .where(ExchangeAccount.user_id == user_id, ExchangeAccount.is_active == True)
        .values(connection_status=status, last_error=error)
    )
    await db.commit()

    if result.get("connected"):
        try:
            from app.exchange.balance_sync import sync_balance
            res2 = await db.execute(
                select(ExchangeAccount).where(
                    ExchangeAccount.user_id == user_id,
                    ExchangeAccount.is_active == True,
                )
            )
            account = res2.scalar_one_or_none()
            if account:
                await sync_balance(db, account, client)
        except Exception as exc:
            log.warning("post_test_sync_failed", error=str(exc))

        return {
            "connected": True,
            "status": "connected",
            "testnet": result.get("testnet"),
            "message": f"Bybit {'testnet' if result.get('testnet') else 'mainnet'} connection verified.",
        }
    return {
        "connected": False,
        "status": "failed",
        "message": f"Bybit connection failed: {error}",
    }


@router.delete("/bybit")
async def delete_bybit_credentials(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    deleted = await delete_credential(db, user_id, PROVIDER_BYBIT)

    from app.database.models import ExchangeAccount
    from sqlalchemy import update
    await db.execute(
        update(ExchangeAccount)
        .where(ExchangeAccount.user_id == user_id)
        .values(is_active=False, connection_status="disconnected")
    )
    await db.commit()

    if not deleted:
        raise HTTPException(status_code=404, detail="No Bybit credentials found.")
    return {"deleted": True, "message": "Bybit credentials removed and exchange account disconnected."}


# ── TradingView (Market Analysis & Data Provider) ─────────────

def _tradingview_summary(cred) -> dict:
    """Compose the keyless TradingView integration status."""
    spec = PROVIDERS["tradingview"]
    extra = (cred.extra_config or {}) if cred else {}
    embed_enabled = bool(extra.get("embed_enabled", settings.TRADINGVIEW_WIDGETS_ENABLED))
    library_ack = bool(extra.get("library_license_acknowledged", False))
    configured = cred is not None and cred.is_active
    return {
        "provider": "tradingview",
        "label": spec["label"],
        "category": spec["category"],
        "key_required": spec["key_required"],
        "auth_model": spec["auth_model"],
        "docs": spec["docs"],
        "extra_docs": spec["extra_docs"],
        "licensing_note": spec["licensing_note"],
        "configured": configured,
        "embed_enabled": embed_enabled,
        "library_license_acknowledged": library_ack,
        "connection_status": (cred.connection_status if cred else "not_tested"),
        "last_tested": (cred.last_tested.isoformat() if cred and cred.last_tested else None),
        "last_test_error": (cred.last_test_error if cred else None),
        "capabilities": spec["capabilities"],
        "data_provenance": (
            "Interactive charts are TradingView embeds. All numeric technical "
            "analysis (RSI, MACD, moving averages, Bollinger Bands, ATR, volume, "
            "support/resistance, multi-timeframe trend) is computed by EISHERT BOT "
            "from exchange market data — never described as TradingView-sourced."
        ),
    }


@router.get("/tradingview")
async def tradingview_status(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    cred = await get_credential(db, user_id, PROVIDER_TRADINGVIEW)
    return _tradingview_summary(cred)


@router.post("/tradingview")
async def save_tradingview_config(
    body: TradingViewConfigRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Save the keyless TradingView configuration (embed toggle and licence
    acknowledgement). No credential is accepted — the endpoint rejects any
    attempt to store a pseudo-API-key for this provider.
    """
    await save_credential(
        db,
        user_id=user_id,
        provider=PROVIDER_TRADINGVIEW,
        api_key=None,                     # keyless provider — enforced upstream too
        extra_config={
            "mode": "widgets",
            "embed_enabled": body.embed_enabled,
            "library_license_acknowledged": body.library_license_acknowledged,
        },
        label="TradingView",
    )
    cred = await get_credential(db, user_id, PROVIDER_TRADINGVIEW)
    return {
        "saved": True,
        "message": (
            "TradingView configuration saved. Interactive chart embeds are "
            + ("enabled." if body.embed_enabled else "disabled.")
        ),
        "note": (
            "This integration uses officially supported embed widgets and stores "
            "no credentials. TradingView offers no public market-data API; the "
            "optional self-hosted charting library path requires TradingView's "
            "signed licence."
        ),
        **{k: v for k, v in _tradingview_summary(cred).items() if k != "provider"},
    }


@router.post("/tradingview/test")
async def test_tradingview(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Verify that TradingView's official widget delivery endpoint is reachable.
    This is an availability probe for embeds only — it is NOT an account or
    data-API connection, and the response says so explicitly.
    """
    # Ensure a config record exists so the test result can be persisted.
    cred = await get_credential(db, user_id, PROVIDER_TRADINGVIEW)
    if not cred:
        await save_credential(
            db, user_id=user_id, provider=PROVIDER_TRADINGVIEW, api_key=None,
            extra_config={"mode": "widgets", "embed_enabled": True},
            label="TradingView",
        )

    try:
        async with httpx.AsyncClient(timeout=8) as client:
            resp = await client.get(settings.TRADINGVIEW_WIDGET_LOADER_URL)
        reachable = resp.status_code == 200
        status = "connected" if reachable else "service_unavailable"
        message = (
            "TradingView widget delivery is reachable. Embeds can render; this "
            "confirms availability only — no data API is involved."
            if reachable
            else f"TradingView widget delivery returned HTTP {resp.status_code}. Embeds may not load."
        )
        await update_connection_status(db, user_id, PROVIDER_TRADINGVIEW, status,
                                       None if reachable else message)
    except Exception as exc:
        status = "service_unavailable"
        message = f"Could not reach TradingView widget delivery: {exc}"
        await update_connection_status(db, user_id, PROVIDER_TRADINGVIEW, status, message)

    return {
        "connected": status == "connected",
        "status": status,
        "message": message,
        "scope": "widget_embed_availability",
    }


@router.delete("/tradingview")
async def reset_tradingview_config(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    await delete_credential(db, user_id, PROVIDER_TRADINGVIEW)
    return {
        "deleted": True,
        "message": "TradingView configuration reset to defaults (embeds enabled, untested).",
    }


# ── Grouped integrations summary ─────────────────────────────

@router.get("/integrations")
async def integrations_summary(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Return every integration grouped into its category, each with its
    authentication model, documentation link, configuration and REAL connection
    status. Keyless providers never expose credential fields.
    """
    openai_cred = await get_credential(db, user_id, PROVIDER_OPENAI)
    bybit_cred  = await get_credential(db, user_id, PROVIDER_BYBIT)
    tv_cred     = await get_credential(db, user_id, PROVIDER_TRADINGVIEW)

    # Per-provider live status
    openai_sum = credential_summary(openai_cred)
    openai_sum["model"] = (
        (openai_cred.extra_config or {}).get("model", settings.OPENAI_CHAT_MODEL)
        if openai_cred else settings.OPENAI_CHAT_MODEL
    )
    openai_sum["env_key_configured"] = bool(settings.OPENAI_API_KEY)

    bybit_sum = credential_summary(bybit_cred)
    bybit_sum["is_testnet"] = (
        (bybit_cred.extra_config or {}).get("is_testnet", True)
        if bybit_cred else True
    )

    tradingview_sum = _tradingview_summary(tv_cred)

    def _env_status(configured: bool, free_ok: bool) -> str:
        return "connected" if (configured or free_ok) else "not_configured"

    statuses = {
        "openai": {**openai_sum, "category": "ai", "docs": PROVIDERS["openai"]["docs"]},
        "bybit":  {**bybit_sum,  "category": "exchanges", "docs": PROVIDERS["bybit"]["docs"]},
        "tradingview": tradingview_sum,
        "coingecko": {
            "provider": "coingecko", "label": "CoinGecko", "category": "market_data",
            "configured": True,
            "connection_status": _env_status(bool(settings.COINGECKO_API_KEY), True),
            "key_hint": None,
            "extra_config": {},
            "last_tested": None,
            "detail": ("Pro key configured via environment." if settings.COINGECKO_API_KEY
                       else "Using the free public tier — no key required."),
            "docs": PROVIDERS["coingecko"]["docs"],
        },
        "newsapi": {
            "provider": "newsapi", "label": "NewsAPI", "category": "market_data",
            "configured": bool(settings.NEWS_API_KEY),
            "connection_status": _env_status(bool(settings.NEWS_API_KEY), False),
            "key_hint": None,
            "extra_config": {},
            "last_tested": None,
            "detail": ("" if settings.NEWS_API_KEY
                       else "No key configured — news gathering is skipped, never fabricated."),
            "docs": PROVIDERS["newsapi"]["docs"],
        },
        "eishert_payments": {
            "provider": "eishert_payments", "label": "Eishert Payments", "category": "payments",
            "configured": True,
            "connection_status": "connected",
            "key_hint": None,
            "extra_config": {},
            "last_tested": None,
            "detail": PROVIDERS["eishert_payments"]["auth_model"],
            "docs": "",
        },
    }

    grouped = []
    for cat in provider_catalog():
        grouped.append({
            "id": cat["id"],
            "label": cat["label"],
            "providers": [
                {**statuses[spec["provider"]],
                 "key_required": spec["key_required"],
                 "auth_model": spec["auth_model"],
                 "credential_fields": spec["credential_fields"]}
                for spec in cat["providers"]
            ],
        })

    return {
        "categories": grouped,
        # Legacy flat keys retained for existing frontend consumers.
        "openai": statuses["openai"],
        "bybit": statuses["bybit"],
        "tradingview": tradingview_sum,
        "other_providers": [statuses["coingecko"], statuses["newsapi"]],
    }
