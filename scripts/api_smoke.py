import os
from pathlib import Path
from typing import Any, Dict

import urllib3
from dotenv import load_dotenv
from fastapi.testclient import TestClient

from app.main import app

# Ensure .env is loaded when running standalone
root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")

client = TestClient(app)

TestSpec = Dict[str, Any]

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

tests: list[TestSpec] = [
    {
        "name": "list_customers",
        "method": "GET",
        "path": "/customers",
        "expect": 200,
        "description": "Fetch all customers (empty list is fine on new DB)",
    },
    {
        "name": "get_config",
        "method": "GET",
        "path": "/config",
        "expect": 200,
        "description": "Retrieve active portal configuration (should be blanks on fresh setup)",
    },
    {
        "name": "sync_active_users",
        "method": "POST",
        "path": "/sync/active-users",
        "expect": [400, 401],
        "description": "Attempt daily sync without stored portal credentials",
        "classify": "needs-config",
    },
    {
        "name": "renew_placeholder",
        "method": "POST",
        "path": "/portal/renew/kyrillos_najibyoussef",
        "expect": 401,
        "description": "Simulate renew call with placeholder credentials (should fail login)",
        "classify": "needs-valid-portal",
        "expect_exception": "RuntimeError",
    },
    {
        "name": "mark_payment_invalid",
        "method": "POST",
        "path": "/payments/mark",
        "json": {"username": "demo", "amount_cents": 0},
        "expect": 400,
        "description": "Validation check: amount must be > 0",
    },
]

results: list[dict[str, Any]] = []
for spec in tests:
    try:
        response = client.request(
            spec["method"], spec["path"], json=spec.get("json"), params=spec.get("params")
        )
        status = response.status_code
        expected = spec.get("expect", 200)
        if isinstance(expected, (list, tuple, set)):
            ok = status in expected
        else:
            ok = status == expected
        classification = spec.get("classify")
        if not classification:
            classification = "ok" if ok else "needs-investigation"
        results.append(
            {
                "name": spec["name"],
                "method": spec["method"],
                "path": spec["path"],
                "status": status,
                "expected": expected,
                "match": ok,
                "class": classification,
                "description": spec.get("description"),
                "body": response.json()
                if response.headers.get("content-type", "").startswith("application/json")
                else response.text,
            }
        )
    except Exception as exc:  # pylint: disable=broad-except
        expected_exc = spec.get("expect_exception")
        exc_name = type(exc).__name__
        match = False
        if expected_exc:
            if isinstance(expected_exc, str):
                match = expected_exc == exc_name
            else:
                match = isinstance(exc, expected_exc)
        classification = spec.get("classify") or ("ok" if match else "needs-investigation")
        results.append(
            {
                "name": spec["name"],
                "method": spec["method"],
                "path": spec["path"],
                "status": None,
                "expected": spec.get("expect"),
                "match": match,
                "class": classification,
                "description": spec.get("description"),
                "error": f"{exc_name}: {exc}",
            }
        )

print("API smoke results:\n")
for item in results:
    marker = {
        "ok": "✅",
        "needs-config": "⚙️",
        "needs-valid-portal": "🔒",
        "needs-investigation": "❗",
    }.get(item["class"], "•")
    print(f"{marker} {item['method']} {item['path']} -> {item['status']} (expected {item['expected']})")
    print(f"   note: {item['description']}")
    if not item["match"]:
        if "body" in item:
            print(f"   body: {item['body']}")
        if "error" in item:
            print(f"   error: {item['error']}")
    print()