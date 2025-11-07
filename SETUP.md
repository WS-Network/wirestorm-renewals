# WireStorm Renewals - Setup Guide

This guide will help you set up and run the WireStorm Renewals automation system.

## Prerequisites

- Python 3.11 or 3.13
- Access to ISP portal (credentials required)
- WhatsApp Business API credentials (for messaging features)

## Quick Start

### 1. Install Dependencies

First, activate your virtual environment and install all required packages:

```bash
# Windows
cd c:\Users\Admin\krypton-automation\wirestorm-renewals
.venv\Scripts\activate
python -m pip install -r app\requirements.txt

# Linux/Mac
cd /path/to/wirestorm-renewals
source .venv/bin/activate
pip install -r app/requirements.txt
```

**Important**: Always activate the virtual environment before running any scripts!

### 2. Configure Environment Variables

Copy the example environment file and edit it with your actual credentials:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Edit `.env` and replace placeholder values with your actual credentials:

```bash
# Portal Configuration (REQUIRED)
PORTAL_BASE=https://185.100.219.67
PORTAL_USER=your_actual_username    # ← Replace this!
PORTAL_PASS=your_actual_password    # ← Replace this!

# WhatsApp Provider (twilio for testing, meta for production)
WA_PROVIDER=twilio

# Twilio WhatsApp API (for sandbox testing)
TWILIO_ACCOUNT_SID=your_twilio_account_sid      # ← Get from Twilio Console
TWILIO_AUTH_TOKEN=your_twilio_auth_token        # ← Get from Twilio Console
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886      # ← Twilio sandbox number

# Meta WhatsApp API (for production)
WA_TOKEN=your_whatsapp_business_token           # ← Get from Meta Business
WA_PHONE_NUMBER_ID=your_phone_number_id         # ← Get from Meta Business

# Webhook verification token
WA_WEBHOOK_VERIFY_TOKEN=wirestorm_webhook_token_2025

# Database (default: SQLite)
DATABASE_URL=sqlite:///./wirestorm.sqlite

# Timezone
TZ=Asia/Beirut

# Phone number formatting
DEFAULT_COUNTRY_CODE=+961
```

**Security Note**: Never commit your `.env` file to version control! It contains sensitive credentials.

### 2a. WhatsApp Setup (Twilio Sandbox for Testing)

For testing WhatsApp functionality without waiting for Meta Business approval:

1. **Sign up for Twilio** at https://www.twilio.com/console

2. **Access WhatsApp Sandbox**:
   - Go to Messaging → Try it out → Send a WhatsApp message
   - Follow instructions to connect your phone:
     - Send "join [your-sandbox-name]" to the Twilio sandbox number
     - You'll receive a confirmation message

3. **Get Your Credentials**:
   - Account SID: Found on Twilio Console Dashboard
   - Auth Token: Click "Show" on Dashboard
   - Sandbox Number: Usually `whatsapp:+14155238886`

4. **Update `.env`**:
   ```bash
   WA_PROVIDER=twilio
   TWILIO_ACCOUNT_SID=AC...your_sid_here
   TWILIO_AUTH_TOKEN=your_token_here
   TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
   ```

5. **Setup Webhook** (for receiving messages):
   - Install ngrok: https://ngrok.com/download
   - Run: `ngrok http 8000`
   - Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
   - In Twilio Console → WhatsApp Sandbox Settings:
     - Set "When a message comes in" to: `https://abc123.ngrok.io/webhook/whatsapp`
     - Method: POST
   - Save settings

6. **Test Your Setup**:
   - Start your server: `python scripts/run_project.py`
   - Send a WhatsApp message to the sandbox number
   - Check server logs to verify webhook received the message
   - Try sending: "renew" or "paid" to test automated responses

### 2b. WhatsApp Setup (Meta for Production)

For production use with your own WhatsApp Business number:

1. **Create Meta Business Account** at https://business.facebook.com

