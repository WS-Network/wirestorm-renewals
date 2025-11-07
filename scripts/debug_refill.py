#!/usr/bin/env python3
"""
Debug script to test the refill endpoint and see actual responses.
"""
import os
import sys
from pathlib import Path
from datetime import datetime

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

# Get a sample customer with user_id
customer = db.query(Customer).filter(Customer.user_id_numeric.isnot(None)).first()
if not customer:
    print("ERROR: No customers with user_id found.")
    sys.exit(1)

print(f"Testing refill for user: {customer.username} (ID: {customer.user_id_numeric})")
print()

# Login
sess = session_login_with(conf.base_url, conf.username, conf.password)
portal_root = _portal_root(conf.base_url)

# First, visit the resellerUsers.php page to ensure session state is set
print("Step 1: Visiting resellerUsers.php to set session state...")
resp = sess.get(f"{portal_root}/resellerUsers.php", timeout=30)
print(f"Status: {resp.status_code}")
print()

# Now try the refill endpoint
print("Step 2: Calling refillbulk.php endpoint...")
url = f"{portal_root}/refillbulk.php"

# Generate bulk token
timestamp = datetime.now().strftime("%Y-%m-%d-%H:%M:%S")
bulktoken = f"bulk-{timestamp}"

# POST data
data = {
    "users[]": str(customer.user_id_numeric),
    "refillBulk": "Refill Selected",
    "bulktoken": bulktoken
}

headers = {
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": f"{portal_root}/resellerUsers.php"
}

print(f"URL: {url}")
print(f"Data: {data}")
print(f"Headers: {headers}")
print()

resp = sess.post(url, data=data, headers=headers, timeout=30)

print("=" * 70)
print("RESPONSE")
print("=" * 70)
print(f"Status Code: {resp.status_code}")
print(f"Content-Type: {resp.headers.get('Content-Type', 'unknown')}")
print()
print("Response body:")
print(resp.text)
print()

# Try to analyze the response
if resp.status_code == 200:
    if "success" in resp.text.lower():
        print("[SUCCESS] Response contains 'success'")
    elif "error" in resp.text.lower():
        print("[ERROR] Response contains 'error'")
        if "token" in resp.text.lower():
            print("  → Might be a token/session issue")
        if "permission" in resp.text.lower():
            print("  → Might be a permissions issue")
    else:
        print("[UNKNOWN] Response doesn't contain success/error indicators")
else:
    print(f"[FAILED] HTTP {resp.status_code}")

print()
print("=" * 70)
print("TESTING ALTERNATIVE: Check if there's a single-user refill endpoint")
print("=" * 70)

# Try looking for refill button in the HTML
user_page = sess.get(f"{portal_root}/resellerUsers.php", timeout=20)
import re

# Look for refill-related patterns
refill_patterns = [
    r'RefillUser\([^)]+\)',
    r'refill[^"\']*\.php[^"\']*',
    r'href="[^"]*refill[^"]*"',
]

print("\nSearching for refill patterns in HTML...")
for pattern in refill_patterns:
    matches = re.findall(pattern, user_page.text, re.IGNORECASE)
    if matches:
        print(f"\nPattern: {pattern}")
        for match in list(set(matches))[:3]:
            print(f"  - {match}")

print()
print("=" * 70)
print("RECOMMENDATION")
print("=" * 70)
print("""
If the refillbulk.php endpoint is returning an error or not working:

1. Check if there's a single-user refill endpoint (not bulk)
2. The portal might require visiting a specific page first
3. There might be CSRF tokens or session validation
4. Try manually clicking refill in browser with Network tab open
5. Capture the EXACT request including all headers and cookies
""")
