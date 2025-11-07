from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, text
from datetime import datetime
from urllib.parse import urlparse
import re
import requests
import logging
from bs4 import BeautifulSoup

from app.db import get_db
from app.models import PortalConfig, Customer, Subscription, Invoice
from app.utils import e164, parse_date, plan_price_cents
from app.isp.client import (
    session_login_with,
    build_datatable_payload,
    build_datatable_headers,
)

router = APIRouter(prefix="/config", tags=["config"])
logger = logging.getLogger(__name__)


class EmptyPortalResponse(RuntimeError):
    """Raised when the portal returns HTTP 200 with no body."""


def _get_config(db: Session) -> PortalConfig | None:
    return db.scalars(select(PortalConfig).where(PortalConfig.active==True)).first()


@router.get("")
def get_config(db: Session = Depends(get_db)):
    c = _get_config(db)
    if not c:
        return {"base_url":"", "username":"", "has_password": False}
    return {"base_url": c.base_url, "username": c.username, "has_password": True}


def _normalize_portal_base(raw: str) -> str:
    raw = (raw or "").strip()
    if not raw:
        return ""

    if not raw.lower().startswith(("http://", "https://")):
        raw = f"https://{raw}"

    parsed = urlparse(raw)

    scheme = parsed.scheme or "https"
    netloc = parsed.netloc or ""
    path = parsed.path or ""

    # handle inputs like "185.100.219.67" where urlparse puts value in path
    if not netloc and path:
        netloc = path
        path = ""
    if not netloc:
        return ""

    base = f"{scheme}://{netloc}"

    # Preserve any parent folders preceding the radius portal directory
    segments = [seg for seg in path.split('/') if seg]
    if "radiusnew" in segments:
        idx = segments.index("radiusnew")
        prefix = segments[:idx]
        if prefix:
            base = base.rstrip('/') + '/' + '/'.join(prefix)
    elif segments:
        base = base.rstrip('/') + '/' + '/'.join(segments)

    return base.rstrip('/')


@router.post("/save")
def save_and_sync(payload: dict, db: Session = Depends(get_db)):
    raw_base = payload.get("base_url", "")
    base = _normalize_portal_base(raw_base)
    user = payload.get("username")
    pwd  = payload.get("password")
    if not (base and user and pwd):
        raise HTTPException(400, "Provide portal host/IP, username, and password (e.g. 185.100.219.67)")

    # upsert config (single active row)
    existing = _get_config(db)
    if existing:
        existing.base_url = base
        existing.username = user
        existing.password = pwd
        db.add(existing)
    else:
        db.add(PortalConfig(base_url=base, username=user, password=pwd, active=True))
    db.commit()

    # test login + immediate active-users fetch
    try:
        sess = session_login_with(base, user, pwd)
    except Exception as e:
        raise HTTPException(401, f"Portal login failed: {e}")

    try:
        count = _fetch_active_users(sess, base, db)
    except EmptyPortalResponse as e:
        raise HTTPException(502, {
            "message": "Portal returned an empty response.",
            "hint": "Log into the ISP portal in a browser and ensure admingetresellerusers.php returns JSON (no captcha or extra login redirect).",
            "details": str(e),
        })
    except Exception as e:
        raise HTTPException(502, f"Fetching active users failed: {e}")

    return {"status":"ok","active_users_synced":count}


def _strip_html(x: str) -> str:
    """Strip HTML tags using BeautifulSoup for accurate parsing"""
    if not x:
        return ""
    try:
        soup = BeautifulSoup(str(x), 'html.parser')
        return soup.get_text().strip()
    except:
        # Fallback to regex if BeautifulSoup fails
        return re.sub(r"<[^>]*>","", str(x)).strip()


