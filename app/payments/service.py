from sqlalchemy import select, func, update
from sqlalchemy.orm import Session
from datetime import date
from app.models import Invoice, Payment, PaymentApplication

def outstanding_cents(db: Session, username: str) -> int:
    inv = db.scalar(select(func.coalesce(func.sum(Invoice.amount_cents),0))
                    .where(Invoice.username==username, Invoice.status.in_(("open","partially_paid"))))
    paid = db.scalar(select(func.coalesce(func.sum(PaymentApplication.applied_cents),0))
                     .join(Invoice, PaymentApplication.invoice_id==Invoice.id)
                     .where(Invoice.username==username))
    return max(0, (inv or 0) - (paid or 0))

def apply_payment(db: Session, username: str, amount_cents: int, source="manual", reference=None):
    pay = Payment(username=username, amount_cents=amount_cents, source=source, reference=reference)
    db.add(pay); db.flush()
    remaining = amount_cents
    # oldest open invoices first
    invoices = db.execute(select(Invoice).where(Invoice.username==username,
                      Invoice.status.in_(("open","partially_paid"))).order_by(Invoice.period_start.asc())).scalars().all()
    for inv in invoices:
        if remaining <= 0: break
        # what's left on this invoice?
        applied_so_far = db.scalar(select(func.coalesce(func.sum(PaymentApplication.applied_cents),0))
                                   .where(PaymentApplication.invoice_id==inv.id)) or 0
        left = inv.amount_cents - applied_so_far
        to_apply = min(left, remaining)
        if to_apply > 0:
            db.add(PaymentApplication(payment_id=pay.id, invoice_id=inv.id, applied_cents=to_apply))
            remaining -= to_apply
            new_left = left - to_apply
            new_status = "paid" if new_left == 0 else "partially_paid"
            db.execute(update(Invoice).where(Invoice.id==inv.id).values(status=new_status))
    db.commit()
    return pay.id