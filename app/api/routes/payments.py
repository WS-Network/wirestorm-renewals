from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.payments.service import apply_payment

router = APIRouter(prefix="/payments", tags=["payments"])

@router.post("/mark")
def mark_paid(payload: dict, db: Session = Depends(get_db)):
    username = payload.get("username")
    amount_cents = int(payload.get("amount_cents", 0))
    reference = payload.get("reference")
    if not username or amount_cents <= 0: raise HTTPException(400, "username & amount_cents required")
    pid = apply_payment(db, username, amount_cents, source="manual", reference=reference)
    return {"payment_id": pid, "status": "ok"}