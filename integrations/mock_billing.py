"""Mock billing system keyed by tax ID."""
from __future__ import annotations
import json

_DB: dict[str, dict] = {
    "12-3456789": {"tier": "gold", "balance": 15000, "overdue": False},
    "98-7654321": {"tier": "silver", "balance": 4200, "overdue": False},
    "55-1234567": {"tier": "bronze", "balance": 300, "overdue": True},
}


def lookup(tax_id: str) -> dict | None:
    return _DB.get(tax_id.strip())


def lookup_json(tax_id: str) -> str:
    record = lookup(tax_id)
    if record:
        return json.dumps(record)
    return json.dumps({"error": "not found"})
