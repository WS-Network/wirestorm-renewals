import re
from datetime import datetime, date, timedelta

PLAN_PRICES_USD_CENTS = {
    # Portal format (lowercase)
    "OPEN SPEED 8GB": 3000,
    "OPEN SPEED 11GB": 4000,
    "OPEN SPEED 15GB": 5500,
    "OPEN SPEED 18GB": 6500,
    "OPEN SPEED 22GB": 7500,
    "OPEN SPEED 37GB": 9500,
    "REAL IP": 1000,
    # Legacy format (in case portal changes)
    "UNLIMITED 8GB DAILY QUOTA": 3000,
    "UNLIMITED 11GB DAILY QUOTA": 4000,
    "UNLIMITED 15GB DAILY QUOTA": 5500,
    "UNLIMITED 18GB DAILY QUOTA": 6500,
    "UNLIMITED 22GB DAILY QUOTA": 7500,
    "UNLIMITED 37GB DAILY QUOTA": 9500,
}

def e164(raw: str, default_cc: str = "+961") -> str | None:
    if not raw: return None
    s = re.sub(r"[^\d+]", "", raw)
    if not s: return None
    if s.startswith("+"): return s
    digits = re.sub(r"\D","", s)
    cc_digits = default_cc.replace("+","")
    if digits.startswith(cc_digits): return f"+{digits}"
    return f"{default_cc}{digits}"

def parse_date(s: str) -> date | None:
    if not s: return None
    s = s.strip()
    fmts = ("%Y-%m-%d","%d/%m/%Y","%m/%d/%Y","%Y/%m/%d","%d-%m-%Y",
            "%Y-%m-%d %H:%M:%S","%d/%m/%Y %H:%M","%Y-%m-%dT%H:%M:%S")
    for f in fmts:
        try: return datetime.strptime(s,f).date()
        except: pass
    try: return datetime.fromisoformat(s.split()[0]).date()
    except: return None


def plan_price_cents(planname: str | None) -> int | None:
    if not planname:
        return None
    key = re.sub(r"\s+", " ", planname).strip().upper()
    return PLAN_PRICES_USD_CENTS.get(key)