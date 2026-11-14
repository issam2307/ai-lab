---
id: ADR-0004
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0004: Database-backed jobs and an at-most-once send state machine

## Context
Background work includes daily batch preparation (R-011) and sending approved reminders (R-012). It also covers deletion at the Operator-set date (R-018, R-020, NFR-015), file cleanup (NFR-040) and the bounce pause rules (NFR-023). Since CR-001, read-only switches are manual (ADR-0006). NFR-027 requires each approved reminder to be sent at most once, even after retries or a crash, with retries for up to 24 h and a visible state per item. ADR-0001 puts jobs in the web process, and the design must stay correct with two instances (ADR-0001; NFR-034 deferred).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Spring `@Scheduled` with ShedLock (JDBC) for periodic jobs; `reminder_item` rows as the send queue, claimed with `FOR UPDATE SKIP LOCKED` | No new infrastructure. State lives with the data in one transaction. Safe with two instances. | Polling latency of seconds. Hand-written retry logic. | €0. Reversible. |
| B. Quartz with JDBC job store | Mature scheduler | Heavier configuration for a handful of simple jobs. The send queue is still custom. | €0. Reversible. |
| C. JobRunr | Dashboard, retries | Licence and feature split between open-source and paid editions to check. Extra tables. | Possible cost. Reversible. |
| D. Message broker (RabbitMQ) | Push delivery | One more service to run and back up, against C-05 | Ops time. Hard to reverse. |

## Decision
**Option A.** The deciding reason: the send state must commit atomically with the batch and policy data, and nothing else needs a broker at this volume. Unknown outcomes after 24 h stay counted as reminded and are shown as "envoi incertain" for manual follow-up, never re-proposed automatically: owner decision Q-068, 2026-10-17. The ADR as a whole: owner decision Q-098, 2026-10-17.

## Consequences
- Item states: `PROPOSED → (REMOVED) → QUEUED → SENDING → SENT → DELIVERED | BOUNCED`, plus `UNKNOWN` and `FAILED`. `REMOVED` carries a reason (`USER`, `POLICY_CHANGED`, `RENEWAL_PASSED`, `OBJECTED`, `EMAIL_NOT_OK`). The worker commits `SENDING` (with the attempt count) **before** the SMTP call.
  - SMTP `250` accepted: the item becomes `SENT` and the policy becomes "reminder sent" (R-008).
  - Rejected before or at `DATA` with no acceptance (connection refused, `4xx`): the item returns to `QUEUED` with exponential backoff, until 24 h after the first attempt, then becomes `FAILED`.
  - Connection lost after `DATA` was sent but before the reply, or a crash while `SENDING`: the outcome is ambiguous. The item becomes `UNKNOWN`, the policy becomes "reminder sent", and the item is **never resent automatically**.
- `UNKNOWN` items are resolved by provider events matched on `X-RD-Item` (ADR-0002, ADR-0005), whenever they arrive. With no event after 24 h, the item stays `UNKNOWN` (still counted as reminded) and gets `uncertain_since`. The policy then appears in the at-risk list tagged "envoi incertain" until a user records an outcome (R-010, Q-068). Only `FAILED` (no acceptance at all) sets the policy back to "to do" (NFR-027).
- If a user sets such a policy back to "to do" by hand, its `UNKNOWN` item keeps the renewal counted (no automatic reminder for that cycle, Q-068) and keeps the "envoi incertain" tag, which follows the item, not the policy status; the status dialog says so.
- A partial unique index on `reminder_item(policy_id, cycle_renewal_date)` covers the states that count as reminded (`QUEUED`, `SENDING`, `SENT`, `UNKNOWN`, `DELIVERED`). It enforces one reminder per renewal (R-011). `BOUNCED`, `FAILED` and `REMOVED` free the renewal again.
- Open-draft rule (design-audit-2 #5): the preparer never adds a policy for which the open `DRAFT` batch already holds an item for the same `(policy_id, cycle_renewal_date)`, whatever its state, so a `PROPOSED` item is not duplicated and a `USER`-removed item stays out of that draft. A unique index on `reminder_item(batch_id, policy_id, cycle_renewal_date)` makes this structural. A removed item's policy becomes eligible again only in the next draft, created after the current one is approved. Unit tests cover the 06:00 run, "Actualiser" and approval on a draft with removed items.
- When a user marks a policy renewed or lost, or edits its renewal date, its `PROPOSED` and `QUEUED` items become `REMOVED` (`POLICY_CHANGED`) in the same transaction (R-008, R-024).
- Item validity, checked at approval and again by the worker in the claiming transaction before each send: policy status is "to do"; `policy.renewal_date = item.cycle_renewal_date`; that date is today or later; client email `ok`, unchanged since approval, and not objected or suppressed (NFR-014). A failed check sets `REMOVED` with its reason. Tenant read-only (R-018) or a tenant or account pause (NFR-023) holds the item in `QUEUED` without an attempt; the validity checks run again when it is released, so nothing goes out after the renewal date.
- When an item turns `FAILED`, the worker recomputes its batch's failed share in the same transaction and raises the owner alert at once if it exceeds 5%, so the NFR-029 5-minute target does not depend on the 15-minute evaluator (design-audit-2 #12).
- `SEND_WORKER_ENABLED` and `BATCH_PREPARER_ENABLED` (environment, default true) let a restored instance start with sending and preparation off (ADR-0009).
- Every periodic job is idempotent and iterates tenants with `app.scope=system`, switching `TenantContext` per tenant in its own transaction (ADR-0002). The job list and schedules are in design.md Background jobs.
- Fault-injection tests (Toxiproxy between the app and a GreenMail SMTP server, plus a kill during `SENDING`) prove NFR-027.
