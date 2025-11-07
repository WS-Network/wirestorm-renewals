#!/usr/bin/env python3
"""
Test the sync functionality to diagnose why web UI isn't working.
This simulates what happens when you click the buttons.
"""
import sys
from pathlib import Path

# Add parent directory to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

print("="*70)
print("🔍 DIAGNOSTIC: Testing Sync Functionality")
print("="*70)
print()

# Step 1: Check database connection
print("1️⃣  Checking database connection...")
try:
    from app.db import SessionLocal, engine
    from app.models import Customer, PortalConfig, Subscription, Invoice
    
    with SessionLocal() as db:
        print("   ✅ Database connection successful")
        print(f"   Database URL: {engine.url}")
except Exception as e:
    print(f"   ❌ Database connection failed: {e}")
    sys.exit(1)

print()

# Step 2: Check if portal config exists
print("2️⃣  Checking for saved portal configuration...")
try:
    from sqlalchemy import select
    with SessionLocal() as db:
        conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()
        if conf:
            print(f"   ✅ Portal config found:")
            print(f"      Base URL: {conf.base_url}")
            print(f"      Username: {conf.username}")
            print(f"      Password: {'*' * len(conf.password) if conf.password else 'NOT SET'}")
        else:
            print("   ⚠️  No portal config saved in database")
            print("      You need to use 'Save & Sync Active' button first!")
except Exception as e:
    print(f"   ❌ Error checking config: {e}")

print()

# Step 3: Check environment variables
print("3️⃣  Checking environment variables (.env file)...")
try:
    from app.config import settings
    print(f"   PORTAL_BASE: {settings.PORTAL_BASE}")
    print(f"   PORTAL_USER: {settings.PORTAL_USER}")
    print(f"   PORTAL_PASS: {'*' * len(settings.PORTAL_PASS) if settings.PORTAL_PASS else 'NOT SET'}")
    
    if settings.PORTAL_USER == "your_login" or settings.PORTAL_PASS == "your_password":
        print("   ⚠️  WARNING: Credentials are still placeholders!")
        print("      Edit .env file with real credentials OR use web UI to save config")
except Exception as e:
    print(f"   ❌ Error reading settings: {e}")

print()

# Step 4: Check current database contents
print("4️⃣  Checking current database contents...")
try:
    with SessionLocal() as db:
        customer_count = db.query(Customer).count()
        config_count = db.query(PortalConfig).count()
        subscription_count = db.query(Subscription).count()
        invoice_count = db.query(Invoice).count()
        
        print(f"   Customers:     {customer_count} records")
        print(f"   PortalConfigs: {config_count} records")
        print(f"   Subscriptions: {subscription_count} records")
        print(f"   Invoices:      {invoice_count} records")
        
        if customer_count == 0:
            print("   ⚠️  Database is empty - no sync has run successfully yet")
except Exception as e:
    print(f"   ❌ Error checking database: {e}")

print()

# Step 5: Test if ISP client can be imported
print("5️⃣  Testing ISP client import...")
try:
    from app.isp.client import session_login_with, fetch_active_portal_rows
    print("   ✅ ISP client imported successfully")
except Exception as e:
    print(f"   ❌ Error importing ISP client: {e}")

print()

# Step 6: Offer to test login (if credentials are available)
print("6️⃣  Login Test Options:")
print()

has_env_creds = False
if settings.PORTAL_USER and settings.PORTAL_USER != "your_login" and \
   settings.PORTAL_PASS and settings.PORTAL_PASS != "your_password":
    has_env_creds = True

has_db_creds = False
try:
    with SessionLocal() as db:
        conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()
        if conf and conf.username and conf.password:
            has_db_creds = True
except:
    pass

if has_db_creds:
    print("   ✅ Portal credentials found in database")
    print("   Run: python test_sync_from_db.py")
elif has_env_creds:
    print("   ✅ Portal credentials found in .env")
    print("   Run: python scripts/run_daily.py")
else:
    print("   ⚠️  No valid credentials found!")
    print()
    print("   To fix this, you have 2 options:")
    print()
    print("   Option 1: Use Web UI (Recommended)")
    print("   -----------------------------------------")
    print("   1. Start server: python scripts/run_project.py")
    print("   2. Open browser: http://localhost:8000/frontend/")
    print("   3. Fill in Portal Settings:")
    print("      - Portal URL: https://185.100.219.67")
    print("      - Username: your_actual_username")
    print("      - Password: your_actual_password")
    print("   4. Click 'Save & Sync Active'")
    print()
    print("   Option 2: Edit .env file")
    print("   -----------------------------------------")
    print("   Edit .env and replace:")
    print("   PORTAL_USER=your_login      # ← Replace with real username")
    print("   PORTAL_PASS=your_password   # ← Replace with real password")
    print("   Then run: python scripts/run_daily.py")

print()
print("="*70)
print("✅ Diagnostic complete!")
print("="*70)
