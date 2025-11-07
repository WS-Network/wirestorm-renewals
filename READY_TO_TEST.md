# 🎯 READY TO TEST - Credentials Configured

**Date:** 2025-11-06  
**Status:** Credentials saved, ready to test sync

---

## ✅ What I Did

1. **Updated `.env` file** with your credentials:
   - Username: `joekyro`
   - Password: `joe@brave`
   - Portal: `https://185.100.219.67`

2. **Created test scripts:**
   - `test_sync_now.py` - Automated test with your credentials
   - `run_sync_test.bat` - Easy Windows batch file to run the test

---

## 🚀 HOW TO RUN THE TEST

### **Option 1: Double-click the batch file (Easiest)**

Simply double-click this file:
```
C:\Users\Admin\krypton-automation\wirestorm-renewals\run_sync_test.bat
```

It will:
1. Activate the virtual environment
2. Run the sync test
3. Show you the results

---

### **Option 2: Command line**

Open Command Prompt and run:

```cmd
cd C:\Users\Admin\krypton-automation\wirestorm-renewals
.venv\Scripts\activate
python test_sync_now.py
```

---

## 📊 What the Test Does

The test script will:

1. ✅ **Test portal login** with username `joekyro`
2. ✅ **Fetch active users** from the portal
3. ✅ **Show sample users** (first 5)
4. ✅ **Sync to database** (creates Customer, Subscription, Invoice records)
5. ✅ **Verify database** (count records and show samples)
6. ✅ **Save config** to database (so web UI buttons work automatically)

---

## 🎯 Expected Output

If everything works, you should see:

```
======================================================================
🧪 SYNC TEST with credentials
======================================================================

Portal: https://185.100.219.67
User: joekyro
Pass: *********

1️⃣  Testing portal login...
   ✅ Login successful!

2️⃣  Fetching active users from portal...
   ✅ Fetched 150 active users from portal

   Showing first 5 users:
   1. user001 - John Doe
      Phone: +9611234567, Plan: UNLIMITED 8GB, Expires: 2025-12-01
   ...

3️⃣  Syncing to database...
   ✅ Synced 150 users to database

4️⃣  Verifying database contents...
   📊 Database Statistics:
      Customers: 150
      Subscriptions: 150
      Invoices: 150

5️⃣  Saving portal config to database...
   ✅ Created new portal config
      Now web UI buttons will work automatically!

======================================================================
✅ TEST COMPLETE!
======================================================================
```

---

## 🚨 Possible Issues & Solutions

### ❌ "Login failed"
**Cause:** Wrong credentials, network issue, or captcha  
**Fix:** 
- Verify you can log in manually at https://185.100.219.67/radiusnew/
- Check if captcha appears (if yes, solve it in browser first)
- Verify network connectivity: `ping 185.100.219.67`

### ❌ "No active users found"
**Cause:** No users with "Active" status in portal  
**Fix:** Check portal manually to see if users exist

### ❌ "Database sync failed"
**Cause:** Database issue or import error  
**Fix:** Make sure you ran `python scripts/init_db.py` first

### ❌ "Module not found"
**Cause:** Virtual environment not activated or dependencies missing  
**Fix:** 
```cmd
.venv\Scripts\activate
pip install -r app\requirements.txt
```

---

## ✅ After Successful Test

Once the test completes successfully, you can:

### **1. Start the Web Server**

```cmd
python scripts\run_project.py
```

### **2. Open the Web UI**

Navigate to: `http://localhost:8000/frontend/`

### **3. Use the Buttons**

Both buttons will now work:
- ✅ **"Save & Sync Active"** - Use this if you change credentials
- ✅ **"Fetch Active Users"** - Use this for regular syncs (already configured)

The customers table should show all the synced users!

---

## 📝 Quick Commands Reference

```cmd
# Run the test
run_sync_test.bat

# OR manually:
cd C:\Users\Admin\krypton-automation\wirestorm-renewals
.venv\Scripts\activate
python test_sync_now.py

# Check database contents
python check_db.py

# Start web server
python scripts\run_project.py

# Run daily sync (can be scheduled)
python scripts\run_daily.py
```

---

## 🔄 For Daily Automation

To run the sync automatically every day:

### **Windows Task Scheduler:**

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Daily at 9:00 AM
4. Action: Start a program
   - Program: `C:\Users\Admin\krypton-automation\wirestorm-renewals\.venv\Scripts\python.exe`
   - Arguments: `scripts\run_daily.py`
   - Start in: `C:\Users\Admin\krypton-automation\wirestorm-renewals`

---

## 🎯 Summary

**Everything is now configured!**

Just run the test:
1. Double-click `run_sync_test.bat`
2. Watch it sync users to the database
3. Start the web server
4. Open the UI and see your users

**The credentials are saved in:**
- ✅ `.env` file (for command-line scripts)
- ✅ Database (for web UI buttons) - will be saved by test script

---

**Ready to go! 🚀**
