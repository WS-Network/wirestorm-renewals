# WireStorm Renewals - Complete Project Roadmap

**Last Updated**: 2025-11-06
**Current Phase**: Phase 3-4 (Database Integration & WhatsApp Automation)
**Overall Progress**: ~55% Complete

---

## 🎯 **High-Level Objective**

Create a complete automation platform that:

1. ✅ Connects to ISP provider's internal dashboard (which lacks public APIs)
2. ✅ Extracts and manages **user data** (active users, expiry dates, account types)
3. 🔄 Automates **notifications and renewals** through **WhatsApp Cloud API**
4. 🔄 Provides a **simplified dashboard** for admins to view, manage, and recharge accounts
5. ⏳ Tracks payments, renewals, and unpaid balances automatically

**Legend**: ✅ Complete | 🔄 In Progress | ⏳ Not Started

---

## ✅ **Phase 1 — Project Foundation** (100% Complete)

### Status: **COMPLETE** ✅

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 1.1 | Create monorepo structure | ✅ | `/app`, `/scripts`, `/frontend` directories exist |
| 1.2 | Initialize FastAPI backend | ✅ | REST API + Swagger docs at `/docs` |
| 1.3 | Add Docker + docker-compose | ✅ | `Dockerfile` and `docker-compose.yml` configured |
| 1.4 | Setup SQLite → PostgreSQL | ✅ | SQLAlchemy ORM with Alembic migrations |
| 1.5 | Define `.env` structure | ✅ | All required variables defined in `.env.example` |
| 1.6 | Add logging and `.env` loader | ✅ | `app/config.py` with pydantic settings |

**Recent Fixes**:
- ✅ Added missing dependencies to `requirements.txt` (pandas, openpyxl, beautifulsoup4, lxml)
- ✅ Created comprehensive `SETUP.md` documentation

---

## ✅ **Phase 2 — Portal API Simulation** (85% Complete)

### Status: **MOSTLY COMPLETE** ✅

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 2.1 | Build `portal.client` | ✅ | **Sophisticated implementation** in `app/isp/client.py` |
| 2.2 | Parse HTML table/JSON | ✅ | Full DataTable AJAX payload with 30 columns |
| 2.3 | Extract fields | ✅ | username, fullname, phone (E.164), expiry, status, plan, userId, price |
| 2.4 | Add periodic fetch | 🔄 | Manual sync works; needs CRON/scheduler integration |
| 2.5 | Add error handling | 🔄 | Basic error handling; needs captcha handling |
| 2.6 | Store portal config | ✅ | `PortalConfig` table with credentials storage |

**Key Endpoints Implemented**:
- ✅ Login: `/radiusnew/checklogin.php` + `/radiusnew/login.php`
- ✅ List Users: `/radiusnew/admingetresellerusers.php` (DataTable AJAX)
- ✅ Block: `/radiusnew/resellerUsers.php?blockUser=1&userId=X`
- ✅ Unblock: `/radiusnew/resellerUsers.php?unblockUser=1&userId=X`
- ✅ Expire: `/radiusnew/resellerUsers.php?expireUserNow=1&userId=X`
- ⏳ Renew: `/radiusnew/resellerUsers.php?renewUserNow=1&userId=X` (needs HAR capture verification)

**Recent Fixes**:
- ✅ Refactored `scripts/export_active_to_excel.py` to use sophisticated client
- ✅ Fixed `app/services/sync.py` to use `fetch_active_portal_rows()` instead of old endpoint
- ✅ Now fetches ALL active users with proper DataTable payload

**Next Steps**:
- ⏳ Implement scheduled daily sync (CRON job)
- ⏳ Add captcha bypass or notification
- ⏳ Verify renew endpoint works correctly

---

## ✅ **Phase 3 — Database & Data Model Design** (90% Complete)

### Status: **MOSTLY COMPLETE** ✅

### Entities Implemented

1. ✅ **PortalConfig** — stores login URL and credentials
2. ✅ **Customer** — holds all user info
3. ✅ **Subscription** — tracks expiry dates and renewals
4. ✅ **Invoice** — links to customer and subscription (amount, status)
5. ✅ **Payment** — logs incoming payments (online/manual)
6. ✅ **MessageLog** — logs WhatsApp messages and responses
7. ✅ **PortalAction** — logs API calls to portal (block/unblock/renew)

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 3.1 | Create all SQLAlchemy models | ✅ | All 7 models defined in `app/models.py` |
| 3.2 | Add CRUD API endpoints | ✅ | `/customers`, `/payments`, `/portal/actions` |
| 3.3 | Implement `/config/save` | ✅ | Saves credentials and auto-syncs users |
| 3.4 | Add data integrity checks | 🔄 | Basic checks; needs duplicate prevention |
| 3.5 | Add audit logging | 🔄 | PortalAction logs exist; needs comprehensive audit trail |

