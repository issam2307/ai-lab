---
name: automation
unit_of_work: process step
max_files: 6
size_guide: "one process step with one trigger, its failure handling and its dry-run mode"
ux: false
executor_roles: [automation-engineer]
verifier_role: test-engineer
verification_types: [dry-run, integration-test, unit-test, run-log]
---

# Profile: automation

Automated business processes and operations. Typical: running an online business across sales channels — marketplaces (Etsy, Amazon, Amazon KDP, eBay), own stores (Shopify, WooCommerce), print-on-demand services — for listing or catalog generation, pricing, inventory sync, order fulfillment, customer messages and reporting; also back-office automations (invoicing, email, spreadsheets, CRM).

## Discovery prompts
- Which process steps run today, by whom, how often, and how long each takes?
- Which steps must stay human-approved (publishing, pricing changes, refunds, customer replies)?
- Which channels, platforms and APIs are involved (marketplaces, store platforms, print-on-demand, email, accounting)? Do their terms allow this automation — and does each channel have an API at all, or only manual upload?
- Is the same product or data pushed to several channels? Which one is the source of truth?
- What happens when a step fails at 3 a.m.? Who is told, and how?
- What volume (orders, listings, messages per day) now and at target?
- What is the cost of a wrong action (wrong price, wrong shipment, wrong message, a listing taken down)?

## NFR & compliance checklist
- Platform terms **per channel**: API usage limits, automation rules, prohibited practices, AI-generated content rules and disclosure requirements, listing/content policies (cite each channel's official policy page).
- Rate limits and quota handling; backoff and retry with idempotency keys.
- Human-in-the-loop points for irreversible or customer-facing actions.
- Personal data of customers (GDPR): what is stored, where, how long.
- Secrets and OAuth token storage and refresh.
- Alerting on failure; daily run report; kill switch.
- Multi-channel consistency: source of truth, sync direction, conflict handling.
- Operating cost: channel fees, API fees, LLM tokens per run, hosting.

## Design sections
Process flow (steps, triggers, schedules) · External accounts and API limits per channel · Idempotency and retries · Human approval points · Observability and kill switch · Data stored.

## Executor roles
- `automation-engineer` — every item: process steps, connectors, schedules, dry-run mode, alerting.
- `test-engineer` (verifier, Standard/Full) — after the implementer: runs the dry-run and failure-path checks, adds idempotency and retry tests; never changes production code.

## DoD additions
- Step is idempotent (re-run produces no duplicate side effect) — proven by a test or dry-run.
- Dry-run mode exists and was executed; run log attached to evidence.
- Failure path tested: alert fires, no partial side effect left.
- Platform-terms constraints touched by the step are referenced (NFR ID).

## Known pitfalls
- Automations that message customers or publish without a human check during the first weeks.
- Retry loops that create duplicate listings, orders or refunds.
- Hitting undocumented per-account rate limits during bulk operations.
- Assuming every channel has an API: some only allow manual or file-based upload.
