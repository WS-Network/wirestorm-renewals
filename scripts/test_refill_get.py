#!/usr/bin/env python3
"""
Test the refilUser GET endpoint based on JavaScript analysis.
Format: resellerUsers.php?refilUser=1&username=X&userId=Y&planId=Z&refilltoken=T&expdate=E
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.db import SessionLocal
from app.models import PortalConfig, Customer
from app.isp.client import session_login_with, _portal_root
from sqlalchemy import select

# Get credentials
db = SessionLocal()
conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()
if not conf:
    print("ERROR: No portal config found.")
    sys.exit(1)

# Get a customer
customer = db.query(Customer).filter(Customer.user_id_numeric.isnot(None)).first()
if not customer:
    print("ERROR: No customers with user_id found.")
    sys.exit(1)

print(f"Testing refill for: {customer.username} (ID: {customer.user_id_numeric})")
print()

sess = session_login_with(conf.base_url, conf.username, conf.password)
portal_root = _portal_root(conf.base_url)

# We need to figure out what planId and refilltoken should be
# Let's try some common values

print("=" * 70)
print("TEST 1: Minimal parameters (no planId, no refilltoken, no expdate)")
print("=" * 70)

params = {
    "refilUser": "1",  # Note: typo in portal (not refillUser)
    "userId": str(customer.user_id_numeric),
    "username": customer.username
}

url = f"{portal_root}/resellerUsers.php"
print(f"GET {url}")
print(f"Params: {params}")

resp = sess.get(url, params=params, timeout=20)
print(f"Status: {resp.status_code}")
print(f"Response length: {len(resp.text)} chars")
print(f"Redirected to: {resp.url}")

if "success" in resp.url.lower():
    print("[SUCCESS] URL contains 'success'")
elif "error" in resp.url.lower():
    print("[ERROR] URL contains 'error'")

print(f"First 500 chars of response: {resp.text[:500]}")
print()

# Test 2: With additional parameters
print("=" * 70)
print("TEST 2: With planId=0, refilltoken='test', expdate=today")
print("=" * 70)

params2 = {
    "refilUser": "1",
    "userId": str(customer.user_id_numeric),
    "username": customer.username,
    "planId": "0",
    "refilltoken": datetime.now().strftime("%Y%m%d%H%M%S"),  # timestamp as token
    "expdate": datetime.now().strftime("%Y-%m-%d")
}

print(f"GET {url}")
print(f"Params: {params2}")

resp2 = sess.get(url, params=params2, timeout=20)
print(f"Status: {resp2.status_code}")
print(f"Redirected to: {resp2.url}")

if "success" in resp2.url.lower():
    print("[SUCCESS] URL contains 'success'")
elif "error" in resp2.url.lower():
    print("[ERROR] URL contains 'error'")

print()

print("=" * 70)
print("IMPORTANT NOTE")
print("=" * 70)
print("""
The portal likely validates these parameters. To find the correct values:

1. Open browser → https://185.100.219.67/radiusnew/resellerUsers.php
2. Right-click on a user's "Refill" button → Inspect Element
3. Look for the onclick attribute with RefillUser(...)
4. You'll see the actual values for: planId, refilltoken, expdate

OR

1. Open Network tab in F12
2. Click "Refill" button
3. Copy the actual GET request URL

Then update app/isp/client.py renew_with() function with the correct format.
""")
