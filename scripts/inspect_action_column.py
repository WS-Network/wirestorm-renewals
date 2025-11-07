#!/usr/bin/env python3
"""
Inspect the Action column from DataTable response to see refill button parameters.
"""
import sys
from pathlib import Path
import re
import html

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

# Visit the main page first
sess.get(f"{portal_root}/resellerUsers.php", timeout=30)

# Fetch just one user
payload = build_datatable_payload(start=0, length=1, status_filter="Active")
url = f"{portal_root}/admingetresellerusers.php"
headers = build_datatable_headers(portal_root)

resp = sess.post(url, headers=headers, data=payload, timeout=60)
rows = _rows_from_datatable_response(resp, url)

if not rows:
    print("No users found")
    sys.exit(1)

# Get first user
user = rows[0]

print("First user data:")
print("=" * 70)
print(f"Username: {user.get('username', '')}")
print(f"User ID: {user.get('userId', '')}")
print()

# Check the Action column
action_html = user.get('Action', '')
print("Action column HTML:")
print("=" * 70)
print(action_html)
print()

# Decode HTML entities
decoded = html.unescape(action_html)
print("Decoded:")
print("=" * 70)
print(decoded)
print()

# Extract RefillUser call
refill_pattern = r'RefillUser\([^)]+\)'
matches = re.findall(refill_pattern, decoded)

if matches:
    print("Found RefillUser calls:")
    print("=" * 70)
    for match in matches:
        print(match)
        print()

        # Try to parse parameters
        param_pattern = r"RefillUser\('([^']*)',\s*'?(\d+)'?,\s*'?(\d+)'?,\s*'([^']*)',\s*'([^']*)',\s*'([^']*)'"
        param_match = re.search(param_pattern, match)
        if param_match:
            textmsg, userId, planId, username, expdate, refilltoken = param_match.groups()
            print("Parsed parameters:")
            print(f"  textmsg: {textmsg}")
            print(f"  userId: {userId}")
            print(f"  planId: {planId}")
            print(f"  username: {username}")
            print(f"  expdate: {expdate}")
            print(f"  refilltoken: {refilltoken}")
            print()

            # Construct the GET URL
            url = f"resellerUsers.php?refilUser=1&username={username}&userId={userId}&planId={planId}&refilltoken={refilltoken}&expdate={expdate}"
            print("Refill URL:")
            print(f"  {url}")
else:
    print("No RefillUser calls found in Action column")
    print("\nSearching for any 'refill' mentions:")
    if 'refill' in decoded.lower():
        print("Found 'refill' in action column")
        # Show relevant snippet
        idx = decoded.lower().index('refill')
        snippet = decoded[max(0, idx-50):idx+100]
        print(f"Snippet: {snippet}")