def _fetch_active_users(sess: requests.Session, base: str, db: Session) -> int:
    """
    Fetch active users from ISP portal and store in database.
    
    CRITICAL FIX: The portal returns status as "Online" and "Offline", NOT "Active".
    The server-side filter "Active" is interpreted by the portal to return online users.
    We filter for "Online" status in our code to ensure we only store currently active users.
    """
    total = 0
    start = 0
    page_size = 10000
    now = datetime.utcnow()

    # normalize base to portal root (avoid duplicate /radiusnew)
    b = (base or "").rstrip('/')
    while '/radiusnew/radiusnew' in b:
        b = b.replace('/radiusnew/radiusnew', '/radiusnew')
    if b.endswith('/radiusnew'):
        portal_root = b
    else:
        portal_root = b + '/radiusnew'

    # Visit resellerUsers.php once to replicate browser flow
    try:
        sess.get(f"{portal_root}/resellerUsers.php", timeout=30)
    except Exception as e:
        logger.warning(f"Failed to pre-visit resellerUsers.php: {e}")

    headers = build_datatable_headers(portal_root)

    while True:
        # Request with "Active" filter - portal interprets this as "Online" users
        payload = build_datatable_payload(
            draw=(start // page_size) + 1,
            start=start,
            length=page_size,
            status_filter="",  # Server-side filter
        )
        url = f"{portal_root}/admingetresellerusers.php"
        
        try:
            r = sess.post(url, headers=headers, data=payload, timeout=60)
            r.raise_for_status()
        except Exception as e:
            raise RuntimeError(f"Active-users fetch failed: {e}; url={url}; status={getattr(r,'status_code',None)}; body={r.text[:400]}")
        
        if not r.text.strip():
            hdrs = dict(r.headers or {})
            raise EmptyPortalResponse(
                f"Empty body from portal: url={url}; status={r.status_code}; headers={{{', '.join(h+':'+str(hdrs[h]) for h in list(hdrs)[:6])}}}"
            )
        
        try:
            js = r.json()
        except Exception as e:
            hdrs = dict(r.headers or {})
            raise RuntimeError(
                f"Active-users response not JSON: url={url}; status={r.status_code}; body={r.text[:400]}; headers={{{', '.join(h+':'+str(hdrs[h]) for h in list(hdrs)[:6])}}}"
            )

        rows = js.get("data", [])
        if not rows:
            logger.info(f"No more data rows at start={start}")
            break

        logger.info(f"Processing {len(rows)} rows starting at {start}")

        for row in rows:
            # Parse HTML in row values first
            parsed_row = {}
            for key, value in row.items():
                if isinstance(value, str) and '<' in value:
                    parsed_row[key] = _strip_html(value)
                else:
                    parsed_row[key] = value

            # Extract fields with multiple possible key names
            username = _strip_html(str(parsed_row.get("username", "")))
            
            # CRITICAL: Portal returns "Online" or "Offline", not "Active"
            status = _strip_html(str(
                parsed_row.get("available") or 
                parsed_row.get("Status") or 
                parsed_row.get("status") or 
                ""
            ))
            
            # Plan name field
            service = _strip_html(str(
                parsed_row.get("pmname") or 
                parsed_row.get("planname") or 
                parsed_row.get("Service") or 
                parsed_row.get("account_type") or 
                ""
            ))
            
            # Expiry date
            expiry_raw = _strip_html(str(
                parsed_row.get("expirydate") or 
                parsed_row.get("Expiry Date") or 
                ""
            ))
            expiry = parse_date(expiry_raw) if expiry_raw else None
            
            # User details
            fullname = _strip_html(str(
                parsed_row.get("userfname") or 
                parsed_row.get("fullname") or 
                parsed_row.get("Name") or 
                ""
            ))
            
            phone_raw = _strip_html(str(
                parsed_row.get("phonenumber") or 
                parsed_row.get("Phone Number") or 
                parsed_row.get("mobilenumber") or
                parsed_row.get("Mobile Number") or 
                ""
            ))
            phone = e164(phone_raw) if phone_raw else None
            
            user_id = parsed_row.get("userId")
            price_cents = plan_price_cents(service)

            # Extract all additional columns
            uptime = _strip_html(str(parsed_row.get("uptime") or ""))
            building = _strip_html(str(parsed_row.get("building") or ""))
            pcaddress = _strip_html(str(parsed_row.get("pcaddress") or ""))
            quotadaily = _strip_html(str(parsed_row.get("quotadaily") or ""))
            quotamonthly = _strip_html(str(parsed_row.get("quotamonthly") or ""))
            infup = _strip_html(str(parsed_row.get("infup") or ""))
            autorefill = _strip_html(str(parsed_row.get("autorefill") or ""))
            speed = _strip_html(str(parsed_row.get("speed") or ""))
            phonenumber = _strip_html(str(parsed_row.get("phonenumber") or ""))
            mobilenumber = _strip_html(str(parsed_row.get("mobilenumber") or ""))
            freequotaenabled = _strip_html(str(parsed_row.get("freequotaenabled") or ""))
            notes = _strip_html(str(parsed_row.get("notes") or ""))
            address_raw = _strip_html(str(parsed_row.get("address") or ""))
            sector = _strip_html(str(parsed_row.get("sector") or ""))
            station = _strip_html(str(parsed_row.get("station") or ""))
            cpe_ip = _strip_html(str(parsed_row.get("cpe_ip") or ""))
            radioname = _strip_html(str(parsed_row.get("radioname") or ""))
            rxccq = _strip_html(str(parsed_row.get("rxccq") or ""))
            signaltonoise = _strip_html(str(parsed_row.get("signaltonoise") or ""))
            signalstrength = _strip_html(str(parsed_row.get("signalstrength") or ""))
            routerosversion = _strip_html(str(parsed_row.get("routerosversion") or ""))
            dateentered = _strip_html(str(parsed_row.get("dateentered") or ""))
            lastactivity = _strip_html(str(parsed_row.get("lastactivity") or ""))
            sellingprice = _strip_html(str(parsed_row.get("sellingprice") or ""))

            # Debug logging for first few users
            if total < 3:
                logger.info(f"User {username}: status='{status}', plan='{service}', price={price_cents}")

            # CRITICAL FIX: Check for "Online" status, not "Active"
            # Portal returns: "Online", "Offline" (not "Active")
            if username and status.lower() == "online":
                try:
                    # upsert customer with all columns
                    db.execute(text("""
                      INSERT INTO customers(
                        username, fullname, phone_e164, planname, plan_price_cents, address, last_seen_at, account_type, user_id_numeric,
                        available, uptime, building, pcaddress, quotadaily, quotamonthly, expirydate, infup, autorefill, speed,
                        phonenumber, mobilenumber, freequotaenabled, notes, sector, station, cpe_ip, radioname,
                        rxccq, signaltonoise, signalstrength, routerosversion, dateentered, lastactivity, sellingprice
                      )
                      VALUES (
                        :u, :fn, :ph, :pl, COALESCE(:price, (SELECT plan_price_cents FROM customers WHERE username=:u), 2000), :addr, :ls, :acct, :uid,
                        :avail, :uptime, :building, :pcaddr, :qdaily, :qmonthly, :expdate, :infup, :autorefill, :speed,
                        :phonenumber, :mobilenumber, :freequota, :notes, :sector, :station, :cpe_ip, :radioname,
                        :rxccq, :signaltonoise, :signalstrength, :routeros, :dateentered, :lastactivity, :sellingprice
                      )
                      ON CONFLICT(username) DO UPDATE SET
                        fullname=excluded.fullname,
                        phone_e164=excluded.phone_e164,
                        planname=excluded.planname,
                        plan_price_cents=excluded.plan_price_cents,
                        address=excluded.address,
                        last_seen_at=excluded.last_seen_at,
                        account_type=excluded.account_type,
                        user_id_numeric=excluded.user_id_numeric,
                        available=excluded.available,
                        uptime=excluded.uptime,
                        building=excluded.building,
                        pcaddress=excluded.pcaddress,
                        quotadaily=excluded.quotadaily,
                        quotamonthly=excluded.quotamonthly,
                        expirydate=excluded.expirydate,
                        infup=excluded.infup,
                        autorefill=excluded.autorefill,
                        speed=excluded.speed,
                        phonenumber=excluded.phonenumber,
                        mobilenumber=excluded.mobilenumber,
                        freequotaenabled=excluded.freequotaenabled,
                        notes=excluded.notes,
                        sector=excluded.sector,
                        station=excluded.station,
                        cpe_ip=excluded.cpe_ip,
                        radioname=excluded.radioname,
                        rxccq=excluded.rxccq,
                        signaltonoise=excluded.signaltonoise,
                        signalstrength=excluded.signalstrength,
                        routerosversion=excluded.routerosversion,
                        dateentered=excluded.dateentered,
                        lastactivity=excluded.lastactivity,
                        sellingprice=excluded.sellingprice
                    """), {
                        "u": username, "fn": fullname, "ph": phone, "pl": service, "price": price_cents,
                        "addr": address_raw, "ls": now, "acct": service, "uid": user_id,
                        "avail": status, "uptime": uptime, "building": building, "pcaddr": pcaddress,
                        "qdaily": quotadaily, "qmonthly": quotamonthly, "expdate": expiry_raw,
                        "infup": infup, "autorefill": autorefill, "speed": speed,
                        "phonenumber": phonenumber, "mobilenumber": mobilenumber, "freequota": freequotaenabled,
                        "notes": notes, "sector": sector, "station": station, "cpe_ip": cpe_ip, "radioname": radioname,
                        "rxccq": rxccq, "signaltonoise": signaltonoise, "signalstrength": signalstrength,
                        "routeros": routerosversion, "dateentered": dateentered, "lastactivity": lastactivity,
                        "sellingprice": sellingprice
                    })

                    if expiry:
                        # upsert subscription + invoice (open)
                        db.execute(text("""
                          INSERT INTO subscriptions(username, expiry_date, status)
                          VALUES (:u, :e, 'active')
                          ON CONFLICT(username, expiry_date) DO NOTHING
                        """), {"u": username, "e": expiry})
                        
                        db.execute(text("""
                          INSERT INTO invoices(username, period_start, amount_cents, currency, status, created_at)
                          SELECT :u, :e, COALESCE(:price, (SELECT plan_price_cents FROM customers WHERE username=:u), 2000), 'USD', 'open', :now
                          WHERE NOT EXISTS (SELECT 1 FROM invoices WHERE username=:u AND period_start=:e)
                        """), {"u": username, "e": expiry, "price": price_cents, "now": now})
                    
                    total += 1
                    
                except Exception as e:
                    logger.error(f"Failed to upsert user {username}: {e}")
                    # Continue processing other users
                    continue

        db.commit()
        logger.info(f"Committed batch, total users processed: {total}")
        
        start += page_size
        if len(rows) < page_size:
            logger.info(f"Reached end of data, final count: {total}")
            break
    
    return total
