"""
EISHERT BOT — API Credentials Service
Saves, loads, rotates and deletes encrypted API credentials.
Provides a Bybit client factory that decrypts credentials on demand.

Security contract:
  - Credentials are encrypted before writing to the database.
  - Decrypted values are only held in memory during the request lifetime.
  - The decrypted value is NEVER returned through any API response.
  - key_hint (last 4 chars) is the only plaintext stored for display.
  - Rotation overwrites the old ciphertext — previous value is gone.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import ApiCredential
from app.security.encryption import decrypt, encrypt, mask_key

log = get_logger("credentials")

PROVIDER_OPENAI = "openai"
PROVIDER_BYBIT  = "bybit"
PROVIDER_TRADINGVIEW = "tradingview"


# ── Save ──────────────────────────────────────────────────────

async def save_credential(
    db: AsyncSession,
    user_id: UUID,
    provider: str,
    api_key: Optional[str] = None,
    api_secret: Optional[str] = None,
    extra_config: Optional[dict] = None,
    label: Optional[str] = None,
) -> ApiCredential:
    """
    Encrypt and persist API credentials.
    If a record for this user+provider already exists, it is replaced (rotation).

    Keyless integrations (e.g. TradingView embed widgets) may omit api_key:
    only configuration flags in extra_config are stored, with no ciphertext.
    """
    if provider == PROVIDER_TRADINGVIEW:
        # TradingView widgets are officially keyless — refuse any pseudo-key.
        api_key = None
        api_secret = None

    encrypted_key = None
    encrypted_secret = None
    hint = None
    if api_key and api_key.strip():
        if not api_key.strip():
            raise ValueError("API key cannot be empty.")
        encrypted_key    = encrypt(api_key.strip())
        encrypted_secret = encrypt(api_secret.strip()) if api_secret and api_secret.strip() else None
        hint             = mask_key(api_key.strip())

    # Upsert — replace existing record for same user+provider
    result = await db.execute(
        select(ApiCredential).where(
            ApiCredential.user_id == user_id,
            ApiCredential.provider == provider,
        )
    )
    cred = result.scalar_one_or_none()

    if cred:
        cred.encrypted_key    = encrypted_key
        cred.encrypted_secret = encrypted_secret
        cred.key_hint         = hint
        cred.extra_config     = extra_config or cred.extra_config or {}
        cred.label            = label or cred.label
        cred.is_active        = True
        cred.connection_status = "not_tested"
        cred.last_test_error  = None
        cred.updated_at       = datetime.now(tz=timezone.utc)
    else:
        cred = ApiCredential(
            user_id=user_id,
            provider=provider,
            label=label or provider.capitalize(),
            encrypted_key=encrypted_key,
            encrypted_secret=encrypted_secret,
            key_hint=hint,
            extra_config=extra_config or {},
            is_active=True,
            connection_status="not_tested",
        )
        db.add(cred)

    await db.commit()
    await db.refresh(cred)
    log.info("credential_saved", user_id=str(user_id), provider=provider)
    return cred


# ── Load ──────────────────────────────────────────────────────

async def get_credential(
    db: AsyncSession,
    user_id: UUID,
    provider: str,
) -> Optional[ApiCredential]:
    """Return the credential record (ciphertext). Does NOT decrypt."""
    result = await db.execute(
        select(ApiCredential).where(
            ApiCredential.user_id == user_id,
            ApiCredential.provider == provider,
            ApiCredential.is_active == True,
        )
    )
    return result.scalar_one_or_none()


async def load_decrypted_key(
    db: AsyncSession,
    user_id: UUID,
    provider: str,
) -> Optional[str]:
    """Decrypt and return the API key. Returns None if not configured."""
    cred = await get_credential(db, user_id, provider)
    if not cred or not cred.encrypted_key:
        return None
    try:
        return decrypt(cred.encrypted_key)
    except ValueError as exc:
        log.error("credential_decrypt_failed", provider=provider, error=str(exc))
        return None


async def load_decrypted_pair(
    db: AsyncSession,
    user_id: UUID,
    provider: str,
) -> tuple[Optional[str], Optional[str]]:
    """Return (decrypted_key, decrypted_secret). Either may be None."""
    cred = await get_credential(db, user_id, provider)
    if not cred:
        return None, None
    key = None
    secret = None
    if cred.encrypted_key:
        try:
            key = decrypt(cred.encrypted_key)
        except ValueError:
            pass
    if cred.encrypted_secret:
        try:
            secret = decrypt(cred.encrypted_secret)
        except ValueError:
            pass
    return key, secret


# ── Delete / Revoke ───────────────────────────────────────────

async def delete_credential(
    db: AsyncSession,
    user_id: UUID,
    provider: str,
) -> bool:
    """Soft-delete (deactivate) a credential. The encrypted data is wiped."""
    result = await db.execute(
        select(ApiCredential).where(
            ApiCredential.user_id == user_id,
            ApiCredential.provider == provider,
        )
    )
    cred = result.scalar_one_or_none()
    if not cred:
        return False

    # Zero out encrypted fields
    cred.encrypted_key    = None
    cred.encrypted_secret = None
    cred.key_hint         = None
    cred.is_active        = False
    cred.connection_status = "not_tested"
    await db.commit()
    log.info("credential_deleted", user_id=str(user_id), provider=provider)
    return True


# ── Status update ─────────────────────────────────────────────

async def update_connection_status(
    db: AsyncSession,
    user_id: UUID,
    provider: str,
    status: str,
    error: Optional[str] = None,
) -> None:
    """Record the result of a connection test."""
    result = await db.execute(
        select(ApiCredential).where(
            ApiCredential.user_id == user_id,
            ApiCredential.provider == provider,
        )
    )
    cred = result.scalar_one_or_none()
    if not cred:
        return
    cred.connection_status = status
    cred.last_tested       = datetime.now(tz=timezone.utc)
    cred.last_test_error   = error
    await db.commit()


# ── Summary (safe for frontend) ───────────────────────────────

def credential_summary(cred: Optional[ApiCredential]) -> dict:
    """
    Return a safe dict for the frontend.
    Never includes the decrypted key or secret.
    """
    if not cred or not cred.is_active:
        return {
            "configured": False,
            "connection_status": "not_configured",
            "key_hint": None,
            "extra_config": {},
            "last_tested": None,
        }
    return {
        "configured": True,
        "provider": cred.provider,
        "label": cred.label,
        "key_hint": cred.key_hint,
        "extra_config": cred.extra_config or {},
        "connection_status": cred.connection_status,
        "last_tested": cred.last_tested.isoformat() if cred.last_tested else None,
        "last_test_error": cred.last_test_error,
    }


# ── Bybit client factory ──────────────────────────────────────

async def get_bybit_client(
    db: AsyncSession,
    user_id: UUID,
):
    """
    Load decrypted Bybit credentials and return a configured BybitClient.
    Returns None if credentials are not configured.
    This is the single authorised way to create a BybitClient in production.
    """
    from app.exchange.bybit import BybitClient
    from app.database.models import ExchangeAccount
    from sqlalchemy import select as _select

    api_key, api_secret = await load_decrypted_pair(db, user_id, PROVIDER_BYBIT)
    if not api_key or not api_secret:
        return None

    # Read testnet setting from ExchangeAccount
    result = await db.execute(
        _select(ExchangeAccount).where(
            ExchangeAccount.user_id == user_id,
            ExchangeAccount.is_active == True,
        )
    )
    account = result.scalar_one_or_none()
    is_testnet = account.is_testnet if account else True

    return BybitClient(api_key=api_key, api_secret=api_secret, is_testnet=is_testnet)


async def get_openai_key(db: AsyncSession, user_id: UUID) -> Optional[str]:
    """
    Load the user's OpenAI API key (decrypted).
    Falls back to the environment variable if not configured per-user.
    """
    from app.core.config import settings
    key = await load_decrypted_key(db, user_id, PROVIDER_OPENAI)
    if key:
        return key
    # Fallback to env var (system-wide default)
    return settings.OPENAI_API_KEY or None
