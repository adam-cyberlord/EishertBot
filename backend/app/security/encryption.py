"""
EISHERT BOT — Credential Encryption Service
AES-256-GCM symmetric encryption for API keys stored at rest.

Encryption key derivation:
  - Master key = PBKDF2-HMAC-SHA256(SECRET_KEY, salt=APP_NAME, iterations=200_000)
  - Each ciphertext gets its own random 12-byte IV (nonce).
  - Stored format (base64-url-safe): <IV:12 bytes><TAG:16 bytes><CIPHERTEXT>

Security properties:
  - Confidentiality: AES-256-GCM.
  - Authenticity: GCM authentication tag — detects tampering.
  - IV uniqueness: random per encryption — prevents nonce reuse.
  - The raw SECRET_KEY never touches the database.
  - Decryption failure raises ValueError — callers must handle this, never swallow it.

This module has no FastAPI or SQLAlchemy dependencies — it is pure crypto.
"""
from __future__ import annotations

import base64
import hashlib
import os
from typing import Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

from app.core.config import settings

# ── Key derivation ────────────────────────────────────────────

_DERIVED_KEY: Optional[bytes] = None


def _get_encryption_key() -> bytes:
    """
    Derive a 32-byte (256-bit) encryption key from the application SECRET_KEY.
    Result is cached in the module for the process lifetime.
    Never call this during import — only on first use.
    """
    global _DERIVED_KEY
    if _DERIVED_KEY is not None:
        return _DERIVED_KEY

    secret = settings.SECRET_KEY.encode("utf-8")
    if len(secret) < 16:
        raise RuntimeError(
            "SECRET_KEY is too short for secure credential encryption. "
            "Set a SECRET_KEY of at least 32 random characters in your .env file."
        )

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"eishert_bot_credentials_v1",
        iterations=200_000,
        backend=default_backend(),
    )
    _DERIVED_KEY = kdf.derive(secret)
    return _DERIVED_KEY


# ── Encrypt / Decrypt ─────────────────────────────────────────

def encrypt(plaintext: str) -> str:
    """
    Encrypt a plaintext string.
    Returns a base64-url-safe string: base64(iv + ciphertext_with_tag).
    The GCM tag (16 bytes) is embedded in the ciphertext by AESGCM.
    """
    if not plaintext:
        raise ValueError("Cannot encrypt an empty string.")

    key = _get_encryption_key()
    iv = os.urandom(12)   # 96-bit nonce — NIST recommended for GCM
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(iv, plaintext.encode("utf-8"), associated_data=None)
    blob = iv + ciphertext  # IV(12) + CIPHERTEXT+TAG
    return base64.urlsafe_b64encode(blob).decode("ascii")


def decrypt(encrypted: str) -> str:
    """
    Decrypt a base64-url-safe ciphertext produced by encrypt().
    Raises ValueError if the ciphertext has been tampered with or the key is wrong.
    """
    if not encrypted:
        raise ValueError("Cannot decrypt an empty string.")

    try:
        blob = base64.urlsafe_b64decode(encrypted.encode("ascii"))
    except Exception:
        raise ValueError("Invalid encrypted credential format.")

    if len(blob) < 29:   # 12 (IV) + 16 (tag) + 1 (min ciphertext)
        raise ValueError("Encrypted credential is too short to be valid.")

    iv = blob[:12]
    ciphertext = blob[12:]
    key = _get_encryption_key()
    aesgcm = AESGCM(key)

    try:
        plaintext = aesgcm.decrypt(iv, ciphertext, associated_data=None)
    except Exception:
        raise ValueError(
            "Credential decryption failed. The data may have been tampered with "
            "or the encryption key has changed."
        )

    return plaintext.decode("utf-8")


def mask_key(key: str, visible_chars: int = 4) -> str:
    """Return a masked version of an API key for safe display."""
    if not key or len(key) <= visible_chars:
        return "***"
    return "•" * (len(key) - visible_chars) + key[-visible_chars:]
