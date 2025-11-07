#!/usr/bin/env python3
"""
Simple test to verify the sync mechanism works.
Run this to test if portal credentials and sync functionality work.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

print("="*70)
print("🧪 TESTING: Portal Sync Mechanism")
print("="*70)
print()

# Get credentials from user
print("Enter your portal credentials to test:")
print()
base_url = input("Portal URL [https://185.100.219.67]: ").strip() or "https://185.100.219.67"
username = input("Username: ").strip()
password = input("Password: ").strip()

if not username or not password:
    print("\n❌ Username and password are required!")
    sys.exit(1)

print()
print("Testing with:")
print(f"  URL: {base_url}")
print(f"  Username: {username}")
print(f"  Password: {'*' * len(password)}")
print()

# Test 1: Login
print("1️⃣  Testing portal login...")
try:
    from app.isp.client import session_login_with
    sess = session_login_with(base_url, username, password)
    print("   ✅ Login successful!")
except Exception as e:
    print(f"   ❌ Login failed: {e}")
    print()
    print("Common causes:")
    print("  - Wrong username or password")
    print("  - Portal URL is incorrect")
    print("  - Network connectivity issue")
    print("  - Portal requires captcha")
    sys.exit(1)

print()

# Test 2: Fetch users
print("2️⃣  Fetching active users from portal...")
try:
    from app.isp.client import fetch_active_portal_rows
    rows = fetch_active_portal_rows(sess, base_url, page_size=10, status_filter="Active")
    print(f"   ✅ Fetched {len(rows)} active users")
    
    if len(rows) > 0:
        print()
        print("   Sample user (first one):")
        first = rows[0]
        print(f"     Username: {first.get('username')}")
        print(f"     Fullname: {first.get('fullname')}")
        print(f"     Phone: {first.get('phone_e164')}")
        print(f"     Plan: {first.get('planname')}")
        print(f"     Expiry: {first.get('expirydate')}")
        print(f"     Status: {first.get('status')}")
    else:
        print("   ⚠️  No active users found in portal")
        print("      This could mean:")
        print("      - No users are currently active")
        print("      - Status filter is too strict")
        
except Exception as e:
    print(f"   ❌ Fetch failed: {e}")
    sys.exit(1)

print()

# Test 3: Save to database
print("3️⃣  Syncing to database...")
try:
    from app.db import SessionLocal
    from app.api.routes.config import _fetch_active_users
    
    with SessionLocal() as db:
        count = _fetch_active_users(sess, base_url, db)
        print(f"   ✅ Synced {count} users to database")
        
except Exception as e:
    print(f"   ❌ Database sync failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()

# Test 4: Verify database contents
print("4️⃣  Verifying database contents...")
try:
    from app.db import SessionLocal
    from app.models import Customer, Subscription, Invoice
    
    with SessionLocal() as db:
        customer_count = db.query(Customer).count()
        subscription_count = db.query(Subscription).count()
        invoice_count = db.query(Invoice).count()
        
        print(f"   Customers: {customer_count}")
        print(f"   Subscriptions: {subscription_count}")
        print(f"   Invoices: {invoice_count}")
        
        if customer_count > 0:
            print()
            print("   Sample customers:")
            customers = db.query(Customer).limit(3).all()
            for c in customers:
                print(f"     - {c.username}: {c.fullname} ({c.phone_e164})")
        
except Exception as e:
    print(f"   ❌ Error checking database: {e}")

print()
print("="*70)
print("✅ TEST COMPLETE!")
print("="*70)
print()
print("Next steps:")
print("  1. Start the web server: python scripts/run_project.py")
print("  2. Open http://localhost:8000/frontend/")
print("  3. You should see the synced customers in the table")
print()
