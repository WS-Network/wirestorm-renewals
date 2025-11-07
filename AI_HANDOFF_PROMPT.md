# AI Handoff Prompt - Wirestorm Renewals Project

## Context
This is a FastAPI-based ISP customer renewal management system that syncs data from an ISP portal, manages customer subscriptions, and automates WhatsApp renewal notifications.

## Project Structure
```
wirestorm-renewals/
├── app/
│   ├── api/routes/
│   │   ├── config.py       # Portal configuration & sync logic
│   │   ├── customers.py    # Customer listing & filtering
│   │   ├── portal.py       # Portal actions (block/unblock/renew)
│   │   └── sync_ops.py     # Manual sync operations
│   ├── isp/
│   │   └── client.py       # ISP portal client
│   ├── services/
│   │   ├── scheduler.py    # Message scheduling
│   │   ├── sync.py         # Daily sync service
│   │   └── sender.py       # WhatsApp message sender
│   ├── models.py           # SQLAlchemy models
│   ├── utils.py            # Utilities (pricing, phone formatting)
│   └── config.py           # Settings
├── frontend/
│   ├── index.html          # Web UI
│   └── app.js              # Frontend JavaScript
├── scripts/
│   └── run_project.py      # Server startup script
└── wirestorm.sqlite        # SQLite database

Environment: Windows 10, Python 3.x, Git Bash
```

## Recent Changes Made (Nov 6-7, 2025)

### 1. Fixed Renew Action Parameter Bug
**File:** `app/api/routes/portal.py` line 59
**Issue:** Missing `username` parameter in renew function call
**Fix:**
```python
# Before:
r = _renew(sess, base, uid)

# After:
r = _renew(sess, base, uid, username)
```

### 2. Fixed Scheduler Date Type Error
**File:** `app/services/scheduler.py` lines 12-16
**Issue:** SQLite returns dates as strings, causing TypeError when subtracting timedelta
**Fix:**
```python
from datetime import datetime  # Added

for username, exp in subs:
    # Convert string to date if needed
    if isinstance(exp, str):
        exp = datetime.strptime(exp, "%Y-%m-%d").date()
```

### 3. Fixed Sync Not Saving Data to Database
**File:** `app/api/routes/config.py` line 210
**Issue:** Missing `db.commit()` after inserting records
**Fix:** Added `db.commit()` after each page of results

### 4. Fixed Plan Name Field Priority (All Prices Showing $20)
**File:** `app/api/routes/config.py` line 174
**Issue:** Portal uses `pmname` field for plan names, but code checked other fields first
**Fix:**
```python
# Before:
service = _strip_html(str(row.get("Service") or row.get("planname") or row.get("account_type") or ""))

# After:
service = _strip_html(str(row.get("pmname") or row.get("planname") or row.get("Service") or row.get("account_type") or ""))

# Also added userfname fallback:
fullname = _strip_html(str(row.get("fullname") or row.get("Name") or row.get("userfname") or ""))
```

### 5. Increased Page Size (Only 53 Users Showing Instead of 308)
**File:** `app/api/routes/config.py` line 119
**Issue:** Small page size limiting results
**Fix:**
```python
# Before:
page_size = 500

# After:
page_size = 10000  # Fetch all users in one request
```

