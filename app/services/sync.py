from sqlalchemy.orm import Session
from datetime import datetime
import requests
from app.config import settings
from app.db import SessionLocal
from app.models import Customer, Subscription, Invoice, PortalConfig
from app.utils import e164, parse_date
from sqlalchemy import text, select
from app.isp.client import session_login, session_login_with

def portal_session():
    return session_login()

def fetch_near_expiry(sess: requests.Session, base: str):
    r = sess.post(f"{base.rstrip('/')}/radiusnew/get_expiring_users.php", timeout=60)
    r.raise_for_status()
    return r.json().get("data", [])

def run_sync():
    base = settings.PORTAL_BASE or ""
    username = settings.PORTAL_USER or ""
    password = settings.PORTAL_PASS or ""

    with SessionLocal() as db:
        conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()

    if conf:
        base = conf.base_url or base
        username = conf.username or username
        password = conf.password or password
    if not base:
        raise RuntimeError("Portal base URL not configured; set PORTAL_BASE or save credentials in the UI.")

    if conf:
        sess = session_login_with(base, username, password)
    else:
        sess = portal_session()

    data = fetch_near_expiry(sess, base)

    with SessionLocal() as db:
        now = datetime.utcnow()
        for row in data:
            username = row.get("username")
            if not username: continue
            phone = e164(row.get("phonenumber"), settings.DEFAULT_CC)
            planname = row.get("planname") or ""
            # TODO: set price mapping by planname; for now default 2000 cents ($20)
            plan_price_cents = 2000
            c = db.get(Customer, username) or Customer(username=username)
            c.fullname = row.get("fullname") or ""
            c.phone_e164 = phone
            c.planname = planname
            c.plan_price_cents = c.plan_price_cents or plan_price_cents
            c.address = row.get("address") or ""
            c.last_seen_at = now
            db.add(c)
            exp = parse_date(row.get("expirydate"))
            if exp:
                s = db.get(Subscription, {"username": username, "expiry_date": exp})
                if not s:
                    db.add(Subscription(username=username, expiry_date=exp, status="active"))
                # create invoice if absent
                inv = db.execute(
                    text("SELECT 1 FROM invoices WHERE username=:u AND period_start=:d"),
                    {"u": username, "d": exp}
                ).first()
                if not inv:
                    db.add(Invoice(username=username, period_start=exp, amount_cents=c.plan_price_cents, status="open"))
        db.commit()