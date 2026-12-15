"""
EISHERT BOT — Eishert Payments Routes
Receive USDT, initiate sends, payment requests, transaction history.
P2P has been removed per Prompt 3 specification.
"""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.payments.wallet import (
    create_payment_request,
    get_payment_requests,
    get_receive_info,
    get_transaction_detail,
    get_transaction_history,
    initiate_send,
    set_wallet_address,
)
from app.security.auth import get_current_user_id

router = APIRouter(prefix="/payments", tags=["Eishert Payments"])


class SetAddressRequest(BaseModel):
    address: str
    network: str = "TRC-20"
    label: Optional[str] = None


class SendRequest(BaseModel):
    to_address: str
    amount: float
    network: str = "TRC-20"
    description: str = ""
    confirmed: bool = False   # Must be True to process


class PaymentRequestCreate(BaseModel):
    amount: float
    description: str
    currency: str = "USDT"
    expires_hours: int = 24


@router.get("/wallet")
async def wallet_info(
    network: str = "TRC-20",
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await get_receive_info(db, user_id, network=network)


@router.post("/wallet/address")
async def configure_address(
    body: SetAddressRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await set_wallet_address(db, user_id, body.address, body.network, body.label)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))
    return result


@router.post("/send")
async def send_usdt(
    body: SendRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    Initiate a USDT send. The user must set confirmed=true.
    Actual on-chain transfer requires Bybit withdrawal API (separate key)
    or manual action by the user. This records the intent and provides
    instructions.
    """
    result = await initiate_send(
        db=db,
        user_id=user_id,
        to_address=body.to_address,
        amount=body.amount,
        network=body.network,
        description=body.description,
        user_confirmed=body.confirmed,
    )
    if not result.get("success"):
        if result.get("requires_confirmation"):
            raise HTTPException(
                status_code=400,
                detail={
                    "requires_confirmation": True,
                    "message": result.get("message"),
                    "summary": result.get("summary"),
                },
            )
        raise HTTPException(status_code=400, detail=result.get("error"))
    return result


@router.get("/transactions")
async def transactions(
    limit: int = 50,
    tx_type: Optional[str] = None,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    history = await get_transaction_history(db, user_id, limit=limit, tx_type=tx_type)
    return {"transactions": history, "count": len(history)}


@router.get("/transactions/{tx_id}")
async def transaction_detail(
    tx_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    tx = await get_transaction_detail(db, user_id, tx_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    return tx


@router.post("/requests")
async def create_request(
    body: PaymentRequestCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    if body.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be greater than zero.")
    req = await create_payment_request(
        db, user_id, body.amount, body.description, body.currency, body.expires_hours
    )
    return {
        "id": str(req.id),
        "amount": float(req.amount),
        "currency": req.currency,
        "description": req.description,
        "reference_code": req.reference_code,
        "expires_at": req.expires_at.isoformat() if req.expires_at else None,
    }


@router.get("/requests")
async def list_requests(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    requests = await get_payment_requests(db, user_id)
    return {"requests": requests}
