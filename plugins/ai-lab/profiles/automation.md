---
name: automation
unit_of_work: process step
max_files: 6
size_guide: "one process step with one trigger, its failure handling and its dry-run mode"
ux: false
executor_roles: [automation-engineer, test-engineer]
verification_types: [dry-run, integration-test, unit-test, run-log]
---

# Profile: automation

Automated business processes and operations, including e-commerce shops run end to end (listing generation, pricing, fulfillment, customer messages).

## Discovery prompts
- Which process steps run today, by whom, how often, and how long each takes?
- Which steps must stay human-approved (pricing changes, refunds, customer replies)?
- Which platforms and APIs (Etsy, Shopify, printers, email)? Do they allow this automation in their terms?
- What happens when a step fails at 3 a.m.? Who is told, and how?
- What volume (orders/listings/messages per day) now and at target?
- What is the cost of a wrong action (wrong price, wrong shipment, wrong message)?

## NFR & compliance checklist
- Platform terms: API usage limits, automation and AI-content rules, prohibited practices (e.g. Etsy API Terms of Use, House Rules, AI-generated content disclosure).
- Rate limits and quota handling; backoff and retry with idempotency keys.
- Human-in-the-loop points for irreversible or customer-facing actions.
- Personal data of customers (GDPR): what is stored, where, how long.
- Secrets and OAuth token storage and refresh.
- Alerting on failure; daily run report; kill switch.
- Operating cost: API fees, LLM tokens per run, hosting.

## Design sections
Process flow (steps, triggers, schedules) · External accounts and API limits · Idempotency and retries · Human approval points · Observability and kill switch · Data stored.

## DoD additions
- Step is idempotent (re-run produces no duplicate side effect) — proven by a test or dry-run.
- Dry-run mode exists and was executed; run log attached to evidence.
- Failure path tested: alert fires, no partial side effect left.
- Platform-terms constraints touched by the step are referenced (NFR ID).

## Known pitfalls
- Automations that message customers without a human check during the first weeks.
- Retry loops that create duplicate listings or double refunds.
- Hitting undocumented per-shop rate limits during bulk operations.
