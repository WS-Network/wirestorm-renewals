from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Customer, Invoice, Payment, PaymentApplication, Subscription
from sqlalchemy import select, func

router = APIRouter(prefix="/customers", tags=["customers"])

@router.get("")
def list_customers(q: str = "", expiry: str | None = None, db: Session = Depends(get_db)):
  upcoming = select(
    Subscription.username,
    func.min(Subscription.expiry_date).label("next_expiry")
  ).where(Subscription.status == "active").group_by(Subscription.username).subquery()

  stmt = select(Customer, upcoming.c.next_expiry).outerjoin(
    upcoming, upcoming.c.username == Customer.username
  )

  if q:
    stmt = stmt.where((Customer.username.ilike(f"%{q}%")) | (Customer.fullname.ilike(f"%{q}%")))

  if expiry:
    today = date.today()
    tomorrow = today + timedelta(days=1)
    in_three = today + timedelta(days=3)
    stmt = stmt.where(upcoming.c.next_expiry.is_not(None))
    if expiry == "today":
      stmt = stmt.where(upcoming.c.next_expiry == today)
    elif expiry == "next_day":
      stmt = stmt.where(upcoming.c.next_expiry == tomorrow)
    elif expiry == "next_3_days":
      stmt = stmt.where(upcoming.c.next_expiry > today, upcoming.c.next_expiry <= in_three)

  stmt = stmt.order_by(Customer.username)
  rows = db.execute(stmt).all()

  result = []
  for customer, next_expiry in rows:
    result.append({
      "username": customer.username,
      "fullname": customer.fullname,
      "phone_e164": customer.phone_e164,
      "planname": customer.planname,
      "plan_price_cents": customer.plan_price_cents,
      "next_expiry": next_expiry.isoformat() if next_expiry else None,
      # All additional columns from old script
      "available": customer.available,
      "uptime": customer.uptime,
      "building": customer.building,
      "pcaddress": customer.pcaddress,
      "quotadaily": customer.quotadaily,
      "quotamonthly": customer.quotamonthly,
      "expirydate": customer.expirydate,
      "infup": customer.infup,
      "autorefill": customer.autorefill,
      "speed": customer.speed,
      "phonenumber": customer.phonenumber,
      "mobilenumber": customer.mobilenumber,
      "freequotaenabled": customer.freequotaenabled,
      "notes": customer.notes,
      "address": customer.address,
      "sector": customer.sector,
      "station": customer.station,
      "cpe_ip": customer.cpe_ip,
      "radioname": customer.radioname,
      "rxccq": customer.rxccq,
      "signaltonoise": customer.signaltonoise,
      "signalstrength": customer.signalstrength,
      "routerosversion": customer.routerosversion,
      "dateentered": customer.dateentered,
      "lastactivity": customer.lastactivity,
      "sellingprice": customer.sellingprice,
    })

  return result

@router.get("/{username}/ledger")
def ledger(username: str, db: Session = Depends(get_db)):
    c = db.get(Customer, username)
    if not c: raise HTTPException(404, "customer not found")
    inv = db.execute(select(Invoice).where(Invoice.username==username).order_by(Invoice.period_start)).scalars().all()
    pays = db.execute(select(Payment).where(Payment.username==username).order_by(Payment.received_at)).scalars().all()
    applied = db.execute(select(func.coalesce(func.sum(PaymentApplication.applied_cents),0))
                         .join(Invoice, PaymentApplication.invoice_id==Invoice.id)
                         .where(Invoice.username==username)).scalar() or 0
    inv_total = sum(i.amount_cents for i in inv if i.status in ("open","partially_paid"))
    outstanding = max(0, inv_total - applied)
    return {
      "customer": {"username": c.username, "fullname": c.fullname, "plan_price_cents": c.plan_price_cents},
      "invoices": [{"id": i.id, "period_start": i.period_start, "amount_cents": i.amount_cents, "status": i.status} for i in inv],
      "payments": [{"id": p.id, "amount_cents": p.amount_cents, "source": p.source, "reference": p.reference, "received_at": p.received_at} for p in pays],
      "outstanding_cents": outstanding
    }