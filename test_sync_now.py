#!/usr/bin/env python3
"""
Quick sync test with provided credentials.
Tests portal login and syncs active users to database.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

# Credentials
BASE_URL = "https://185.100.219.67"
USERNAME = "joekyro"
PASSWORD = "joe@brave"

print("="*70)
print("🧪 SYNC TEST with credentials")
print("="*70)
print()
print(f"Portal: {BASE_URL}")
print(f"User: {USERNAME}")
print(f"Pass: {'*' * len(PASSWORD)}")
print()

# Test 1: Login
print("1️⃣  Testing portal login...")
try:
    from app.isp.client import session_login_with
    sess = session_login_with(BASE_URL, USERNAME, PASSWORD)
    print("   ✅ Login successful!")
except Exception as e:
    print(f"   ❌ Login failed: {e}")
    sys.exit(1)

print()

# Test 2: Fetch users
print("2️⃣  Fetching active users from portal...")
try:
    from app.isp.client import fetch_active_portal_rows
    rows = fetch_active_portal_rows(sess, BASE_URL, page_size=100, status_filter="Active")
    print(f"   ✅ Fetched {len(rows)} active users from portal")
    
    if len(rows) > 0:
        print()
        print(f"   Showing first 5 users:")
        for i, user in enumerate(rows[:5], 1):
            username = user.get('username', 'N/A')
            fullname = user.get('fullname', 'N/A')
            phone = user.get('phone_e164', 'N/A')
            plan = user.get('planname', 'N/A')
            expiry = user.get('expirydate', 'N/A')
            print(f"   {i}. {username} - {fullname}")
            print(f"      Phone: {phone}, Plan: {plan}, Expires: {expiry}")
    else:
        print("   ⚠️  No active users found")
        
except Exception as e:
    print(f"   ❌ Fetch failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()

# Test 3: Save to database
print("3️⃣  Syncing to database...")
try:
    from app.db import SessionLocal
    from app.api.routes.config import _fetch_active_users
    
    with SessionLocal() as db:
        count = _fetch_active_users(sess, BASE_URL, db)
        print(f"   ✅ Synced {count} users to database")
        
except Exception as e:
    print(f"   ❌ Database sync failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()

# Test 4: Verify database
print("4️⃣  Verifying database contents...")
try:
    from app.db import SessionLocal
    from app.models import Customer, Subscription, Invoice
    
    with SessionLocal() as db:
        customer_count = db.query(Customer).count()
        subscription_count = db.query(Subscription).count()
        invoice_count = db.query(Invoice).count()
        
        print(f"   📊 Database Statistics:")
        print(f"      Customers: {customer_count}")
        print(f"      Subscriptions: {subscription_count}")
        print(f"      Invoices: {invoice_count}")
        
        if customer_count > 0:
            print()
            print(f"   📋 Sample customers (first 5):")
            customers = db.query(Customer).limit(5).all()
            for c in customers:
                print(f"      - {c.username}: {c.fullname} | {c.phone_e164} | {c.planname}")
        else:
            print("   ⚠️  Database is still empty!")
        
except Exception as e:
    print(f"   ❌ Error checking database: {e}")
    import traceback
    traceback.print_exc()

print()

# Test 5: Save config to database for future use
print("5️⃣  Saving portal config to database...")
try:
    from app.db import SessionLocal
    from app.models import PortalConfig
    from sqlalchemy import select
    
    with SessionLocal() as db:
        # Check if config exists
        conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()
        
        if conf:
            conf.base_url = BASE_URL
            conf.username = USERNAME
            conf.password = PASSWORD
            print(f"   ✅ Updated existing portal config")
        else:
            conf = PortalConfig(
                base_url=BASE_URL,
                username=USERNAME,
                password=PASSWORD,
                active=True
            )
            db.add(conf)
            print(f"   ✅ Created new portal config")
        
        db.commit()
        print(f"      Now web UI buttons will work automatically!")
        
except Exception as e:
    print(f"   ⚠️  Could not save config: {e}")

print()
print("="*70)
print("✅ TEST COMPLETE!")
print("="*70)
print()
print("Next steps:")
print("  1. Start web server: python scripts\\run_project.py")
print("  2. Open http://localhost:8000/frontend/")
print("  3. You should see {customer_count} customers in the table")
print("  4. The 'Fetch Active Users' button will now work automatically")
print()
