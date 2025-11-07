from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import date
from app.db import SessionLocal
from app.models import Message, Customer, Subscription
from app.config import settings
from app.payments.service import outstanding_cents
from app.wa.client import send_template
from sqlalchemy import text

def send_today():
    today = date.today()
    with SessionLocal() as db:
        rows = db.execute(text("""
          SELECT m.id, m.username, m.template, c.fullname, c.phone_e164, c.plan_price_cents, s.expiry_date
          FROM messages m
          JOIN customers c ON c.username=m.username
          JOIN subscriptions s ON s.username=m.username
          WHERE m.scheduled_for=:d AND m.sent_at IS NULL
        """), {"d": today}).all()
        for mid, username, tpl, fullname, phone, price_cents, expiry in rows:
            if not phone:
                db.execute(text("UPDATE messages SET status='no_phone' WHERE id=:id"), {"id": mid}); continue

            # amount logic: if due soon and nothing outstanding -> ask for 1 month; else total outstanding (or 1 month min)
            out_cents = outstanding_cents(db, username)
            ask_cents = price_cents if (tpl == settings.TPL_DUE_SOON and out_cents == 0) else (out_cents or price_cents)
            params = [fullname or username, f"${ask_cents/100:.2f}"]

            res = send_template(phone, tpl, params)
            wa_id = (res.get("messages",[{}])[0].get("id") if isinstance(res,dict) else None)
            status = "sent" if wa_id else f"error:{res}"
            db.execute(text("UPDATE messages SET sent_at=CURRENT_TIMESTAMP, wa_message_id=:m, status=:s WHERE id=:id"),
                       {"m": wa_id, "s": status, "id": mid})
        db.commit()