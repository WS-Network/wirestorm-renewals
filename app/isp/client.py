import re
from typing import Any, Optional
from urllib.parse import urljoin

import requests

from app.config import settings
from app.utils import e164

BASE = settings.PORTAL_BASE or ""
BASE_USER = settings.PORTAL_USER or ""
BASE_PASS = settings.PORTAL_PASS or ""

_DATATABLE_COLUMNS: list[tuple[str, bool]] = [
    ("Action", False),
    ("checkbox", True),
    ("userfname", True),
    ("username", True),
    ("available", True),
    ("uptime", True),
    ("building", True),
    ("pcaddress", True),
    ("quotadaily", True),
    ("quotamonthly", True),
    ("pmname", True),
    ("expirydate", True),
    ("infup", True),
    ("autorefill", True),
    ("speed", True),
    ("phonenumber", True),
    ("mobilenumber", True),
    ("freequotaenabled", True),
    ("notes", True),
    ("address", True),
    ("sector", True),
    ("station", True),
    ("cpe_ip", True),
    ("radioname", True),
    ("rxccq", True),
    ("signaltonoise", True),
    ("signalstrength", True),
    ("routerosversion", True),
    ("dateentered", True),
    ("lastactivity", True),
    ("sellingprice", True),
]


def build_datatable_payload(
    *,
    draw: int = 1,
    start: int = 0,
    length: int = 500,
    search_value: str = "",
    status_filter: Optional[str] = "Active",
) -> dict[str, str]:
    payload: dict[str, str] = {
        "draw": str(draw),
        "start": str(start),
        "length": str(length),
        "search[value]": search_value,
        "search[regex]": "false",
        "order[0][column]": "4",
        "order[0][dir]": "asc",
    }

    for idx, (data_key, orderable) in enumerate(_DATATABLE_COLUMNS):
        payload[f"columns[{idx}][data]"] = data_key
        payload[f"columns[{idx}][name]"] = ""
        payload[f"columns[{idx}][searchable]"] = "true"
        payload[f"columns[{idx}][orderable]"] = "true" if orderable else "false"
        payload[f"columns[{idx}][search][value]"] = ""
        payload[f"columns[{idx}][search][regex]"] = "false"

    if status_filter is not None:
        payload["columns[4][search][value]"] = status_filter

    return payload


def build_datatable_headers(portal_root: str) -> dict[str, str]:
    return {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": f"{portal_root}/resellerUsers.php",
    }

def _portal_root(base: str) -> str:
    """Return the portal root ending in '/radiusnew' without duplicate segments."""
    b = (base or "").rstrip('/')
    if b.endswith('/radiusnew'):
        return b
    return b + '/radiusnew'


def _rows_from_datatable_response(resp: requests.Response, url: str) -> list[dict]:
    if not resp.text.strip():
        raise RuntimeError(
            f"Empty body from portal: url={url}; status={resp.status_code}; headers={dict(resp.headers)}"
        )
    try:
        parsed = resp.json()
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"Portal response not JSON: url={url}; status={resp.status_code}; body={resp.text[:400]}"
        ) from exc
    return parsed.get("data", [])


