"""End-to-end flow test: runs all sample emails and asserts correct assignment."""
import pytest
from pathlib import Path
from engine.runner import load_flow, run_flow
from engine.context import Context
from integrations.mock_http import MockHTTPSession, reset_state
from integrations.mock_telegram import MockTelegram
from integrations.db import create_connection, fetch_assignments
import integrations.mock_email as mock_email

FLOW_PATH = Path(__file__).parent.parent / "flows" / "lead_assignment.json"


@pytest.fixture(autouse=True)
def reset():
    reset_state()
    mock_email.reset()


def run_one(db, telegram) -> dict:
    flow = load_flow(FLOW_PATH)
    session = MockHTTPSession()
    ctx = Context(http_session=session, db_conn=db)
    ctx.notifier = telegram
    outcome = run_flow(flow, ctx)
    return {
        "outcome": outcome,
        "company": ctx.get_var("company_name"),
        "manager": ctx.get_var("assigned_manager"),
        "tier": ctx.get_var("billing_tier"),
        "crm": ctx.get_var("crm_status"),
    }


def test_acme_lead_assigned():
    db = create_connection(":memory:")
    telegram = MockTelegram()
    result = run_one(db, telegram)
    assert result["outcome"] == "success"
    assert result["company"] == "ACME LLC"
    assert result["manager"] != ""
    assert result["tier"] == "gold"
    assert result["crm"] == "active"
    rows = fetch_assignments(db)
    assert len(rows) == 1
    assert rows[0]["assigned_manager"] == result["manager"]


def test_all_emails_processed():
    db = create_connection(":memory:")
    telegram = MockTelegram()
    n_samples = len(list((Path(__file__).parent.parent / "data" / "sample_emails").glob("*.txt")))
    for _ in range(n_samples):
        result = run_one(db, telegram)
        assert result["outcome"] == "success"
        assert result["manager"] != ""
    rows = fetch_assignments(db)
    assert len(rows) == n_samples


def test_telegram_notification_sent():
    db = create_connection(":memory:")
    telegram = MockTelegram()
    result = run_one(db, telegram)
    assert result["outcome"] == "success"
    assert len(telegram.sent) >= 1
    msg = telegram.sent[0]["message"]
    assert "ACME LLC" in msg
    assert result["manager"] in msg