### 6. Added Bulk Selection and Renew Features
**Files:** `frontend/index.html` and `frontend/app.js`
**Changes:**
- Added row numbering (#1, #2, #3...)
- Added checkboxes in each row for selection
- Added "Select All" / "Deselect All" buttons
- Added "Renew Selected" button (green) for bulk operations
- Added user count display ("Users: 308")

**New Functions in app.js:**
```javascript
function toggleAll(checkbox)      // Toggle all checkboxes
function selectAll()              // Select all users
function deselectAll()            // Deselect all users
async function bulkRenew()        // Renew selected users
```

**New HTML elements:**
```html
<!-- Checkbox column in header -->
<th><input type='checkbox' id='selectAllCheck' onchange='toggleAll(this)'></th>

<!-- Checkbox in each row -->
<td><input type="checkbox" class="user-check" data-username="${x.username}"></td>

<!-- Bulk action buttons -->
<button onclick="selectAll()">Select All</button>
<button onclick="deselectAll()">Deselect All</button>
<button onclick="bulkRenew()" style="background:#28a745;color:white;">Renew Selected</button>

<!-- User count display -->
<div id="count_value" style="font-weight:bold;">Users: 0</div>
```

### 7. Updated .env with Credentials
**File:** `.env`
```
PORTAL_USER=joekyro
PORTAL_PASS=joe@brave
PORTAL_BASE=https://185.100.219.67
```

## Current Issue: User Can't See Changes

**Problem:** User reports not seeing the new tickboxes and other UI changes despite code being updated.

**Likely Causes:**
1. Server not fully stopped and restarted
2. Browser cache showing old version
3. Python process still running on port 8000

**Created Helper Scripts:**
- `stop_server.sh` - Stop the server
- `start_server.sh` - Start the server
- `restart_server.sh` - Restart the server
- Similar `.bat` versions for Windows

## Plan Pricing (Already Configured)
```python
PLAN_PRICES_USD_CENTS = {
    "UNLIMITED 8GB DAILY QUOTA": 3000,    # $30.00
    "UNLIMITED 11GB DAILY QUOTA": 4000,   # $40.00
    "UNLIMITED 15GB DAILY QUOTA": 5500,   # $55.00
    "UNLIMITED 18GB DAILY QUOTA": 6500,   # $65.00
    "UNLIMITED 22GB DAILY QUOTA": 7500,   # $75.00
    "UNLIMITED 37GB DAILY QUOTA": 9500,   # $95.00
    "REAL IP": 1000,                      # $10.00
}
```
- Stored in cents in database
- Displayed as dollars on frontend (cents/100)

## How to Start/Stop Server

**Start:**
```bash
bash start_server.sh
# Server runs on http://127.0.0.1:8000
# Frontend at http://localhost:8000/frontend/
```

**Stop:**
```bash
# Method 1: Ctrl+C in terminal
# Method 2: 
bash stop_server.sh
# Method 3 (force):
taskkill //F //IM python.exe
```

**Restart:**
```bash
bash restart_server.sh
```

## Testing the Fixes

1. **Stop server completely**
2. **Start fresh:** `bash start_server.sh`
3. **Open browser:** http://localhost:8000/frontend/
4. **Hard refresh:** Ctrl+Shift+R or Ctrl+F5
5. **Re-sync data:** Click "Fetch Active Users (manual)"
6. **Expected results:**
   - All 308 users displayed (not just 53)
   - Plan names filled (not blank)
   - Prices vary ($30, $40, $55, etc., not all $20)
   - Row numbers visible (#1, #2, #3...)
   - Checkboxes in second column
   - "Select All" / "Deselect All" / "Renew Selected" buttons visible
   - User count shows "Users: 308"

## Next Steps for AI Assistant

1. **Verify the server is stopped:**
   - Check if Python process is running
   - Check if port 8000 is in use
   - Force kill if needed

2. **Verify files were updated:**
   - Check `frontend/app.js` for `bulkRenew()` function
   - Check `frontend/index.html` for checkbox elements
   - Check `app/api/routes/config.py` for `pmname` priority

3. **Clear browser cache:**
   - Guide user to hard refresh (Ctrl+Shift+R)
   - Or clear browser cache completely
   - Or try different browser

4. **If still not working:**
   - Check browser console for JavaScript errors (F12)
   - Verify files are being served (check timestamps)
   - Try direct file inspection to confirm changes

## Important Files to Check

**Frontend:**
- `frontend/app.js` - Should have `bulkRenew()` function starting around line 119
- `frontend/index.html` - Should have checkboxes and bulk action buttons

**Backend:**
- `app/api/routes/config.py` line 119 - Should have `page_size = 10000`
- `app/api/routes/config.py` line 174 - Should check `pmname` first
- `app/api/routes/config.py` line 210 - Should have `db.commit()`
- `app/services/scheduler.py` line 12 - Should have date conversion

## Documentation Created
- `BUGS_FIXED.md` - Scheduler and sync fixes
- `BUGS_FIXED_PRICING_USERS.md` - Pricing and user display fixes
- `BUG_FIX_RENEW.md` - Renew parameter fix
- `PRICING_INFO.md` - Plan pricing configuration
- `SERVER_CONTROL.md` - Server control commands
- `READY_TO_TEST.md` - Testing instructions
- `TROUBLESHOOTING.md` - Troubleshooting guide

## Commands Summary

```bash
# Stop server
taskkill //F //IM python.exe

# Start server
bash start_server.sh

# Check if files updated
cat frontend/app.js | grep "bulkRenew"
cat frontend/index.html | grep "selectAllCheck"

# Re-sync data
# (Use web UI: http://localhost:8000/frontend/)
# Click "Fetch Active Users (manual)"
```

## User's Last Known State
- Server was running but user couldn't see changes
- User tried restarting but changes still not visible
- Looking for checkboxes, row numbers, and bulk renew button
- Expected 308 users but previously only saw 53
- All prices were showing $20 instead of correct plan prices

## Goal
Help user properly restart the server and see all the UI changes including:
- Row numbering
- Checkboxes for bulk selection
- "Select All" / "Deselect All" / "Renew Selected" buttons
- Correct plan pricing
- All 308 users displayed
