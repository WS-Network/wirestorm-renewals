#!/usr/bin/env python3
"""
Standalone script to export active users from ISP portal to Excel.

Usage:
    python scripts/export_active_to_excel.py

Environment variables:
    PORTAL_BASE: ISP portal base URL (default: https://185.100.219.67)
    PORTAL_USER: Portal username (required)
    PORTAL_PASS: Portal password (required)
    OUTDIR: Output directory for Excel file (default: current directory)
"""
import os
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path so we can import from app package
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from app.isp.client import session_login_with, fetch_active_portal_rows

BASE = os.getenv("PORTAL_BASE", "https://185.100.219.67").rstrip("/")
USER = os.getenv("PORTAL_USER")
PASS = os.getenv("PORTAL_PASS")
OUTDIR = os.getenv("OUTDIR", ".")

def main():
    """Main function to export active users to Excel."""
    if not USER or not PASS:
        print("ERROR: Set PORTAL_USER and PORTAL_PASS environment variables", file=sys.stderr)
        sys.exit(1)

    print(f"Logging in to portal: {BASE}")
    try:
        sess = session_login_with(BASE, USER, PASS)
    except Exception as e:
        print(f"ERROR: Login failed: {e}", file=sys.stderr)
        sys.exit(1)

    print("Fetching active users from portal...")
    try:
        rows = fetch_active_portal_rows(
            sess,
            BASE,
            page_size=10000,
            status_filter="Active"
        )
    except Exception as e:
        print(f"ERROR: Failed to fetch users: {e}", file=sys.stderr)
        sys.exit(1)

    if not rows:
        print("No active users found")
        return

    # Convert to DataFrame for Excel export
    export_rows = []
    for row in rows:
        export_rows.append({
            "username": row.get("username", ""),
            "fullname": row.get("fullname", ""),
            "phone": row.get("phone_e164", ""),
            "planname": row.get("planname", ""),
            "expiry": row.get("expirydate", ""),
            "status": row.get("status", ""),
            "user_id": row.get("user_id", ""),
            "plan_price_cents": row.get("plan_price_cents", ""),
        })

    df = pd.DataFrame(export_rows)

    # Generate timestamped filename
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = os.path.join(OUTDIR, f"active_users_{ts}.xlsx")

    # Export to Excel
    df.to_excel(out, index=False, sheet_name="Active Users")
    print(f"✓ Successfully exported {len(df)} active users to: {out}")

if __name__ == "__main__":
    main()