2. **Setup WhatsApp Business API**:
   - Go to Meta Business Suite
   - Add WhatsApp to your business
   - Get verified (required for production)

3. **Create Message Templates**:
   - Templates must be pre-approved by Meta
   - Create templates in Meta Business Manager
   - Wait for approval (usually 24-48 hours)

4. **Get Credentials**:
   - Access Token: From Meta Business → WhatsApp → API Setup
   - Phone Number ID: From WhatsApp Business Account

5. **Update `.env`**:
   ```bash
   WA_PROVIDER=meta
   WA_TOKEN=EAAxxxxxxx...
   WA_PHONE_NUMBER_ID=123456789
   ```

6. **Configure Webhook**:
   - Must use publicly accessible HTTPS URL (not ngrok in prod)
   - Set webhook URL in Meta Business → WhatsApp → Configuration
   - Use verification token from `.env`: `WA_WEBHOOK_VERIFY_TOKEN`

### 3. Initialize Database

```bash
python scripts/init_db.py
```

This creates the SQLite database and all required tables.

## Running the Application

### Option A: Web UI (Recommended)

Start the FastAPI web application:

```bash
# Activate venv first!
.venv\Scripts\activate

# Start the server
python scripts/run_project.py
```

Then open your browser to: http://localhost:8000/frontend/

The web UI allows you to:
- Configure portal credentials (no need to edit .env)
- Sync active users from the portal
- View and search customers
- Send WhatsApp messages
- Track payments
- Execute portal operations (block/unblock/expire/renew users)

### Option B: Command-Line Scripts

#### Export Active Users to Excel

```bash
# Make sure PORTAL_USER and PORTAL_PASS are set in .env
python scripts/export_active_to_excel.py
```

This will create an Excel file named `active_users_YYYYMMDD_HHMMSS.xlsx` in the current directory.

#### Run Daily Automation

```bash
python scripts/run_daily.py
```

This syncs active users from the portal to your local database.

## Project Structure

```
wirestorm-renewals/
├── app/
│   ├── api/routes/         # API endpoints
│   │   ├── config.py       # Portal configuration & sync
│   │   ├── customers.py    # Customer management
│   │   ├── messages.py     # WhatsApp messaging
│   │   ├── payments.py     # Payment tracking
│   │   └── portal.py       # Portal operations
│   ├── isp/
│   │   └── client.py       # ISP portal client (CORE LOGIC)
│   ├── services/
│   │   ├── scheduler.py    # Message scheduling
│   │   ├── sender.py       # WhatsApp sender
│   │   └── sync.py         # Portal sync service
│   ├── config.py           # Settings loader
│   ├── db.py               # Database setup
│   ├── main.py             # FastAPI app entry point
│   ├── models.py           # Database models
│   ├── schemas.py          # Pydantic schemas
│   └── requirements.txt    # Python dependencies
├── scripts/
│   ├── export_active_to_excel.py  # Standalone Excel export
│   ├── init_db.py                 # Database initialization
│   ├── run_daily.py               # Daily automation
│   └── run_project.py             # Main project launcher
├── frontend/
│   ├── index.html          # Web UI
│   └── app.js              # Frontend JavaScript
├── .env                    # Your credentials (DO NOT COMMIT!)
├── .env.example            # Template for .env
├── docker-compose.yml      # Docker orchestration
└── Dockerfile              # Docker image definition
```

## Troubleshooting

### Error: `ModuleNotFoundError: No module named 'pandas'`

**Cause**: Dependencies not installed in virtual environment.

**Fix**:
```bash
.venv\Scripts\activate
pip install -r app\requirements.txt
```

### Error: `RuntimeError: login failed`

**Cause**: Invalid credentials in `.env` file (still using placeholders).

**Fix**: Edit `.env` and set actual `PORTAL_USER` and `PORTAL_PASS` values.

### Error: `Server did not return JSON data`

**Cause**: Portal endpoint changed or authentication failed.

