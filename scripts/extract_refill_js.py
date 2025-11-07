#!/usr/bin/env python3
"""
Extract the RefillUser JavaScript function from the portal to understand what it does.
"""
import os
import sys
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.db import SessionLocal
from app.models import PortalConfig
from app.isp.client import session_login_with, _portal_root
from sqlalchemy import select

# Get credentials
db = SessionLocal()
conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()
if not conf:
    print("ERROR: No portal config found.")
    sys.exit(1)

print("Fetching portal page...")
sess = session_login_with(conf.base_url, conf.username, conf.password)
portal_root = _portal_root(conf.base_url)

# Fetch the main page
resp = sess.get(f"{portal_root}/resellerUsers.php", timeout=30)

print("Searching for RefillUser function...")
print("=" * 70)

# Look for the RefillUser function definition
refill_func_pattern = r'function\s+RefillUser\s*\([^)]*\)\s*\{[^}]*\}'
match = re.search(refill_func_pattern, resp.text, re.DOTALL)

if match:
    print("FOUND RefillUser function:")
    print(match.group(0))
else:
    print("RefillUser function not found in inline scripts")
    print("\nSearching for external script files...")

    # Look for script tags
    script_tags = re.findall(r'<script[^>]*src=["\']([^"\']+)["\'][^>]*>', resp.text)
    print(f"\nFound {len(script_tags)} external scripts:")
    for script in script_tags[:10]:
        print(f"  - {script}")

print("\n" + "=" * 70)
print("Searching for submitrefill function...")
print("=" * 70)

# Look for submitrefill function
submitrefill_pattern = r'function\s+submitrefill\s*\([^)]*\)\s*\{[^}]*\}'
match = re.search(submitrefill_pattern, resp.text, re.DOTALL)

if match:
    print("FOUND submitrefill function:")
    print(match.group(0))
else:
    print("submitrefill function not found")

print("\n" + "=" * 70)
print("Looking for AJAX calls in the page...")
print("=" * 70)

# Look for $.ajax, $.post, or fetch calls
ajax_patterns = [
    r'\$\.ajax\s*\([^)]*\)',
    r'\$\.post\s*\([^)]*\)',
    r'fetch\s*\([^)]*\)',
]

for pattern in ajax_patterns:
    matches = re.findall(pattern, resp.text, re.DOTALL)
    if matches:
        print(f"\nPattern: {pattern}")
        for match in matches[:3]:
            # Clean up the match
            clean = match.replace('\n', ' ').replace('\t', ' ')
            clean = re.sub(r'\s+', ' ', clean)
            if len(clean) > 200:
                clean = clean[:200] + "..."
            print(f"  {clean}")

print("\n" + "=" * 70)
print("MANUAL INSPECTION NEEDED")
print("=" * 70)
print("""
Please open your browser and:

1. Go to: https://185.100.219.67/radiusnew/resellerUsers.php
2. Press F12 → Sources tab
3. Press Ctrl+Shift+F (Search All Files)
4. Search for: "RefillUser"
5. Find the function definition
6. Copy the entire function here

OR

1. Open Network tab → Clear
2. Click "Refill" on any user
3. Click "Refill Selected" in the confirmation popup
4. Find the network request that performs the actual refill
5. Copy as cURL or save as HAR
""")
