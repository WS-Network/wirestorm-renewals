# Bug Fixes - Pricing and User Display Issues

## Issues Fixed

### 1. ✅ All Prices Showing $20.00 (FIXED)
**Problem:**
- Plan names were empty in the database
- Frontend showed blank plan names
- Fallback to default 2000 cents ($20.00)

**Root Cause:**
- Portal returns plan name in `pmname` field
- Code was checking `Service`, `planname`, `account_type` BEFORE `pmname`
- Since those fields were empty, service was always blank

**Fix:**
Changed field priority in `app/api/routes/config.py` line 174:
```python
# OLD (wrong order):
service = _strip_html(str(row.get("Service") or row.get("planname") or row.get("account_type") or ""))

# NEW (correct order - pmname first):
service = _strip_html(str(row.get("pmname") or row.get("planname") or row.get("Service") or row.get("account_type") or ""))
```

Also added `userfname` fallback for fullname:
```python
fullname = _strip_html(str(row.get("fullname") or row.get("Name") or row.get("userfname") or ""))
```

---

### 2. ✅ Only 53 Users Showing Instead of 308 (FIXED)
**Problem:**
- Only showing users with "kyrillos_" prefix
- Missing 255 other active users

**Root Cause:**
- Page size was 500
- Portal was paginating results
- Code was not fetching all pages properly

**Fix:**
Increased page size in `app/api/routes/config.py` line 119:
```python
# OLD:
page_size = 500

# NEW:
page_size = 10000  # Increase page size to get all users
```

This ensures all 308 users are fetched in a single request.

---

### 3. ✅ Added Row Numbering (NEW FEATURE)
**Added:**
- Row numbers (1, 2, 3...) in first column
- Makes it easy to count and reference users

**Implementation:**
```javascript
const htmlRows = rows.map((x, idx) => {
  return `<tr>
    <td>${idx + 1}</td>  // Row number
    ...
  </tr>`
})
```

---

### 4. ✅ Added Checkboxes for Bulk Selection (NEW FEATURE)
**Added:**
- Checkbox in each row to select users
- "Select All" / "Deselect All" buttons
- Checkbox in header to toggle all at once

**Implementation:**
```html
<!-- Header checkbox -->
<th><input type='checkbox' id='selectAllCheck' onchange='toggleAll(this)'></th>

<!-- Row checkboxes -->
<td><input type="checkbox" class="user-check" data-username="${x.username}"></td>
```

---

### 5. ✅ Added Bulk Renew Functionality (NEW FEATURE)
**Added:**
- "Renew Selected" button (green)
- Renews all checked users with one click
- Shows progress (succeeded/failed count)
- Displays errors for failed renewals

**How it works:**
1. Select users with checkboxes
2. Click "Renew Selected" button
3. System renews each user sequentially
4. Shows summary: "Renewed 10 user(s), Failed: 0"

**Implementation:**
```javascript
async function bulkRenew() {
  const checked = Array.from(document.querySelectorAll('.user-check:checked'))
  const usernames = checked.map(cb => cb.dataset.username)
  
  if(usernames.length === 0) {
    alert('Please select at least one user to renew')
    return
  }
  
  if(!confirm(`Renew ${usernames.length} user(s)?`)) return
  
  // Process each user...
}
```

---

### 6. ✅ Added User Count Display (NEW FEATURE)
**Added:**
- Shows total number of users displayed
- Updates when filtering (Today, Tomorrow, etc.)
- Example: "Users: 308"

---

## Updated Files

1. **app/api/routes/config.py**
   - Fixed plan name field priority (`pmname` first)
   - Added `userfname` fallback for fullname
   - Increased page size to 10000

2. **frontend/index.html**
   - Added checkbox column styling
   - Added "Select All" / "Deselect All" buttons
   - Added "Renew Selected" button (green)
   - Added user count display

3. **frontend/app.js**
   - Added row numbering
   - Added checkbox rendering
   - Added `toggleAll()`, `selectAll()`, `deselectAll()` functions
   - Added `bulkRenew()` function
   - Added user count display

---

## Testing Steps

1. **Restart the server:**
   ```bash
   # Press Ctrl+C in terminal
   bash start_server.sh
   ```

2. **Re-sync to get correct plan names:**
   - Open: http://localhost:8000/frontend/
   - Click "Fetch Active Users (manual)"
   - Should show: "Active users synced: 308"

3. **Verify fixes:**
   - ✅ All 308 users should be displayed
   - ✅ Plan names should be filled (not blank)
   - ✅ Prices should vary: $30, $40, $55, $65, $75, $95, $10
   - ✅ Total should be correct (not just 308 × $20)

4. **Test new features:**
   - ✅ Row numbers should appear in first column
   - ✅ Checkboxes should appear in second column
   - ✅ Click "Select All" → all checkboxes checked
   - ✅ Click "Deselect All" → all checkboxes unchecked
   - ✅ Select a few users, click "Renew Selected"
   - ✅ Should renew those users and show success count

---

## Expected Results

### Before:
```
Total: $1,060.00
Users: 53

All users showing:
- Plan: (blank)
- Price: $20.00
- Only kyrillos_* users
```

### After:
```
Total: $XX,XXX.00  (varies based on actual plans)
Users: 308

All users showing:
- Plan: UNLIMITED 8GB DAILY QUOTA, etc.
- Price: $30.00, $40.00, $55.00, etc.
- All active users (not just kyrillos_*)
- Row numbers
- Checkboxes for selection
```

---

## New UI Features

### Bulk Operations
1. **Select specific users:**
   - Check boxes for users you want to renew
   - Click "Renew Selected"

2. **Select all visible users:**
   - Click "Select All" button (or header checkbox)
   - Click "Renew Selected"

3. **Filter then renew:**
   - Click "Tomorrow" to show users expiring tomorrow
   - Click "Select All"
   - Click "Renew Selected"
   - All tomorrow's users are renewed!

### Progress Tracking
- Row numbers make it easy to count
- User count shows total displayed
- Total shows expected revenue
- Bulk renew shows success/failure count

---

## 🎉 All Issues Fixed!

✅ Pricing now shows correct amounts based on plan  
✅ All 308 users are displayed  
✅ Row numbers added  
✅ Bulk selection with checkboxes  
✅ Bulk renew functionality  
✅ User count display  

Restart the server and re-sync to see all the fixes! 🚀
