#!/usr/bin/env python3
"""Analyze what action endpoints are available in the portal."""
import os
import sys
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.db import SessionLocal
from app.models import PortalConfig, Customer
from app.isp.client import session_login_with, _portal_root, build_datatable_payload, build_datatable_headers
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
    print("ERROR: No customers with user_id found. Sync users first.")
    sys.exit(1)

print(f"Analyzing portal for user: {customer.username} (ID: {customer.user_id_numeric})")
print()

# Login
sess = session_login_with(conf.base_url, conf.username, conf.password)
portal_root = _portal_root(conf.base_url)

# Fetch the user list page HTML
print("Fetching portal HTML...")
resp = sess.get(f"{portal_root}/resellerUsers.php", timeout=30)

# Extract all action URLs
print("\nSearching for action patterns...")
print("="*70)

# Pattern 1: Direct href links
href_pattern = r'href=["\']([^"\']*resellerUsers\.php\?[^"\']+)["\']'
hrefs = re.findall(href_pattern, resp.text)

# Pattern 2: onclick with RefillUser function
refill_pattern = r'RefillUser\([^)]+\)'
refills = re.findall(refill_pattern, resp.text)

# Categorize actions
actions = {}
for href in hrefs:
    # Extract action parameter
    if 'blockUser' in href:
        actions.setdefault('block', []).append(href)
    elif 'unblockUser' in href:
        actions.setdefault('unblock', []).append(href)
    elif 'expireUserNow' in href:
        actions.setdefault('expire', []).append(href)
    elif 'renewUserNow' in href:
        actions.setdefault('renew', []).append(href)
    elif 'refill' in href.lower():
        actions.setdefault('refill', []).append(href)
    elif 'disconnectMac' in href:
        actions.setdefault('disconnect', []).append(href)
    elif 'resetMac' in href:
        actions.setdefault('reset_mac', []).append(href)

print("\nFOUND ACTIONS:")
for action_type, urls in actions.items():
    print(f"\n{action_type.upper()}:")
    for url in list(set(urls))[:3]:  # Show first 3 unique
        print(f"  {url}")

if refills:
    print(f"\nREFILL ONCLICK FUNCTIONS:")
    for refill in refills[:3]:
        print(f"  {refill}")

# Check if renewUserNow exists
if 'renew' in actions:
    print("\n" + "="*70)
    print("RENEW ACTION FOUND!")
    print("="*70)
    example = actions['renew'][0]
    print(f"\nExample URL: {example}")

    # Test it
    print("\nTesting renew endpoint...")
    test_url = f"{portal_root}/resellerUsers.php?renewUserNow=1&userId={customer.user_id_numeric}"
    print(f"GET {test_url}")
    test_resp = sess.get(test_url, timeout=20)
    print(f"Status: {test_resp.status_code}")
    print(f"Response length: {len(test_resp.text)} chars")

    if 'success' in test_resp.text.lower():
        print("[SUCCESS] Response contains 'success'")
    elif 'error' in test_resp.text.lower():
        print("[ERROR] Response contains 'error'")
    else:
        print("[UNKNOWN] Response doesn't contain success/error")
        print(f"First 300 chars: {test_resp.text[:300]}")
else:
    print("\n" + "="*70)
    print("NO RENEW ACTION FOUND IN HTML!")
    print("="*70)
    print("""
The portal might use:
1. JavaScript/AJAX for renewal (not visible in HTML)
2. A 'Refill' function instead of 'Renew'
3. A different page/endpoint entirely

TO FIX THIS:
1. Open browser → F12 → Network tab
2. Navigate to your portal and click the renewal/refill button
3. Find the HTTP request in Network tab
4. Copy the URL and parameters
5. Update app/isp/client.py renew_with() function
    """)

if 'refill' in actions:
    print("\nHOWEVER, REFILL ACTIONS WERE FOUND:")
    print("The portal might use 'refill' instead of 'renew'")
    print("\nExample refill URL:")
    print(f"  {actions['refill'][0]}")
