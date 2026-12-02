"""In-memory mock CRM."""
from __future__ import annotations
import json

_DB: dict[str, dict] = {
    "ACME LLC": {"company_id": "CRM-001", "status": "active", "tier": "gold"},
    "Globex Corporation": {"company_id": "CRM-002", "status": "active", "tier": "silver"},
    "Initech": {"company_id": "CRM-003", "status": "inactive", "tier": "bronze"},
}


def lookup(company_name: str) -> dict | None:
    """Look up a company by name (case-insensitive match)."""
    name_lower = company_name.strip().lower()
    for key, record in _DB.items():
        if key.lower().startswith(name_lower) or name_lower in key.lower():
            return record
    return None


def lookup_json(company_name: str) -> str:
    record = lookup(company_name)
    if record:
        return json.dumps(record)
    return json.dumps({"error": "not found"})
