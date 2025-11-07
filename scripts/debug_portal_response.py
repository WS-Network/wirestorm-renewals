#!/usr/bin/env python3
"""Debug script to see what the portal actually returns."""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.db import SessionLocal
from app.models import PortalConfig
from app.isp.client import session_login_with, build_datatable_payload, build_datatable_headers, _portal_root, _rows_from_datatable_response
from sqlalchemy import select

# Get credentials from database
db = SessionLocal()
conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()
if not conf:
    print("ERROR: No portal config found. Use the web UI to save credentials first.")
    sys.exit(1)

base = conf.base_url
user = conf.username
pwd = conf.password

print(f"Portal: {base}")
print(f"User: {user}")
print()

# Login
print("Logging in...")
sess = session_login_with(base, user, pwd)
print("[OK] Login successful")
print()

# Get portal root
portal_root = _portal_root(base)
sess.get(f"{portal_root}/resellerUsers.php", timeout=30)

# Build payload WITH status filter
print("=== Testing WITH status filter ===")
payload_with_filter = build_datatable_payload(
    draw=1,
    start=0,
    length=10,
    status_filter="Active"
)
headers = build_datatable_headers(portal_root)
url = f"{portal_root}/admingetresellerusers.php"

resp = sess.post(url, headers=headers, data=payload_with_filter, timeout=60)
resp.raise_for_status()
raw_rows_with = _rows_from_datatable_response(resp, url)

print(f"Rows returned: {len(raw_rows_with)}")
if raw_rows_with:
    print("\nFirst row sample:")
    first = raw_rows_with[0]
    print(f"  username: {first.get('username')}")
    print(f"  available: {first.get('available')}")
    print(f"  status: {first.get('status')}")
    print(f"  userfname: {first.get('userfname')}")
    print("\nAll keys in first row:")
    for key in sorted(first.keys()):
        print(f"  {key}: {first.get(key)}")
print()

# Build payload WITHOUT status filter
print("=== Testing WITHOUT status filter ===")
payload_no_filter = build_datatable_payload(
    draw=1,
    start=0,
    length=10,
    status_filter=None
)

resp2 = sess.post(url, headers=headers, data=payload_no_filter, timeout=60)
resp2.raise_for_status()
raw_rows_without = _rows_from_datatable_response(resp2, url)

print(f"Rows returned: {len(raw_rows_without)}")
if raw_rows_without:
    print("\nFirst row sample:")
    first = raw_rows_without[0]
    print(f"  username: {first.get('username')}")
    print(f"  available: {first.get('available')}")
    print(f"  status: {first.get('status')}")
    print(f"  userfname: {first.get('userfname')}")

    print("\nAll unique status values:")
    statuses = set()
    for row in raw_rows_without[:20]:  # Check first 20
        status = row.get('available') or row.get('status') or row.get('Status') or ''
        statuses.add(str(status))
    for s in sorted(statuses):
        print(f"  - {repr(s)}")
