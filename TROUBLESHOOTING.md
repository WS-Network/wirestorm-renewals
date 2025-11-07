# 🔍 Troubleshooting: Why Is My Database Empty?

**Date:** 2025-11-06  
**Issue:** Database is empty even though web UI buttons exist

---

## ✅ Good News

The code **IS properly implemented**. Both buttons are connected to working backend endpoints:
- ✅ "Save & Sync Active" → `POST /config/save`
- ✅ "Fetch Active Users" → `POST /sync/active-users`

---

## ❌ Why Database Is Empty

The database is empty because **the sync hasn't run successfully yet**. Here are the possible reasons:

### 1. **Credentials Not Configured** (Most Likely)
- `.env` file still has placeholders: `your_login`, `your_password`
- Web UI form was never filled out
- **Fix:** Enter real credentials (see solutions below)

### 2. **Portal Login Failed**
- Wrong username/password
- Network connectivity issue
- Portal requires captcha
- **Fix:** Verify credentials can log in via browser first

### 3. **Web Server Not Started**
- Buttons can't be clicked if server isn't running
- **Fix:** Run `python scripts/run_project.py`

### 4. **Error Occurred But Not Noticed**
- JavaScript alert was dismissed
- Browser console has error
- **Fix:** Check browser console (F12) for errors

---

## 🔧 SOLUTION 1: Test Sync Manually (Recommended)

This will help diagnose the exact issue:

```bash
# 1. Activate virtual environment
cd C:\Users\Admin\krypton-automation\wirestorm-renewals
.venv\Scripts\activate

# 2. Run the test script
python test_sync_manual.py

# It will prompt you for:
# - Portal URL (default: https://185.100.219.67)
# - Username (your actual username)
# - Password (your actual password)

# The script will:
# - Test login
# - Fetch users
# - Sync to database
# - Show you exactly what's happening
```

**This script will tell you exactly where it fails!**

---

## 🔧 SOLUTION 2: Use Web UI (If Server Is Running)

### Step 1: Start the Server

```bash
cd C:\Users\Admin\krypton-automation\wirestorm-renewals
.venv\Scripts\activate
python scripts\run_project.py
```

### Step 2: Open Browser

Go to: `http://localhost:8000/frontend/`

### Step 3: Fill Portal Settings

In the "Portal Settings" section:
- **Portal URL:** `185.100.219.67` (or `https://185.100.219.67`)
- **Username:** Your actual ISP portal username
- **Password:** Your actual ISP portal password

### Step 4: Click "Save & Sync Active"

This will:
1. Save credentials to database
2. Test login
3. Fetch all active users
4. Sync to database
5. Show alert with number of users synced

### Step 5: Check Results

- If successful: Alert shows "Active users synced: X"
- If failed: Alert shows error message
- **Also check browser console (F12) for detailed errors**

---

## 🔧 SOLUTION 3: Update .env and Use Command Line

### Step 1: Edit .env File

Open `.env` and replace placeholders:

```bash
# Before:
PORTAL_USER=your_login
PORTAL_PASS=your_password

# After:
PORTAL_USER=your_actual_username
PORTAL_PASS=your_actual_password
```

### Step 2: Run Daily Script

```bash
.venv\Scripts\activate
python scripts\run_daily.py
```

This will sync using credentials from `.env`.

---

## 🔍 Debugging Checklist

If sync still fails, check these:

### 1. **Verify Credentials Work**
- Open browser
- Go to `https://185.100.219.67/radiusnew/`
- Try logging in manually
- If captcha appears → that's why automation fails!

### 2. **Check Network Connectivity**
```bash
ping 185.100.219.67
```

### 3. **Check Server Logs**
When running `python scripts/run_project.py`, watch the console output for errors.

### 4. **Check Browser Console**
- Open browser Dev Tools (F12)
- Go to Console tab
- Click the sync button
- Look for red error messages

### 5. **Verify Database File Exists**
```bash
dir C:\Users\Admin\krypton-automation\wirestorm-renewals\wirestorm.sqlite
```

---

## 📊 Expected Behavior When Working

### Successful Sync Flow:

```
1. Click "Save & Sync Active" button
   ↓
2. JavaScript sends POST to /config/save
   ↓
3. Backend logs in to portal
   ↓
4. Backend fetches active users (DataTable AJAX)
   ↓
5. Backend syncs to database:
   - Creates/updates Customer records
   - Creates Subscription records
   - Creates Invoice records
   ↓
6. Returns count: {"status": "ok", "active_users_synced": 150}
   ↓
7. JavaScript shows alert: "Saved. Active users synced: 150"
   ↓
8. Customer table refreshes and shows users
```

### What You Should See:

- ✅ Alert: "Saved. Active users synced: X"
- ✅ Customer table populated with users
- ✅ Can search/filter users
- ✅ Database file size increases

---

## 🚨 Common Error Messages & Fixes

### "Portal login failed"
**Cause:** Wrong credentials or network issue  
**Fix:** Verify username/password, check network

### "Empty body from portal"
**Cause:** Portal returned no data (captcha, redirect, or no users)  
**Fix:** Log in via browser first to clear captcha

### "No portal config saved"
**Cause:** Tried "Fetch Active Users" before saving config  
**Fix:** Use "Save & Sync Active" first

### "Active-users response not JSON"
**Cause:** Portal returned HTML instead of JSON (captcha or error page)  
**Fix:** Check portal manually, may need to solve captcha

---

## 📝 Quick Diagnostic Commands

```bash
# Check if database exists
dir wirestorm.sqlite

# Check database size (should be > 0 bytes if populated)
python check_db.py

# Test sync manually
python test_sync_manual.py

# Run full diagnostic
python diagnose_sync.py

# Start server with verbose logging
python scripts\run_project.py --verbose --log-level debug
```

---

## ✅ Success Indicators

You'll know it's working when:

1. ✅ Alert says "Active users synced: X" (where X > 0)
2. ✅ Customer table shows users
3. ✅ `wirestorm.sqlite` file size > 100KB
4. ✅ `python check_db.py` shows customers
5. ✅ No errors in browser console
6. ✅ No errors in server logs

---

## 🆘 Still Not Working?

Run this diagnostic and share the output:

```bash
.venv\Scripts\activate
python test_sync_manual.py > sync_test_output.txt 2>&1
```

The output will show exactly where it fails:
- Login test
- Fetch test  
- Database sync test
- Verification test

---

**Remember:** The code is correct. The issue is either:
1. Missing/wrong credentials
2. Portal connectivity issue
3. Captcha blocking automation
4. Server not started

Use `test_sync_manual.py` to find out which one! 🎯
