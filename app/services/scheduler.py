from sqlalchemy.orm import Session
from datetime import date, timedelta, datetime
from app.db import SessionLocal
from app.models import Message, Subscription
from app.config import settings
from sqlalchemy import text

def schedule_messages():
    with SessionLocal() as db:
        subs = db.execute(text("SELECT username, expiry_date FROM subscriptions")).all()
        for username, exp in subs:
            # Convert string to date if needed
            if isinstance(exp, str):
                exp = datetime.strptime(exp, "%Y-%m-%d").date()
            
            plan = [
                (settings.TPL_DUE_SOON, exp - timedelta(days=3)),
                (settings.TPL_DUE,      exp),
                (settings.TPL_OVERDUE,  exp + timedelta(days=1)),
            ]
            for tpl, day in plan:
                db.execute(text("""
                  INSERT INTO messages(username, template, scheduled_for, status)
                  VALUES (:u, :t, :d, 'scheduled')
                  ON CONFLICT (username, template, scheduled_for) DO NOTHING
                """), {"u": username, "t": tpl, "d": day})
        db.commit()