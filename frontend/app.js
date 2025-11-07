const API = location.origin.replace(/\/$/,'')  // same host through docker
const PLAN_PRICES_USD_CENTS = {
  // Portal format (lowercase)
  "OPEN SPEED 8GB": 3000,
  "OPEN SPEED 11GB": 4000,
  "OPEN SPEED 15GB": 5500,
  "OPEN SPEED 18GB": 6500,
  "OPEN SPEED 22GB": 7500,
  "OPEN SPEED 37GB": 9500,
  "REAL IP": 1000,
  // Legacy format
  "UNLIMITED 8GB DAILY QUOTA": 3000,
  "UNLIMITED 11GB DAILY QUOTA": 4000,
  "UNLIMITED 15GB DAILY QUOTA": 5500,
  "UNLIMITED 18GB DAILY QUOTA": 6500,
  "UNLIMITED 22GB DAILY QUOTA": 7500,
  "UNLIMITED 37GB DAILY QUOTA": 9500,
}
let expiryFilter = "";

async function getJSON(url){ const r = await fetch(url); if(!r.ok) throw new Error(await r.text()); return r.json(); }
async function postJSON(url, body){ const r = await fetch(url, {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify(body||{})}); if(!r.ok) throw new Error(await r.text()); return r.json(); }

function normalisePlanName(name){
  return (name || "").replace(/\s+/g, " ").trim().toUpperCase();
}

function planPriceCents(row){
  const key = normalisePlanName(row.planname);
  const mapped = PLAN_PRICES_USD_CENTS[key];
  if(typeof mapped === "number") return mapped;
  if(typeof row.plan_price_cents === "number") return row.plan_price_cents;
  const parsed = Number(row.plan_price_cents);
  return Number.isFinite(parsed) ? parsed : 0;
}

function updateExpiryButtons(){
  document.querySelectorAll('[data-expiry-filter]').forEach(btn => {
    if (btn.getAttribute('data-expiry-filter') === expiryFilter) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  });
}

function setExpiryFilter(value){
  expiryFilter = value || "";
  updateExpiryButtons();
  load();
}

async function loadConfig(){
  try{
    const j = await getJSON(`${API}/config`);
    document.getElementById("cfg_base").value = j.base_url || "";
    document.getElementById("cfg_user").value = j.username || "";
    // we never autofill password
  }catch(e){ console.warn("loadConfig", e); }
}
loadConfig();

async function saveAndSync(){
  const base = document.getElementById("cfg_base").value.trim().replace(/\/$/,'');
  const user = document.getElementById("cfg_user").value.trim();
  const pass = document.getElementById("cfg_pass").value;
  if(!base || !user || !pass){ alert("Fill base url, username, password"); return; }
  try{
    const j = await postJSON(`${API}/config/save`, {base_url: base, username: user, password: pass});
    alert(`Saved. Active users synced: ${j.active_users_synced}`);
    await load();   // refresh customers table
  }catch(e){ alert(e.message); }
}

async function syncActive(){
  try{
    const j = await postJSON(`${API}/sync/active-users`, {});
    alert(`Active users synced: ${j.active_users_synced}`);
    await load();
  }catch(e){ alert(e.message); }
}

