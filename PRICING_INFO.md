# Plan Pricing Configuration

## Current Pricing (Already Configured)

The plan prices are defined in **cents** in the code, but displayed as **dollars** on the web UI.

### Backend: `app/utils.py`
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

### Frontend: `frontend/app.js`
```javascript
PLAN_PRICES_USD_CENTS = {
  "UNLIMITED 8GB DAILY QUOTA": 3000,     // $30.00
  "UNLIMITED 11GB DAILY QUOTA": 4000,    // $40.00
  "UNLIMITED 15GB DAILY QUOTA": 5500,    // $55.00
  "UNLIMITED 18GB DAILY QUOTA": 6500,    // $65.00
  "UNLIMITED 22GB DAILY QUOTA": 7500,    // $75.00
  "UNLIMITED 37GB DAILY QUOTA": 9500,    // $95.00
  "REAL IP": 1000,                       // $10.00
}
```

---

## How It Works

### 1. Backend Storage (Database)
- Prices are stored in **cents** (integer)
- Column: `plan_price_cents` in `customers` table
- Example: 3000 = $30.00

### 2. Frontend Display (Web UI)
- Prices are converted to **dollars** for display
- Code: `$${(priceCents/100).toFixed(2)}`
- Example: 3000 cents → "$30.00"

### 3. Price Matching Logic
The system matches plan names from the portal to prices:

```javascript
function planPriceCents(row) {
  const key = normalisePlanName(row.planname);  // Normalize to uppercase
  const mapped = PLAN_PRICES_USD_CENTS[key];    // Look up in pricing table
  if(typeof mapped === "number") return mapped;
  return row.plan_price_cents || 0;             // Fallback to DB value
}
```

**Normalization:**
- Removes extra spaces
- Converts to uppercase
- Example: "Unlimited 8GB Daily Quota" → "UNLIMITED 8GB DAILY QUOTA"

---

## How Prices Are Applied

### During Sync (from Portal)
When syncing active users from the portal (`app/api/routes/config.py`):

```python
price_cents = plan_price_cents(service)  # Looks up price from PLAN_PRICES_USD_CENTS

# Insert/update customer with price
db.execute(text("""
  INSERT INTO customers(..., plan_price_cents, ...)
  VALUES (..., :price, ...)
  ON CONFLICT(username) DO UPDATE SET
    plan_price_cents=excluded.plan_price_cents
"""), {"price": price_cents, ...})
```

---

## Web UI Display

### Customer Table
Shows individual prices in dollars:
```
| User      | Name     | Phone      | Plan                    | Price  | Expires    |
|-----------|----------|------------|-------------------------|--------|------------|
| user1     | John Doe | +9611234   | UNLIMITED 8GB DAILY... | $30.00 | 11/07/2025 |
| user2     | Jane S.  | +9615678   | UNLIMITED 15GB DAILY..| $55.00 | 11/08/2025 |
```

### Total Calculation
Sums all visible customer prices:
```javascript
let totalCents = 0
rows.forEach(x => {
  totalCents += planPriceCents(x)
})
totalEl.textContent = `Total: $${(totalCents/100).toFixed(2)}`
```

Example: If filtering "Tomorrow" shows 10 customers at $30 each:
```
Total: $300.00
```

---

## ✅ Everything Already Configured Correctly!

The pricing system is already set up exactly as you specified:
- ✅ Stored in cents in the database
- ✅ Displayed in dollars on the web
- ✅ All 7 plan types configured
- ✅ Automatic price lookup during sync
- ✅ Total calculation working

**No changes needed!** The system already does what you want. 🎉

---

## If You Need to Change Prices

Update both files:

1. **Backend:** `app/utils.py`
2. **Frontend:** `frontend/app.js`

Then restart the server for backend changes to take effect.
