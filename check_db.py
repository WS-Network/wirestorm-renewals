#!/usr/bin/env python3
"""Quick script to check what's in the database."""
import sqlite3
import os
from pathlib import Path

db_path = Path(__file__).parent / "wirestorm.sqlite"

if not db_path.exists():
    print(f"❌ Database not found at: {db_path}")
    exit(1)

print(f"✅ Database found: {db_path}")
print(f"   Size: {db_path.stat().st_size:,} bytes")
print(f"   Last modified: {db_path.stat().st_mtime}")
print()

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [row[0] for row in cursor.fetchall()]

print(f"📊 Tables in database ({len(tables)}):")
for table in tables:
    print(f"   - {table}")
print()

# Check each table's row count
print("📈 Row counts:")
for table in tables:
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"   {table:20s} : {count:5d} rows")
    except Exception as e:
        print(f"   {table:20s} : Error - {e}")
print()

# Show some sample data from key tables
key_tables = ['customers', 'portal_configs', 'subscriptions', 'invoices']

for table in key_tables:
    if table not in tables:
        continue
    
    print(f"\n{'='*60}")
    print(f"📋 Sample data from '{table}' (first 5 rows):")
    print('='*60)
    
    try:
        cursor.execute(f"SELECT * FROM {table} LIMIT 5")
        rows = cursor.fetchall()
        
        if not rows:
            print("   (empty table)")
            continue
        
        # Get column names
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [col[1] for col in cursor.fetchall()]
        
        # Print header
        print("   " + " | ".join(columns))
        print("   " + "-" * 80)
        
        # Print rows
        for row in rows:
            print("   " + " | ".join(str(v)[:30] if v else "NULL" for v in row))
    
    except Exception as e:
        print(f"   Error: {e}")

conn.close()
print("\n✅ Database check complete!")
