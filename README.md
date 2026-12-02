# Lead Automation System — Case Study

Production automation system that ingests incoming sales leads, enriches them from several
external systems, and automatically assigns each lead to the right manager. Built as a
multi-module, data-driven engine and run in production.

> This repository is a **sanitized case study** — it documents the architecture and the
> engineering work. It intentionally contains **no client data, no real endpoints, no
> credentials, and no proprietary source**.

## Problem

Sales leads arrived by email in free-form text. A human had to read each one, look the
company up across a CRM and a billing platform, decide the responsible manager by
availability and workload, update several systems, and notify the team — slow and error-prone.

## Solution

A headless automation pipeline that does the whole flow end-to-end, unattended:

```
Incoming email (IMAP)
      │  parse (regex) → extract company id / tax id / links
      ▼
Enrichment  ──►  CRM lookup (company, contacts, phones, emails)
      │          Billing lookup (client, orders, tariffs, partners)
      ▼
Decision engine  ──►  pick manager (round-robin + availability + workload)
      │
      ▼
Write-back  ──►  update CRM (owner, company fields, tasks)
      │          update billing (stage transition)
      │          update database (assignment record)
      ▼
Notify  ──►  team chat + Telegram
```

## Architecture

- **Data-driven state machine** — the flow is ~780 discrete steps across **4 linked modules**
  (a main orchestrator + 3 reusable sub-flows invoked with parameter passing in/out).
- **Explicit success/error transitions** on every step, with retries, pauses/back-off, and
  fallback branches for API rate limits and missing data.
- **Sub-flows** are isolated and composable (booking, company creation, client-info), each
  with its own variable scope and a clean input/output contract.
- A global error handler reports failures to a chat channel and halts safely.

## Integrations

| System        | Usage                                                        |
|---------------|-------------------------------------------------------------|
| Email (IMAP)  | Read inbox, parse lead text                                  |
| CRM (webhooks)| Companies, contacts, tasks, messaging, user lookup          |
| Billing API   | Clients, prospective sales, tariffs, partners, stage changes|
| Database      | Parameterized `UPDATE` of assignment records                |
| Google Sheets | Active-manager roster & logs                                |
| Telegram      | Operational alerts / error notifications                    |

## Engineering highlights

- Reliable parsing of messy real-world text with regular expressions.
- Idempotent write-backs and defensive handling of partial/missing data.
- Custom logic snippets in **C#**, **SQL** (parameterized) and **JavaScript** inside the engine.
- Rate-limit awareness (detect limit responses + back-off).
- Config/secrets kept out of the flow (externalized) — none are published here.

## Tech

`Automation / RPA` · `REST APIs & Webhooks` · `C#` · `SQL` · `JavaScript` · `IMAP` ·
`State-machine design` · `Integrations`

## Other work

- **Peresmenka** — fleet / TMS management web app (Next.js + TypeScript, CI/CD): see my other repositories.
- Portfolio: https://portfolio.astrotms.com

---

© Mirzo Klychev
