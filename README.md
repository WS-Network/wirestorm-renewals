# Wirestorm Renewals Automation

Automate customer renewals and outreach using data scraped/queried from the provider's ISP portal and WhatsApp Cloud API.

## Features

- Daily sync of active users and expiry dates from ISP portal
- Scheduled WhatsApp template messages (due soon, due today, overdue)
- Payment tracking with partial/full payments
- One-click operations: Renew, Block/Unblock, Mark Paid
- Web UI for manual operations

## Setup

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local dev)

### Environment Variables

Copy `.env.example` to `.env` and fill in your values:

- `PORTAL_BASE`: ISP portal URL
- `PORTAL_USER` / `PORTAL_PASS`: Login credentials
- `WA_TOKEN` / `WA_PHONE_NUMBER_ID`: WhatsApp API credentials
- `DATABASE_URL`: PostgreSQL URL (or leave empty for SQLite)

## How to Run

### Option A: Docker (Recommended)

```bash
cp .env.example .env   # fill values
docker-compose up --build
# API: http://localhost:8000/docs
# Frontend: http://localhost:8000/frontend/index.html
```

### Option B: Local

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r app/requirements.txt
cp .env.example .env  # fill values
python scripts/init_db.py
uvicorn app.main:app --reload --port 8000
# Run daily job manually:
python scripts/run_daily.py
```

### Schedule Daily Job

- **Linux cron**: `0 8 * * * cd /path/wirestorm-renewals && /usr/bin/python3 scripts/run_daily.py >> daily.log 2>&1`
- **Windows Task Scheduler**: Program: `python`, Args: `scripts\run_daily.py`, Start in: project folder.

## API Endpoints

- `GET /customers` - List customers
- `GET /customers/{username}/ledger` - Customer ledger
- `POST /portal/block/{username}` - Block user
- `POST /portal/unblock/{username}` - Unblock user
- `POST /portal/renew/{username}` - Renew user
- `POST /payments/mark` - Mark payment
- `POST /messages/send-today` - Send scheduled messages

## TODO

- Confirm renew endpoint from HAR
- Add Wish Money webhook/recon support
- Enhance UI with ledger view and unpaid months display