async function load(){
  const q = document.getElementById("q").value.trim()
  const params = new URLSearchParams({ q })
  if(expiryFilter) params.set('expiry', expiryFilter)
  const r = await fetch(`${API}/customers?${params.toString()}`)
  const rows = await r.json()
  const t = document.getElementById("t")
  const totalEl = document.getElementById("total_value")
  const countEl = document.getElementById("count_value")
  let totalCents = 0
  const fmt = iso => {
    if(!iso) return ""
    const parts = iso.split("-")
    if(parts.length !== 3) return iso
    const [y, m, d] = parts.map(Number)
    return new Date(y, (m||1)-1, d||1).toLocaleDateString()
  }
  const htmlRows = rows.map((x, idx) => {
    const priceCents = planPriceCents(x)
    totalCents += priceCents
    return `<tr>
      <td>${idx + 1}</td>
      <td><input type="checkbox" class="user-check" data-username="${x.username}"></td>
      <td>${x.username||""}</td>
      <td>${x.fullname||""}</td>
      <td><span class="badge ${x.available && x.available.toLowerCase() === 'active' ? 'bg-success' : 'bg-secondary'}">${x.available||""}</span></td>
      <td>${x.planname||""}</td>
      <td class="fw-bold">$${(priceCents/100).toFixed(2)}</td>
      <td>${fmt(x.next_expiry)}</td>
      <td>${x.phone_e164||""}</td>
      <td>${x.mobilenumber||""}</td>
      <td>${x.building||""}</td>
      <td>${x.address||""}</td>
      <td>${x.sector||""}</td>
      <td>${x.station||""}</td>
      <td>${x.pcaddress||""}</td>
      <td>${x.cpe_ip||""}</td>
      <td>${x.radioname||""}</td>
      <td>${x.uptime||""}</td>
      <td>${x.speed||""}</td>
      <td>${x.quotadaily||""}</td>
      <td>${x.quotamonthly||""}</td>
      <td>${x.autorefill||""}</td>
      <td>${x.freequotaenabled||""}</td>
      <td>${x.rxccq||""}</td>
      <td>${x.signaltonoise||""}</td>
      <td>${x.signalstrength||""}</td>
      <td>${x.routerosversion||""}</td>
      <td>${x.infup||""}</td>
      <td>${x.dateentered||""}</td>
      <td>${x.lastactivity||""}</td>
      <td>${x.sellingprice||""}</td>
      <td style="max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${x.notes||""}">${x.notes||""}</td>
    </tr>`
  })
  const tbody = t.querySelector('tbody')
  if (tbody) {
    tbody.innerHTML = htmlRows.join("")
  } else {
    const headers = `
      <thead><tr>
        <th>#</th><th><input type='checkbox' id='selectAllCheck' onchange='toggleAll(this)'></th>
        <th>Username</th><th>Full Name</th><th>Status</th><th>Plan</th><th>Price</th><th>Expires</th>
        <th>Phone</th><th>Mobile</th><th>Building</th><th>Address</th><th>Sector</th><th>Station</th>
        <th>PC Address</th><th>CPE IP</th><th>Radio</th><th>Uptime</th><th>Speed</th>
        <th>Daily Quota</th><th>Monthly Quota</th><th>Autorefill</th><th>Free Quota</th>
        <th>RX CCQ</th><th>Signal/Noise</th><th>Signal Strength</th><th>RouterOS</th>
        <th>Inf/Up</th><th>Date Entered</th><th>Last Activity</th><th>Selling Price</th><th>Notes</th>
      </tr></thead>`
    t.innerHTML = headers + "<tbody>" + htmlRows.join("") + "</tbody>"
  }
  if(totalEl) totalEl.textContent = `$${(totalCents/100).toFixed(2)}`
  if(countEl) countEl.textContent = `${rows.length}`
}
load()
updateExpiryButtons()

function toggleAll(checkbox) {
  document.querySelectorAll('.user-check').forEach(cb => cb.checked = checkbox.checked)
}

function selectAll() {
  document.querySelectorAll('.user-check').forEach(cb => cb.checked = true)
  const selectAllCheck = document.getElementById('selectAllCheck')
  if(selectAllCheck) selectAllCheck.checked = true
}

function deselectAll() {
  document.querySelectorAll('.user-check').forEach(cb => cb.checked = false)
  const selectAllCheck = document.getElementById('selectAllCheck')
  if(selectAllCheck) selectAllCheck.checked = false
}

async function bulkRenew() {
  const checked = Array.from(document.querySelectorAll('.user-check:checked'))
  const usernames = checked.map(cb => cb.dataset.username)
  
  if(usernames.length === 0) {
    alert('Please select at least one user to renew')
    return
  }
  
  if(!confirm(`Renew ${usernames.length} user(s)?`)) return
  
  let succeeded = 0
  let failed = 0
  const errors = []
  
  for(const username of usernames) {
    try {
      const r = await fetch(`${API}/portal/renew/${encodeURIComponent(username)}`, {method:"POST"})
      if(r.ok) {
        succeeded++
      } else {
        failed++
        errors.push(`${username}: ${await r.text()}`)
      }
    } catch(e) {
      failed++
      errors.push(`${username}: ${e.message}`)
    }
  }
  
  let msg = `Renewed ${succeeded} user(s)`
  if(failed > 0) {
    msg += `\nFailed: ${failed}`
    if(errors.length > 0 && errors.length <= 5) {
      msg += '\n\n' + errors.join('\n')
    }
  }
  alert(msg)
  await load()
}

async function op(kind){
  const u = document.getElementById("uname").value.trim()
  if(!u) return alert("Enter username"); 
  const r = await fetch(`${API}/portal/${kind}/${encodeURIComponent(u)}`, {method:"POST"})
  alert(await r.text()); load()
}

async function markPaid(){
  const u = document.getElementById("uname").value.trim()
  const amt = parseInt(document.getElementById("amt").value,10)
  const reference = document.getElementById("ref").value.trim()
  if(!u || !(amt>0)) return alert("username + amount_cents required")
  const r = await fetch(`${API}/payments/mark`, {
    method:"POST", headers:{"Content-Type":"application/json"},
    body: JSON.stringify({username:u, amount_cents: amt, reference})
  })
  alert(await r.text())
}

async function sendToday(){
  const r = await fetch(`${API}/messages/send-today`, {method:"POST"})
  alert(await r.text())
}