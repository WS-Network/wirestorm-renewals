import sys
from pathlib import Path

# Ensure the project root (parent of this file) is importable whether we're
# running inside Docker (/app) or directly from the repo checkout.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# Retain /app for compatibility with the Docker container layout where the
# application code is mounted at /app.
sys.path.insert(0, '/app')

from app.db import engine, Base
from app import models  # noqa: F401
from sqlalchemy import text

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    
    # Add missing columns to existing tables
    with engine.connect() as conn:
        # Add account_type and user_id_numeric to customers if they don't exist
        try:
            conn.execute(text("ALTER TABLE customers ADD COLUMN IF NOT EXISTS account_type VARCHAR"))
            conn.execute(text("ALTER TABLE customers ADD COLUMN IF NOT EXISTS user_id_numeric INTEGER"))
            conn.commit()
            print("Added missing columns to customers table")
        except Exception as e:
            print(f"Columns might already exist or error: {e}")
    
    print("DB ready.")