**API Endpoints Available**:
- ✅ `POST /config/save` - Save portal credentials & sync
- ✅ `POST /sync/active-users` - Manual sync from portal
- ✅ `GET /customers` - List customers with search
- ✅ `GET /portal/{action}/{username}` - Portal operations
- ✅ `POST /payments/mark` - Mark payment received
- ✅ `POST /messages/send-today` - Send scheduled messages

**Next Steps**:
- ⏳ Add duplicate invoice prevention
- ⏳ Implement comprehensive audit logging middleware
- ⏳ Add database indexes for performance

---

## 🔄 **Phase 4 — WhatsApp Automation Integration** (50% Complete)

### Status: **IN PROGRESS** 🔄

### Flows Planned

1. **3-Day Reminder** → "Your plan expires in 3 days. Renew now?"
   - Buttons: "Yes, Recharge", "No Thanks"
2. **Renewal Day** → "Your plan expires today."
   - Buttons: "Pay Online", "I Paid"
3. **Overdue Reminder** → "Your plan is expired. Pay to restore service."

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 4.1 | Setup Meta Business App | ✅ | Token and phone number ID configured |
| 4.2 | Build `/messages/send-template` | ✅ | Generic POST endpoint implemented |
| 4.3 | Register webhook endpoint | ⏳ | `/webhook/whatsapp` exists but needs verification |
| 4.4 | Map responses | ⏳ | "Renew" → `portal.renew()`, "I Paid" → mark payment |
| 4.5 | Schedule WhatsApp sends | ⏳ | Daily job at 9 AM to send due/overdue messages |
| 4.6 | Log message delivery | 🔄 | MessageLog model exists; needs delivery status tracking |

**Implemented Features**:
- ✅ Interactive button messages (`wa_send_interactive_buttons()`)
- ✅ Text messages (`wa_send_text()`)
- ✅ Test mode (sends to test number +96178807416)
- 🔄 Webhook receiver (skeleton exists)

**Next Steps**:
- ⏳ Complete webhook verification with Meta
- ⏳ Implement button response handling
- ⏳ Create message templates in Meta Business Manager
- ⏳ Add scheduled message sending (CRON job)
- ⏳ Track delivery status and read receipts

---

## ⏳ **Phase 5 — Payment & Recharge Logic** (30% Complete)

### Status: **PARTIALLY STARTED** ⏳

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 5.1 | Integrate payment webhook | ⏳ | Placeholder exists; needs Wish Money integration |
| 5.2 | Match payment → user | ⏳ | Lookup by username or phone number |
| 5.3 | Apply payment | ⏳ | Update outstanding invoices, mark paid months |
| 5.4 | Partial payments logic | ⏳ | Convert remaining balance into fractional months |
| 5.5 | Trigger portal renew | ⏳ | When paid in full, call `portal.renew(userId)` |
| 5.6 | Update counters | ⏳ | Unpaid months counter, total due amount |

**Existing Infrastructure**:
- ✅ Payment model exists
- ✅ Invoice model with status tracking
- ✅ Manual payment marking endpoint (`/payments/mark`)

**Next Steps**:
- ⏳ Integrate Wish Money payment gateway
- ⏳ Build payment reconciliation engine
- ⏳ Add automatic renewal trigger on full payment
- ⏳ Calculate unpaid months and balances
- ⏳ Handle partial payments and credit tracking

---

## 🔄 **Phase 6 — Web Dashboard (Frontend)** (60% Complete)

### Status: **IN PROGRESS** 🔄

### Pages Implemented

1. ✅ **Portal Settings** — URL + credentials form
2. ✅ **Customers** — searchable table with expiry, balance
3. 🔄 **Payments** — manual entry (needs webhook log view)
4. 🔄 **Messages** — logs exist (needs template test area)
5. ✅ **Actions** — block/unblock/renew buttons per user

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 6.1 | Serve static frontend | ✅ | `/frontend` served via FastAPI |
| 6.2 | Implement API calls | ✅ | Axios/Fetch for `/config`, `/sync`, `/customers` |
| 6.3 | Add data tables | 🔄 | Basic table; needs sorting/filtering |
| 6.4 | Add "Sync Now" button | ✅ | Calls `/sync/active-users` |
| 6.5 | Add "Mark Paid" / "Renew" | 🔄 | Portal actions implemented; needs UI polish |
| 6.6 | Display unpaid months | ⏳ | Auto-calculated field not yet shown |
| 6.7 | WhatsApp message preview | ⏳ | Load template + variables |

