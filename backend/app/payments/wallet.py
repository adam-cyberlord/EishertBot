"""
EISHERT BOT — Eishert Payments Service
USDT receive/send, payment requests, transaction history.

Architecture notes:
  - EISHERT BOT does not custody private keys.
  - Receiving USDT shows the user's configured deposit address (from exchange or
    external wallet provider), not an EISHERT BOT-generated private key.
  - Sending USDT goes through Bybit's withdrawal API (requires SEPARATE withdrawal
    key — NOT the trading key). In the initial version, send operations record the
    intent and present instructions; actual on-chain transfer requires the user to
    confirm on Bybit or via a supported wallet service.
  - P2P functionality has been REMOVED per Prompt 3 specification. Users handle P2P
    directly on their exchange.
  - Payment requests generate a reference code and QR data — they do NOT create a
    real blockchain address per request (that requires a custody solution).

Security requirements enforced here:
  - Every send operation requires explicit user confirmation flag before execution.
  - Recipient address is validated (basic format check).
  - Amount limits from config are enforced.
  - Withdrawal API credentials are SEPARATE from trading credentials — not stored here.
  - No private keys are ever stored, logged or returned to the frontend.
"""
from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.database.models import (
    Notification,
    PaymentRequest,
    PaymentTransaction,
    PaymentWallet,
)

log = get_logger("payments")

SUPPORTED_NETWORKS = ["TRC-20", "ERC-20", "BEP-20"]


# ── Address validation ────────────────────────────────────────

def validate_crypto_address(address: str, network: str) -> tuple[bool, str]:
    """
    Basic format validation for USDT addresses.
    Returns (is_valid, error_message).
    This is a sanity check — it does NOT verify on-chain existence.
    Validation order: network support first, then length, then format rules —
    so users always get the most specific, actionable error message.
    """
    # Network support check comes first so unknown networks are reported clearly
    if network not in SUPPORTED_NETWORKS:
        return False, f"Unsupported network '{network}'. Supported: {SUPPORTED_NETWORKS}"

    if not address:
        return False, "Address is empty."

    if network == "TRC-20":
        # TRON addresses start with 'T' and are 34 chars
        if not address.startswith("T") or len(address) != 34:
            return False, "TRC-20 addresses must start with 'T' and be 34 characters."
    elif network == "ERC-20":
        # Ethereum addresses: 0x + 40 hex chars = 42 total
        if not address.startswith("0x") or len(address) != 42:
            return False, "ERC-20 addresses must start with '0x' and be 42 characters."
    elif network == "BEP-20":
        if not address.startswith("0x") or len(address) != 42:
            return False, "BEP-20 addresses must start with '0x' and be 42 characters."

    return True, ""


# ── Wallet management ─────────────────────────────────────────

async def get_or_create_wallet(
    db: AsyncSession,
    user_id: UUID,
    network: str = "TRC-20",
) -> PaymentWallet:
    """
    Return the user's default payment wallet for the given network.
    If none exists, creates a placeholder (user must configure their real address).
    """
    result = await db.execute(
        select(PaymentWallet).where(
            PaymentWallet.user_id == user_id,
            PaymentWallet.network == network,
            PaymentWallet.is_active == True,
        )
    )
    wallet = result.scalar_one_or_none()
    if not wallet:
        wallet = PaymentWallet(
            user_id=user_id,
            wallet_type=f"usdt_{network.lower().replace('-', '')}",
            address=None,  # User must configure
            network=network,
            label=f"USDT ({network})",
            is_default=True,
        )
        db.add(wallet)
        await db.commit()
        await db.refresh(wallet)
    return wallet


async def set_wallet_address(
    db: AsyncSession,
    user_id: UUID,
    address: str,
    network: str,
    label: Optional[str] = None,
) -> dict:
    """
    Configure or update the user's USDT receiving address.
    The address is validated before saving.
    """
    is_valid, error = validate_crypto_address(address, network)
    if not is_valid:
        return {"success": False, "error": error}

    wallet = await get_or_create_wallet(db, user_id, network)
    wallet.address = address
    if label:
        wallet.label = label
    await db.commit()

    log.info("wallet_address_set", user_id=str(user_id), network=network)
    return {
        "success": True,
        "address": address,
        "network": network,
        "message": "Receiving address saved.",
    }


