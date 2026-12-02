"""Demo runner: processes all sample emails through the lead assignment flow."""
from __future__ import annotations
import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def main() -> int:
    from engine.runner import load_flow, run_flow
    from engine.context import Context
    from integrations.mock_http import MockHTTPSession, reset_state
    from integrations.mock_telegram import MockTelegram
    from integrations.db import create_connection, fetch_assignments
    import integrations.mock_email as mock_email

    flow_path = Path(__file__).parent / "flows" / "lead_assignment.json"
    flow = load_flow(flow_path)
    db = create_connection(":memory:")
    telegram = MockTelegram()
    n_emails = len(list((Path(__file__).parent / "data" / "sample_emails").glob("*.txt")))

    print("=" * 60)
    print("Lead Automation System - Demo Run")
    print(f"Processing {n_emails} sample email(s)")
    print("=" * 60)

    reset_state()
    mock_email.reset()

    results = []
    for i in range(n_emails):
        session = MockHTTPSession()
        ctx = Context(http_session=session, db_conn=db)
        ctx.notifier = telegram  # type: ignore[attr-defined]

        logger.info("--- Email %d/%d ---", i + 1, n_emails)
        outcome = run_flow(flow, ctx)
        manager = ctx.get_var("assigned_manager") or "(none)"
        tier = ctx.get_var("billing_tier") or "?"
        company = ctx.get_var("company_name") or "?"
        crm = ctx.get_var("crm_status") or "?"
        results.append({"email": i + 1, "outcome": outcome, "company": company,
                        "manager": manager, "tier": tier, "crm": crm})

    print("\n" + "=" * 60)
    print("RESULTS SUMMARY")
    print("=" * 60)
    for r in results:
        status_icon = "OK" if r["outcome"] == "success" else "FAIL"
        print(f"  [{status_icon}] Email #{r['email']}: {r['company']}")
        print(f"      Manager : {r['manager']}")
        print(f"      Tier    : {r['tier']}   CRM: {r['crm']}")

    print("\nAssignments recorded in database:")
    for row in fetch_assignments(db):
        print(f"  [{row['id']}] {row['company_name']} -> {row['assigned_manager']} "
              f"(tier={row['billing_tier']}, crm={row['crm_status']})")

    successes = sum(1 for r in results if r["outcome"] == "success")
    print(f"\n{successes}/{len(results)} leads processed successfully.")
    return 0 if successes == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