**Files**:
- `frontend/index.html` - Main UI
- `frontend/app.js` - Frontend JavaScript

**Next Steps**:
- ⏳ Add advanced table sorting and filtering
- ⏳ Display unpaid months and total due
- ⏳ Add WhatsApp template preview
- ⏳ Improve UI/UX with modern framework (React/Vue)
- ⏳ Add charts and analytics dashboard

---

## ⏳ **Phase 7 — Scheduling & Background Jobs** (10% Complete)

### Status: **NOT STARTED** ⏳

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 7.1 | Daily sync job | ⏳ | Cron or Celery: fetch active users every 24h |
| 7.2 | Message scheduler | ⏳ | Send reminders based on expiry date |
| 7.3 | Payment reconciliation | ⏳ | Match CSVs nightly to update balances |
| 7.4 | Auto-renew checker | ⏳ | When payments received, trigger renewals |

**Existing Infrastructure**:
- 🔄 `scripts/run_daily.py` exists (skeleton)
- 🔄 `scripts/run_project.py` can launch services

**Next Steps**:
- ⏳ Set up Celery worker + Redis
- ⏳ Define scheduled tasks (daily sync, message sending, payment reconciliation)
- ⏳ Add task monitoring and failure alerts
- ⏳ Implement retry logic for failed tasks

---

## ⏳ **Phase 8 — Security, Logging & Monitoring** (20% Complete)

### Status: **PARTIALLY STARTED** ⏳

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 8.1 | Secure .env secrets | ⏳ | Move to Docker secrets or encrypted storage |
| 8.2 | Password hashing | ⏳ | Hash portal password before DB save |
| 8.3 | Request/response logs | ⏳ | Middleware to log all API traffic |
| 8.4 | Error alerting | ⏳ | Slack/Telegram webhook for failed jobs |
| 8.5 | Health endpoint | ⏳ | `/healthz` for uptime checks |

**Existing**:
- 🔄 Basic logging in place
- 🔄 `.env` file for secrets (needs encryption)

**Next Steps**:
- ⏳ Implement API authentication/authorization
- ⏳ Add comprehensive request logging middleware
- ⏳ Set up error monitoring (Sentry or similar)
- ⏳ Create health check endpoint
- ⏳ Implement rate limiting

---

## ⏳ **Phase 9 — Deployment & Demo** (0% Complete)

### Status: **NOT STARTED** ⏳

### Demo Flow (Planned)

1. System logs in to ISP portal and fetches all active users
2. Stores them in database + shows in dashboard
3. Three days before expiry → sends WhatsApp message
4. User clicks "Renew" → Wish Money payment simulation
5. Webhook receives payment → renews account in portal
6. Dashboard updates payment history and status

| Step | Task | Status | Notes |
|------|------|--------|-------|
| 9.1 | Deploy to VPS | ⏳ | Dockerized backend + nginx reverse proxy |
| 9.2 | Configure domain + SSL | ⏳ | e.g., `renewals.wirestorm.com` |
| 9.3 | Populate demo data | ⏳ | Load dummy users and fake payments |
| 9.4 | Record walkthrough video | ⏳ | 3-5 min screen capture for demo |

**Next Steps**:
- ⏳ Choose hosting provider (DigitalOcean, AWS, etc.)
- ⏳ Set up CI/CD pipeline
- ⏳ Configure production environment
- ⏳ Set up monitoring and backups

---

## 📊 **Overall Progress Summary**

| Phase | Category | Completion | Priority |
|-------|----------|------------|----------|
| 1 | Project Foundation | 100% ✅ | - |
| 2 | Portal API Simulation | 85% ✅ | Medium |
| 3 | Database & Data Model | 90% ✅ | Low |
| 4 | WhatsApp Automation | 50% 🔄 | **HIGH** |
| 5 | Payment & Recharge | 30% ⏳ | **HIGH** |
| 6 | Web Dashboard | 60% 🔄 | Medium |
| 7 | Scheduling & Jobs | 10% ⏳ | **HIGH** |
| 8 | Security & Monitoring | 20% ⏳ | Medium |
| 9 | Deployment & Demo | 0% ⏳ | Future |

**Overall Project Completion**: ~55%

---

## 🎯 **Next 3 Priority Milestones**

### Milestone 1: **Stable Data Sync Pipeline** (Week 1-2)

**Goal**: Reliable, automated data synchronization from ISP portal

- [x] ✅ Fix missing dependencies (pandas, openpyxl)
- [x] ✅ Refactor export script to use sophisticated client
- [x] ✅ Update sync service to fetch ALL active users
- [ ] ⏳ Add CRON job for daily automatic sync
- [ ] ⏳ Verify all data fields are correctly stored
- [ ] ⏳ Add error handling for portal timeouts
- [ ] ⏳ Test with large datasets (1000+ users)

