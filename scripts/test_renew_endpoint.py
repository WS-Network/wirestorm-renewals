#!/usr/bin/env python3
"""
Test script to find the correct renew endpoint by inspecting portal responses.

This script will:
1. Login to the portal
2. Fetch a user's details
3. Show what renewal-related actions are available
4. Test the renew endpoint
"""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.db import SessionLocal
from app.models import PortalConfig
from app.isp.client import session_login_with, _portal_root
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

# Test different renew parameters
portal_root = _portal_root(base)
test_user_id = input("Enter a test user ID (from the web UI): ")

print("\n" + "="*60)
print("TESTING RENEW ENDPOINTS")
print("="*60)

# Test 1: renewUserNow=1
print("\nTest 1: renewUserNow=1 (current guess)")
url = f"{portal_root}/resellerUsers.php"
params = {"renewUserNow": "1", "userId": test_user_id}
print(f"URL: {url}")
print(f"Params: {params}")
resp = sess.get(url, params=params, timeout=20)
print(f"Status: {resp.status_code}")
print(f"Response (first 500 chars): {resp.text[:500]}")
print()

# Test 2: Check if there's a refill action
print("\nTest 2: Checking for 'refill' related actions")
# Fetch user page to see what actions are available
user_page = sess.get(f"{portal_root}/resellerUsers.php", timeout=20)
if "refill" in user_page.text.lower():
    print("[FOUND] 'refill' mentioned in page")
    # Try to find the refill URL pattern
    import re
    refill_matches = re.findall(r'(resellerUsers\.php\?[^"\']*refill[^"\']*)', user_page.text, re.IGNORECASE)
    if refill_matches:
        print("\nFound refill URL patterns:")
        for match in set(refill_matches[:5]):  # Show first 5 unique
            print(f"  - {match}")
else:
    print("[NOT FOUND] No 'refill' action found")
print()

# Test 3: Check for renew action
print("\nTest 3: Checking for 'renew' related actions")
if "renew" in user_page.text.lower():
    print("[FOUND] 'renew' mentioned in page")
    import re
    renew_matches = re.findall(r'(resellerUsers\.php\?[^"\']*renew[^"\']*)', user_page.text, re.IGNORECASE)
    if renew_matches:
        print("\nFound renew URL patterns:")
        for match in set(renew_matches[:5]):
            print(f"  - {match}")
else:
    print("[NOT FOUND] No 'renew' action found")
print()

# Test 4: Check the action buttons HTML
print("\nTest 4: Looking for action buttons in HTML")
import re
action_pattern = r'href=["\']resellerUsers\.php\?([^"\']+)["\']'
actions = re.findall(action_pattern, user_page.text)
if actions:
    print("\nFound action URL parameters (first 10):")
    for action in list(set(actions))[:10]:
        print(f"  - {action}")

print("\n" + "="*60)
print("RECOMMENDATIONS")
print("="*60)
print("""
The renew endpoint might not exist or uses different parameters.

To find the CORRECT renew endpoint:

1. Open your browser and go to: {}

2. Open Developer Tools (F12) → Network tab → Clear

3. Click the "Refill User" or "Renew" button for a test user

4. In Network tab, find the request that was made

5. Right-click → Copy → Copy as cURL (or check the request URL and params)

6. Update app/isp/client.py renew_with() function with the correct endpoint

Alternatively, the portal might use:
- A different endpoint (not resellerUsers.php)
- POST instead of GET
- JavaScript/AJAX call
- Special form data or tokens
""".format(base + "/radiusnew/resellerUsers.php"))