def _strip_html(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    if "<" not in text:
        return text.strip()
    return re.sub(r"<[^>]*>", "", text).strip()


def _parse_user_id(raw: Any) -> Optional[int]:
    if raw is None:
        return None
    if isinstance(raw, int):
        return raw
    if isinstance(raw, float):
        if not (raw != raw):  # NaN guard
            return int(raw)
        return None
    digits = re.sub(r"\D", "", str(raw))
    if not digits:
        return None
    try:
        return int(digits)
    except ValueError:
        return None


def _parse_price_cents(raw: Any) -> Optional[int]:
    if raw is None:
        return None
    s = str(raw).strip()
    if not s:
        return None
    match = re.search(r"(\d+[\.,]?\d*)", s.replace(",", ""))
    if not match:
        return None
    try:
        value = float(match.group(1))
    except ValueError:
        return None
    return int(round(value * 100))


def _normalize_portal_row(row: dict[str, Any]) -> dict[str, Any]:
    cleaned = {key: _strip_html(val) if key != "userId" else val for key, val in row.items()}

    username = cleaned.get("username") or cleaned.get("Username") or ""
    fullname = cleaned.get("userfname") or cleaned.get("fullname") or cleaned.get("Name") or ""
    status = cleaned.get("available") or cleaned.get("Status") or cleaned.get("status") or ""
    plan = (
        cleaned.get("planname")
        or cleaned.get("Service")
        or cleaned.get("account_type")
        or cleaned.get("pmname")
        or ""
    )
    expiry = cleaned.get("expirydate") or cleaned.get("Expiry Date") or ""
    phone_raw = (
        cleaned.get("phonenumber")
        or cleaned.get("Phone Number")
        or cleaned.get("mobilenumber")
        or cleaned.get("Mobile Number")
        or ""
    )
    selling_price = cleaned.get("sellingprice") or cleaned.get("Selling Price")

    return {
        "username": username.strip(),
        "fullname": fullname.strip(),
        "status": status.strip(),
        "planname": plan.strip(),
        "expirydate": expiry.strip(),
        "phone_e164": e164(phone_raw.strip()) if phone_raw else None,
        "user_id": _parse_user_id(row.get("userId") or row.get("userid")),
        "plan_price_cents": _parse_price_cents(selling_price),
        "raw": cleaned,
    }


def fetch_active_portal_rows(
    sess: requests.Session,
    base: str,
    *,
    page_size: int = 10000,
    status_filter: Optional[str] = "Active",
) -> list[dict[str, Any]]:
    portal_root = _portal_root(base)
    sess.get(f"{portal_root}/resellerUsers.php", timeout=30)
    headers = build_datatable_headers(portal_root)

    rows: list[dict[str, Any]] = []
    start = 0
    draw = 1

    while True:
        payload = build_datatable_payload(
            draw=draw,
            start=start,
            length=page_size,
            status_filter=status_filter,
        )
        url = f"{portal_root}/admingetresellerusers.php"
        resp = sess.post(url, headers=headers, data=payload, timeout=60)
        resp.raise_for_status()
        raw_rows = _rows_from_datatable_response(resp, url)
        if not raw_rows:
            break

        for raw in raw_rows:
            normalized = _normalize_portal_row(raw)
            # Server-side filter already applied via DataTable search on column[4]
            # Client-side, accept "Active", "Online", or "Offline" status
            # (all are valid active users if returned by the server)
            rows.append(normalized)

        if len(raw_rows) < page_size:
            break

        start += page_size
        draw += 1

    return rows


def _finalize_portal_session(sess: requests.Session, base: str, user: str, pwd: str) -> None:
    """Replicate the legacy login flow by posting to login.php and loading resellerUsers."""
    portal_root = _portal_root(base)
    login_url = f"{portal_root}/login.php"
    payload = {"login_username": user, "login_password": pwd, "captcha": ""}

    resp = sess.post(login_url, data=payload, timeout=25, allow_redirects=False)
    location = resp.headers.get("Location") or resp.headers.get("location")
    if location:
        target = location if location.startswith("http") else urljoin(portal_root + '/', location)
        sess.get(target, timeout=20)
    elif resp.status_code == 200 and "resellerUsers.php" not in resp.url:
        # Some portals respond with HTML but expect a follow-up GET.
        sess.get(f"{portal_root}/resellerUsers.php", timeout=20)
    else:
        # Ensure the resellerUsers page is visited to warm session-related cookies.
        sess.get(f"{portal_root}/resellerUsers.php", timeout=20)

def session_login() -> requests.Session:
    s = requests.Session()
    s.verify = False  # dev only; IP has TLS mismatch
    # present a browser-like user-agent to avoid simple bot blocks
    s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36"})
    login_url = f"{_portal_root(BASE)}/checklogin.php"
    r = s.post(
        login_url,
        data={"login_username": BASE_USER, "login_password": BASE_PASS, "captcha": ""},
        timeout=25,
    )
    if r.text.strip().lower() != "true":
        # include a small snippet of the response body to aid debugging (no full secrets)
        raise RuntimeError(f"ISP login failed (status {r.status_code}; body={r.text[:400]!r})")
    _finalize_portal_session(s, BASE, BASE_USER, BASE_PASS)
    return s

def search_user_get_id(sess: requests.Session, username_exact: str) -> Optional[int]:
    portal_root = _portal_root(BASE)
    payload = build_datatable_payload(search_value=username_exact, length=200, status_filter="")
    url = f"{portal_root}/admingetresellerusers.php"
    r = sess.post(url, headers=build_datatable_headers(portal_root), data=payload, timeout=30)
    r.raise_for_status()
    for row in _rows_from_datatable_response(r, url):
        uname = re.sub(r"<[^>]*>", "", str(row.get("username", "")))
        if uname != username_exact:
            continue
        raw_id = row.get("userId")
        try:
            return int(raw_id)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return None
    return None

def block(sess: requests.Session, user_id: int, username: str):
    url = f"{_portal_root(BASE)}/resellerUsers.php"
    return sess.get(url, params={"blockUser":"1","userId":str(user_id),"username":username}, timeout=20)

def unblock(sess: requests.Session, user_id: int, username: str):
    url = f"{_portal_root(BASE)}/resellerUsers.php"
    return sess.get(url, params={"unblockUser":"1","userId":str(user_id),"username":username}, timeout=20)

def expire(sess: requests.Session, user_id: int):
    url = f"{_portal_root(BASE)}/resellerUsers.php"
    return sess.get(url, params={"expireUserNow":"1","userId":str(user_id)}, timeout=20)

def session_login_with(base: str, user: str, pwd: str) -> requests.Session:
    s = requests.Session()
    s.verify = False  # dev only for IP cert mismatch
    s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36"})
    login_url = f"{_portal_root(base)}/checklogin.php"
    r = s.post(login_url, data={"login_username": user, "login_password": pwd, "captcha": ""}, timeout=25)
    if r.text.strip().lower() != "true":
        # include first part of response to help debug redirected HTML/pages
        raise RuntimeError(f"ISP login failed (status {r.status_code}; body={r.text[:400]!r})")
    _finalize_portal_session(s, base, user, pwd)
    return s

def search_user_get_id_with(sess: requests.Session, base: str, username_exact: str) -> Optional[int]:
    portal_root = _portal_root(base)
    payload = build_datatable_payload(search_value=username_exact, length=200, status_filter="")
    url = f"{portal_root}/admingetresellerusers.php"
    r = sess.post(url, headers=build_datatable_headers(portal_root), data=payload, timeout=30)
    r.raise_for_status()
    for row in _rows_from_datatable_response(r, url):
        uname = re.sub(r"<[^>]*>", "", str(row.get("username", "")))
        if uname != username_exact:
            continue
        raw_id = row.get("userId")
        try:
            return int(raw_id)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return None
    return None

def block_with(sess: requests.Session, base: str, user_id: int, username: str):
    url = f"{_portal_root(base)}/resellerUsers.php"
    return sess.get(url, params={"blockUser":"1","userId":str(user_id),"username":username}, timeout=20)

def unblock_with(sess: requests.Session, base: str, user_id: int, username: str):
    url = f"{_portal_root(base)}/resellerUsers.php"
    return sess.get(url, params={"unblockUser":"1","userId":str(user_id),"username":username}, timeout=20)

def expire_with(sess: requests.Session, base: str, user_id: int):
    url = f"{_portal_root(base)}/resellerUsers.php"
    return sess.get(url, params={"expireUserNow":"1","userId":str(user_id)}, timeout=20)

def renew_with(sess: requests.Session, base: str, user_id: int, username: str, plan_id: Optional[int] = None, expiry_date: Optional[str] = None):
    """
    Refill/renew user account via single-user refill GET endpoint.

    Format: resellerUsers.php?refilUser=1&username=X&userId=Y&planId=Z&refilltoken=T&expdate=E

    Note: Parameter is 'refilUser' (typo in portal, not 'refillUser')

    If plan_id or expiry_date not provided, will fetch user data to get them.
    """
    from datetime import datetime

    portal_root = _portal_root(base)

    # If we don't have planId or expdate, fetch them from the portal
    if plan_id is None or expiry_date is None:
        payload = build_datatable_payload(search_value=username, length=1, status_filter="")
        url_data = f"{portal_root}/admingetresellerusers.php"
        headers = build_datatable_headers(portal_root)
        resp = sess.post(url_data, headers=headers, data=payload, timeout=30)
        resp.raise_for_status()

        rows = _rows_from_datatable_response(resp, url_data)
        if not rows:
            raise RuntimeError(f"User {username} not found in portal")

        user_data = rows[0]

        # Extract planId if not provided
        if plan_id is None:
            plan_id_raw = user_data.get("planId")
            if plan_id_raw:
                plan_id = int(plan_id_raw)
            else:
                raise RuntimeError(f"planId not found for user {username}")

        # Extract expiry date if not provided
        if expiry_date is None:
            exp_raw = user_data.get("expirydatenew") or user_data.get("expirydate") or ""
            # Strip HTML tags
            expiry_date = re.sub(r"<[^>]*>", "", str(exp_raw)).strip()

    # Generate refill token in format: refill-YYYY-MM-DD-HH:MM:SS
    timestamp = datetime.now().strftime("%Y-%m-%d-%H:%M:%S")
    refilltoken = f"refill-{timestamp}"

    # Build GET request
    url = f"{portal_root}/resellerUsers.php"
    params = {
        "refilUser": "1",  # Note: typo in portal (not refillUser)
        "username": username,
        "userId": str(user_id),
        "planId": str(plan_id),
        "refilltoken": refilltoken,
        "expdate": expiry_date
    }

    return sess.get(url, params=params, timeout=30)