**Success Criteria**: System automatically syncs users daily without manual intervention.

---

### Milestone 2: **WhatsApp Cloud Webhook Integration** (Week 3-4)

**Goal**: Complete two-way WhatsApp communication

- [ ] ⏳ Deploy `/webhook/whatsapp` endpoint publicly
- [ ] ⏳ Configure Meta webhook verification
- [ ] ⏳ Create approved message templates in Meta Business Manager
- [ ] ⏳ Implement button response handlers ("Renew", "I Paid")
- [ ] ⏳ Map "Renew" button → trigger `portal.renew(userId)`
- [ ] ⏳ Map "I Paid" button → mark invoice as paid
- [ ] ⏳ Test end-to-end message flow

**Success Criteria**: Users can click WhatsApp buttons and system responds automatically.

---

### Milestone 3: **Payment + Auto-Renew Automation** (Week 5-6)

**Goal**: Complete payment-to-renewal automation loop

- [ ] ⏳ Integrate Wish Money payment webhook (or mock API)
- [ ] ⏳ Build payment matching engine (username/phone lookup)
- [ ] ⏳ On full payment → trigger `portal.renew(userId)`
- [ ] ⏳ On partial payment → update unpaid months counter
- [ ] ⏳ Calculate and display outstanding balance in dashboard
- [ ] ⏳ Send WhatsApp confirmation after successful renewal
- [ ] ⏳ Add payment reconciliation report

**Success Criteria**: Payment received → user renewed in portal → confirmation sent automatically.

---

## 🚀 **Demo Flow (Target)**

Once Milestones 1-3 are complete:

```
┌─────────────────────┐
│  Daily Sync (9 AM)  │
│  Fetch Active Users │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Check Expiry      │
│   Dates (-3 days)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Send WhatsApp      │
│  "Renew in 3 days?" │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  User Clicks        │
│  "Yes, Recharge"    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Wish Money Payment │
│  Page (or Manual)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Webhook Receives   │
│  Payment Event      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Match Payment →    │
│  Customer Record    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Call Portal API:   │
│  renew(userId)      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Update Dashboard   │
│  Send Confirmation  │
└─────────────────────┘
```

---

## 📝 **Recent Accomplishments (2025-11-06)**

### Fixed Terminal Errors ✅

1. **Added missing dependencies** to `app/requirements.txt`:
   - pandas
   - openpyxl
   - beautifulsoup4
   - lxml

2. **Refactored `scripts/export_active_to_excel.py`**:
   - Now uses sophisticated client from `app/isp/client.py`
   - Proper error handling and user feedback
   - Exports to timestamped Excel files

3. **Updated `app/services/sync.py`**:
   - Replaced old `get_expiring_users.php` endpoint
   - Now uses `fetch_active_portal_rows()` with full DataTable payload
   - Syncs ALL active users, not just near-expiry

4. **Created `SETUP.md`**:
   - Complete installation and configuration guide
   - Troubleshooting section
   - Development tips

### What You Need to Do Now

1. **Install dependencies**:
   ```bash
   .venv\Scripts\activate
   pip install -r app\requirements.txt
   ```

2. **Update `.env` with actual credentials**:
   ```bash
   PORTAL_USER=your_real_username
   PORTAL_PASS=your_real_password
   WA_TOKEN=your_whatsapp_token
   ```

3. **Test the export script**:
   ```bash
   python scripts\export_active_to_excel.py
   ```

---

## 🎓 **Key Learnings**

1. **ISP Portal Uses DataTables**: The portal expects complete AJAX payload with all 30 column definitions
2. **Phone Number Normalization**: E.164 format (+961XXXXXXXX) required for WhatsApp
3. **Two-Step Login**: checklogin.php → login.php → resellerUsers.php
4. **Sophisticated Client Works**: `app/isp/client.py` is production-ready and robust

---

## 🔗 **Important Files**

- **Core Logic**: [app/isp/client.py](app/isp/client.py) - ISP portal client (DO NOT MODIFY - WORKING)
- **Database Models**: [app/models.py](app/models.py)
- **API Routes**: [app/api/routes/](app/api/routes/)
- **Frontend**: [frontend/index.html](frontend/index.html)
- **Export Script**: [scripts/export_active_to_excel.py](scripts/export_active_to_excel.py)
- **Setup Guide**: [SETUP.md](SETUP.md)
- **Environment**: [.env](.env) (configure this!)

---

**Ready for Next Phase**: WhatsApp Webhook Integration → Payment Automation → Scheduled Jobs
