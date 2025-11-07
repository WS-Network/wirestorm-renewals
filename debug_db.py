import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[0]
sys.path.insert(0, str(PROJECT_ROOT))

print("Importing modules...")
from app.db import engine, Base
from app import models

print(f"Base metadata tables: {Base.metadata.tables.keys()}")
print(f"Engine: {engine}")
print(f"Database URL: {engine.url}")

print("\nCreating all tables...")
Base.metadata.create_all(bind=engine)

print("\nChecking what was created...")
import sqlite3
conn = sqlite3.connect('data/wirestorm.db')
print('\nTables in database:')
for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'"):
    print(f"  - {row[0]}")

print('\nCustomers table schema:')
for row in conn.execute('PRAGMA table_info(customers)'):
    print(f"  {row}")
conn.close()

print("\nDone!")
