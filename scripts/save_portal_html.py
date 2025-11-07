#!/usr/bin/env python3
"""Save portal HTML for manual inspection."""
import sys
from pathlib import Path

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

sess = session_login_with(conf.base_url, conf.username, conf.password)
portal_root = _portal_root(conf.base_url)
resp = sess.get(f"{portal_root}/resellerUsers.php", timeout=30)

# Save to file
output = PROJECT_ROOT / "portal_page.html"
output.write_text(resp.text, encoding='utf-8')
print(f"Saved portal HTML to: {output}")
print(f"File size: {len(resp.text)} bytes")
print("\nNow search for 'RefillUser' and 'submitrefill' in the file")