async def get_receive_info(
    db: AsyncSession,
    user_id: UUID,
    network: str = "TRC-20",
) -> dict:
    """
    Return the user's receiving address and QR data for the given network.
    If no address is configured, returns instructions.
    """
    wallet = await get_or_create_wallet(db, user_id, network)

    if not wallet.address:
        return {
            "address": None,
            "network": network,
            "qr_data": None,
            "note": (
                "No receiving address configured. "
                "Connect your Bybit account or set a custom USDT address in Settings."
            ),
        }

    # QR data is just the address (plain text — wallet apps parse this)
    qr_data = f"usdt:{wallet.address}?network={network}"

    return {
        "address": wallet.address,
        "network": network,
        "qr_data": qr_data,
        "label": wallet.label,
        "note": (
            "Only send USDT on this network to this address. "
            "Sending other assets or using a different network will result in permanent loss."
        ),
    }


# ── Payment requests ──────────────────────────────────────────

async def create_payment_request(
    db: AsyncSession,
    user_id: UUID,
    amount: float,
    description: str,
    currency: str = "USDT",
    expires_hours: int = 24,
) -> PaymentRequest:
    """
    Create a shareable payment request with a unique reference code.
    """
    if amount <= 0:
        raise ValueError("Payment request amount must be greater than zero.")

    reference_code = f"EB-{secrets.token_hex(5).upper()}"
    expires_at = datetime.now(tz=timezone.utc) + timedelta(hours=expires_hours)

    req = PaymentRequest(
        user_id=user_id,
        amount=amount,
        currency=currency,
        description=description,
        reference_code=reference_code,
        expires_at=expires_at,
    )
    db.add(req)
    await db.commit()
    await db.refresh(req)

    log.info(
        "payment_request_created",
        user_id=str(user_id),
        ref=reference_code,
        amount=amount,
    )
    return req


async def get_payment_requests(
    db: AsyncSession,
    user_id: UUID,
    limit: int = 20,
) -> list[dict]:
    result = await db.execute(
        select(PaymentRequest)
        .where(PaymentRequest.user_id == user_id)
        .order_by(PaymentRequest.created_at.desc())
        .limit(limit)
    )
    return [_req_to_dict(r) for r in result.scalars().all()]


# ── Send USDT ─────────────────────────────────────────────────

async def initiate_send(
    db: AsyncSession,
    user_id: UUID,
    to_address: str,
    amount: float,
    network: str,
    description: str,
    user_confirmed: bool = False,
) -> dict:
    """
    Record a send intent. Actual on-chain transfer must be completed via Bybit
    withdrawal API (which requires a separate withdrawal-enabled key) or manual
    action by the user.

    user_confirmed must be True — the UI must require explicit confirmation
    before calling this function.

    Returns a transaction record and instructions for completing the transfer.
    """
    # Confirmation gate
    if not user_confirmed:
        return {
            "success": False,
            "requires_confirmation": True,
            "message": "Explicit user confirmation is required before sending funds.",
            "summary": {
                "to_address": to_address,
                "amount": amount,
                "network": network,
                "description": description,
            },
        }

    # Amount limits
    if amount < settings.PAYMENT_MIN_SEND_USDT:
        return {
            "success": False,
            "error": f"Minimum send amount is {settings.PAYMENT_MIN_SEND_USDT} USDT.",
        }
    if amount > settings.PAYMENT_MAX_SEND_USDT:
        return {
            "success": False,
            "error": f"Maximum single send is {settings.PAYMENT_MAX_SEND_USDT} USDT.",
        }

    # Address validation
    is_valid, addr_error = validate_crypto_address(to_address, network)
    if not is_valid:
        return {"success": False, "error": addr_error}

    # Network compatibility check
    if network not in SUPPORTED_NETWORKS:
        return {
            "success": False,
            "error": f"Unsupported network. Supported: {SUPPORTED_NETWORKS}",
        }

    tx = PaymentTransaction(
        user_id=user_id,
        tx_type="send",
        tx_reference=f"EB-SEND-{uuid.uuid4().hex[:12].upper()}",
        to_address=to_address,
        amount=amount,
        currency="USDT",
        network=network,
        description=description,
        status="pending",
        requires_confirmation=True,
        confirmed_by_user=True,
    )
    db.add(tx)

    notif = Notification(
        user_id=user_id,
        ntype="payment_sent",
        title="Payment Initiated",
        message=(
            f"Send of {amount} USDT to {to_address[:8]}...{to_address[-4:]} "
            f"on {network} has been recorded. "
            "Complete the transfer via your Bybit account or connected wallet."
        ),
        meta={"tx_id": str(tx.id), "amount": amount, "network": network},
    )
    db.add(notif)
    await db.commit()
    await db.refresh(tx)

    log.info(
        "payment_send_initiated",
        user_id=str(user_id),
        to=to_address[:8] + "..." + to_address[-4:],
        amount=amount,
        network=network,
    )
    return {
        "success": True,
        "tx_id": str(tx.id),
        "tx_reference": tx.tx_reference,
        "status": "pending",
        "amount": amount,
        "currency": "USDT",
        "network": network,
        "to_address": to_address,
        "note": (
            "This transaction has been recorded. To complete the actual on-chain transfer, "
            "log in to your Bybit account and withdraw to this address. "
            "EISHERT BOT does not custody funds or initiate withdrawals automatically — "
            "this requires a withdrawal-enabled API key configured separately in Bybit."
        ),
    }


