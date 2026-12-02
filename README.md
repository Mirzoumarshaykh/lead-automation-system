# Lead Automation System — Case Study

A runnable, open-source demo of a production-grade lead-assignment automation pipeline.
Ingests inbound sales emails, enriches them from a CRM and billing system, selects a
manager via round-robin + tier routing, records the assignment, and fires a notification.

> **Sanitized demo** — no client data, no real endpoints, no credentials.
> All integrations are in-process mocks; swap them for real HTTP clients to go live.

---

## Architecture

```
Email (mock)
    │
    ▼
Flow Engine  ──── flows/lead_assignment.json  (data-driven state machine)
    │
    ├─ Regex extraction  (company, tax-ID, contact email)
    ├─ CRM lookup        (mock → integrations/mock_crm.py)
    ├─ Billing lookup    (mock → integrations/mock_billing.py)
    ├─ Manager selection (round-robin + tier routing)
    ├─ SQLite record     (integrations/db.py)
    └─ Notification      (mock Telegram → integrations/mock_telegram.py)
```

### Module map

| Path | Role |
|---|---|
| `engine/context.py` | Per-run mutable state (variables, lists, counters) |
| `engine/macros.py` | `{-Variable.x-}` substitution in action params |
| `engine/expr.py` | Safe condition evaluator for If-actions |
| `engine/actions.py` | Action handler registry (SetValue, Regex, HTTP, DB, …) |
| `engine/runner.py` | Main loop: entry → OnSuccess/OnError transitions |
| `flows/lead_assignment.json` | Flow definition (30+ steps, branching, error paths) |
| `integrations/mock_*.py` | In-process stubs for email, CRM, billing, Telegram |
| `integrations/db.py` | SQLite helper (parametrized queries) |
| `data/sample_emails/` | Synthetic test emails (ACME LLC, Globex, Initech) |
| `config.py` | Env-based config — all defaults are placeholders |

---

## How to run

```bash
# 1. Clone
git clone https://github.com/Mirzoumarshaykh/lead-automation-system.git
cd lead-automation-system

# 2. Create virtualenv
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run demo
python main.py

# 5. Run tests
pytest
```

Expected output:
```
[OK] Email #1: ACME LLC       → Alice Smith  (tier=gold,   crm=active)
[OK] Email #2: Globex Corp    → Bob Jones    (tier=silver, crm=active)
[OK] Email #3: Initech        → Bob Jones    (tier=bronze, crm=inactive)
3/3 leads processed successfully.
```

---

## Flow diagram (simplified)

```
Fetch email
    │
Extract fields (company / tax-ID / contact)
    │
CRM lookup ──(not found)──► mark "new"
    │
Billing lookup ──(not found)──► tier = "unknown"
    │
Fetch available managers
    │
Pick manager (round-robin, filtered by tier)
    │
DB.Insert (SQLite)
    │
Notify (Telegram mock)
    │
Done
```

---

## Stack

- **Python 3.9+** — no external runtime dependencies beyond `pytest` and `python-dotenv`
- **SQLite** — built into Python stdlib
- **Flow engine** — custom data-driven state machine, flow defined in JSON
- **Mocks** — all integrations are pure Python, zero network calls needed to run

---

## Configuration

Copy `.env.example` to `.env` and fill in real values to connect live systems:

```
CRM_BASE_URL=https://your-crm.example.com/api
BILLING_BASE_URL=https://your-billing.example.com/api
TELEGRAM_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id
DB_PATH=leads.db
```