**Fix**:
1. Verify credentials are correct
2. Check that `PORTAL_BASE` URL is accessible
3. Try logging in manually through the web portal to confirm credentials work

### Script runs but no data exported

**Cause**: No active users found, or filtering too strict.

**Fix**: Check the portal manually to confirm there are active users with status "Active".

### SSL Certificate Warnings

**Expected behavior**: The code uses `verify=False` for development because the portal IP has a TLS certificate mismatch. This is intentional for internal networks.

**Production**: Update `app/isp/client.py` to properly verify SSL certificates.

## How It Works

### ISP Portal Client (`app/isp/client.py`)

This is the **core component** that handles all communication with the ISP portal:

1. **Authentication**: Uses two-step login via `checklogin.php` and `login.php`
2. **Data Fetching**: Sends proper DataTable AJAX requests to `admingetresellerusers.php` with all 30 column definitions
3. **Parsing**: Strips HTML tags, normalizes phone numbers to E.164 format, extracts user IDs and prices
4. **Pagination**: Automatically fetches all pages of data (default: 10,000 records per page)

The sophisticated implementation mimics the exact browser behavior captured from HAR analysis.

### Export Script (`scripts/export_active_to_excel.py`)

- **Refactored** to use the sophisticated client from `app/isp/client.py`
- Exports all active users to timestamped Excel files
- Includes: username, fullname, phone, plan, expiry, status, user_id, price

### Sync Service (`app/services/sync.py`)

- **Updated** to use `fetch_active_portal_rows()` instead of the old `get_expiring_users.php` endpoint
- Syncs ALL active users to local database
- Creates/updates Customer, Subscription, and Invoice records
- Runs automatically via `run_daily.py` or through the web UI

## Development Tips

### Using the Virtual Environment

**Always** activate the virtual environment before running any Python scripts:

```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

You'll see `(.venv)` in your command prompt when activated.

### Installing New Dependencies

If you add new Python packages:

```bash
# Install in venv
.venv\Scripts\activate
pip install package_name

# Update requirements.txt
pip freeze > app\requirements.txt
```

### Testing the ISP Client

```python
from app.isp.client import session_login_with, fetch_active_portal_rows

# Login
sess = session_login_with(
    "https://185.100.219.67",
    "your_username",
    "your_password"
)

# Fetch active users
rows = fetch_active_portal_rows(sess, "https://185.100.219.67")
print(f"Found {len(rows)} active users")
```

## Docker Deployment (Optional)

For production deployment:

```bash
docker-compose up -d
```

This will:
- Build the application container
- Start PostgreSQL database
- Run the FastAPI application on port 8000

**Note**: Update `docker-compose.yml` with your actual environment variables.

## API Endpoints

Once the server is running, visit these endpoints:

- `GET /` - Root redirect
- `GET /frontend/` - Web UI
- `POST /config/save` - Save portal credentials & sync
- `POST /sync/active-users` - Sync active users from portal
- `GET /customers` - List customers (with search)
- `GET /portal/{action}/{username}` - Portal operations (block/unblock/expire/renew)
- `POST /messages/send-today` - Send scheduled messages
- `POST /payments/mark` - Mark payment as received

Full API documentation: http://localhost:8000/docs (when server is running)

## Support

For issues or questions:
1. Check this SETUP.md file
2. Review error messages in the terminal
3. Check the `.env` file has actual credentials (not placeholders)
4. Ensure virtual environment is activated
5. Verify dependencies are installed: `pip list`

## Security Checklist

- [ ] Never commit `.env` file to version control
- [ ] Use strong passwords for portal access
- [ ] Rotate WhatsApp API tokens regularly
- [ ] Enable SSL certificate verification in production
- [ ] Use PostgreSQL instead of SQLite for production
- [ ] Set up proper backup procedures for the database
- [ ] Limit API access with authentication/authorization

---

**Last Updated**: 2025-11-06
**Version**: 1.0
