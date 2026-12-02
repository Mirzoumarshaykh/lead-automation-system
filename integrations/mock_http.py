"""Mock HTTP session that routes calls to in-process mock services."""
from __future__ import annotations
import json
from urllib.parse import urlparse, parse_qs

from integrations import mock_crm, mock_billing, mock_email


class MockResponse:
    def __init__(self, status_code: int, text: str) -> None:
        self.status_code = status_code
        self.text = text

    def json(self) -> dict:
        return json.loads(self.text)


_rr_index = 0

_MANAGERS = [
    {"manager_name": "Alice Smith", "manager_email": "alice@example.com", "available": True, "handles": ["gold", "silver"]},
    {"manager_name": "Bob Jones", "manager_email": "bob@example.com", "available": True, "handles": ["silver", "bronze", "unknown"]},
    {"manager_name": "Carol White", "manager_email": "carol@example.com", "available": True, "handles": ["gold", "bronze", "unknown"]},
]


def _available_managers() -> list[dict]:
    return [m for m in _MANAGERS if m["available"]]


class MockHTTPSession:
    """Routes mock URLs to in-process handlers."""

    def get(self, url: str, **kwargs) -> MockResponse:
        parsed = urlparse(url)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/email/next":
            text = mock_email.next_email()
            if text:
                return MockResponse(200, text)
            return MockResponse(404, "")

        if path == "/crm/lookup":
            company = qs.get("company", [""])[0]
            resp = mock_crm.lookup_json(company)
            if '"error"' in resp:
                return MockResponse(404, resp)
            return MockResponse(200, resp)

        if path == "/billing/lookup":
            tax_id = qs.get("tax_id", [""])[0]
            resp = mock_billing.lookup_json(tax_id)
            if '"error"' in resp:
                return MockResponse(404, resp)
            return MockResponse(200, resp)

        if path == "/roster/available":
            managers = _available_managers()
            return MockResponse(200, json.dumps({"managers": [m["manager_name"] for m in managers]}))

        if path == "/roster/rr_index":
            return MockResponse(200, json.dumps({"index": str(_rr_index)}))

        if path == "/roster/pick":
            idx = int(qs.get("index", ["0"])[0])
            tier = qs.get("billing_tier", ["unknown"])[0]
            available = _available_managers()
            tier_managers = [m for m in available if tier in m["handles"]]
            pool = tier_managers if tier_managers else available
            if not pool:
                return MockResponse(404, json.dumps({"error": "no managers"}))
            picked = pool[idx % len(pool)]
            return MockResponse(200, json.dumps(picked))

        return MockResponse(404, json.dumps({"error": "unknown route", "path": path}))

    def post(self, url: str, data: str = "", **kwargs) -> MockResponse:
        global _rr_index
        parsed = urlparse(url)
        if parsed.path == "/roster/rr_advance":
            _rr_index += 1
            return MockResponse(200, json.dumps({"index": _rr_index}))
        return MockResponse(404, "{}")


def reset_state() -> None:
    global _rr_index
    _rr_index = 0
    mock_email.reset()
