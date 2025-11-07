#!/usr/bin/env python3
"""
Find where to get the planId for refill.
"""
import sys
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.db import SessionLocal
from app.models import PortalConfig
from app.isp.client import (
    session_login_with,
    _portal_root,
    build_datatable_payload,
    build_datatable_headers,
    _rows_from_datatable_response
)
from sqlalchemy import select

# Get credentials
db = SessionLocal()
conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()
if not conf:
    print("ERROR: No portal config found.")
    sys.exit(1)

sess = session_login_with(conf.base_url, conf.username, conf.password)
portal_root = _portal_root(conf.base_url)
sess.get(f"{portal_root}/resellerUsers.php", timeout=30)

# Fetch one user
payload = build_datatable_payload(start=0, length=1, status_filter="Active")
url = f"{portal_root}/admingetresellerusers.php"
headers = build_datatable_headers(portal_root)
resp = sess.post(url, headers=headers, data=payload, timeout=60)
rows = _rows_from_datatable_response(resp, url)

if not rows:
    print("No users found")
    sys.exit(1)

user = rows[0]

print("Complete user data:")
print("=" * 70)
print(json.dumps(user, indent=2, default=str))
print()

# Look for planId or planid
plan_keys = [k for k in user.keys() if 'plan' in k.lower()]
print(f"Keys containing 'plan': {plan_keys}")
print()

for key in plan_keys:
    print(f"{key}: {user[key]}")