async def record_incoming_payment(
    db: AsyncSession,
    user_id: UUID,
    tx_reference: str,
    from_address: str,
    amount: float,
    network: str,
    description: str = "",
    confirmations: int = 0,
) -> PaymentTransaction:
    """Record a received USDT payment (triggered by webhook or manual entry)."""
    tx = PaymentTransaction(
        user_id=user_id,
        tx_type="receive",
        tx_reference=tx_reference,
        from_address=from_address,
        amount=amount,
        currency="USDT",
        network=network,
        description=description,
        status="confirmed" if confirmations >= 1 else "pending",
        confirmations=confirmations,
        confirmed_at=datetime.now(tz=timezone.utc) if confirmations >= 1 else None,
        requires_confirmation=False,
        confirmed_by_user=True,
    )
    db.add(tx)

    notif = Notification(
        user_id=user_id,
        ntype="payment_received",
        title=f"Payment Received — {amount} USDT",
        message=(
            f"Received {amount} USDT from {from_address[:8]}...{from_address[-4:]} "
            f"on {network}. Reference: {tx_reference}."
        ),
        meta={"tx_id": str(tx.id), "amount": amount},
    )
    db.add(notif)
    await db.commit()
    await db.refresh(tx)
    return tx


# ── Transaction history ───────────────────────────────────────

async def get_transaction_history(
    db: AsyncSession,
    user_id: UUID,
    limit: int = 50,
    tx_type: Optional[str] = None,
) -> list[dict]:
    q = (
        select(PaymentTransaction)
        .where(PaymentTransaction.user_id == user_id)
        .order_by(PaymentTransaction.created_at.desc())
        .limit(limit)
    )
    if tx_type:
        q = q.where(PaymentTransaction.tx_type == tx_type)

    result = await db.execute(q)
    return [_tx_to_dict(t) for t in result.scalars().all()]


async def get_transaction_detail(
    db: AsyncSession,
    user_id: UUID,
    tx_id: UUID,
) -> Optional[dict]:
    result = await db.execute(
        select(PaymentTransaction).where(
            PaymentTransaction.id == tx_id,
            PaymentTransaction.user_id == user_id,
        )
    )
    tx = result.scalar_one_or_none()
    return _tx_to_dict(tx) if tx else None


# ── Serialisers ───────────────────────────────────────────────

def _tx_to_dict(tx: PaymentTransaction) -> dict:
    return {
        "id": str(tx.id),
        "tx_type": tx.tx_type,
        "tx_reference": tx.tx_reference,
        "from_address": tx.from_address,
        "to_address": tx.to_address,
        "amount": float(tx.amount),
        "currency": tx.currency,
        "network": tx.network,
        "network_fee": float(tx.network_fee) if tx.network_fee else 0.0,
        "description": tx.description,
        "status": tx.status,
        "confirmations": tx.confirmations,
        "confirmed_at": tx.confirmed_at.isoformat() if tx.confirmed_at else None,
        "created_at": tx.created_at.isoformat() if tx.created_at else None,
    }


def _req_to_dict(req: PaymentRequest) -> dict:
    return {
        "id": str(req.id),
        "amount": float(req.amount),
        "currency": req.currency,
        "description": req.description,
        "reference_code": req.reference_code,
        "is_paid": req.is_paid,
        "paid_at": req.paid_at.isoformat() if req.paid_at else None,
        "expires_at": req.expires_at.isoformat() if req.expires_at else None,
        "created_at": req.created_at.isoformat() if req.created_at else None,
    }
