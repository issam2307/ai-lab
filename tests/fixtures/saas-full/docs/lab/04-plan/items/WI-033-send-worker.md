---
id: WI-033
type: work-item
status: draft
version: 0.1
depends_on: [WI-006, WI-031, brief, nfr, design, ux, ADR-0002, ADR-0004, ADR-0005, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-08
traces: [R-012, R-013, R-008, NFR-027, NFR-029, NFR-023, NFR-028, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, external-party, irreversible]
files: [backend/src/main/java/rd/sending/worker/, backend/src/main/java/rd/notifications/MailTransport.java, backend/src/main/resources/application.yml, frontend/src/app/broker/batch/, e2e/tests/flow-05-batch.spec.ts, backend/src/test/java/rd/sending/worker/]
size: M
---

# WI-033: Send approved reminders at most once with retries and ambiguous-outcome handling

## Goal
Every `QUEUED` item is re-checked and sent at most once, retried for 24 h only when nothing was accepted, held while the account is read-only or paused, and moved to a visible final state that drives the policy status and the > 5% failed alert.

## Context
- [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — the state machine: `SENDING` committed before the SMTP call; `250` → `SENT`; rejected with no acceptance → back to `QUEUED` with exponential backoff until 24 h after the first attempt, then `FAILED`; lost after `DATA` or crash while `SENDING` → `UNKNOWN`, never resent; holds and re-check at release; > 5% failed alert at the `FAILED` transition; fault-injection tests.
- [design § Background jobs](../../03-design/design.md#background-jobs) — `send-worker` every 10 s, `SKIP LOCKED`, off when `SEND_WORKER_ENABLED=false`; [§ Sending and deliverability](../../03-design/design.md#sending-and-deliverability) — throttle `MAIL_RATE_PER_SECOND` (default 5).
- [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — headers `X-RD-Item: <tenant_id>.<item_id>` and the same value in `X-Mailin-custom`; one objection token per item, only its hash stored.
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-027, NFR-029 (> 5% failed alert within 5 minutes).
- [ux.md Flow 5](../../03-design/ux.md#flow-5--review-and-approve-the-reminder-batch) — step 2 per-item progress: en file, envoyé, rebond, échec, incertain.
- [quality § Definition of Done](../quality.md#definition-of-done) — D16 (this item creates the NFR-027 suite).
- [WI-031](WI-031-batch-approval-validity.md) — `ItemValidity`; [WI-028](WI-028-reminder-template.md) — `ReminderComposer`, `ReminderModel`, `TEMPLATE_VERSION`; [WI-022](WI-022-renewal-status.md) — `RenewalStatusService.applyItemState`; [WI-011](WI-011-operator-creates-tenant.md) — `TenantBoundToken`; [WI-004](WI-004-system-email-adapter.md) — `MailTransport`; [WI-006](WI-006-error-tracking-alerts.md) — `OwnerAlerts` (its open point on alert lifetime applies to this alert); [WI-008](WI-008-journal-jobs-storage.md) — `TenantJobRunner`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-008, T-031.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Objection token lifecycle and Send timestamps and Provider reference (all set here), Item validity checks, Item states and policy status, Reminder tables, Read-only writes, Owner alert, Background jobs, Item-state labels, Config keys.
- Planner decisions: the worker runs per tenant through `TenantJobRunner`; a tenant that is `READ_ONLY` or `sending_paused`, or any tenant while `sending_state.account_paused`, is skipped with no attempt. Claim transaction (one item, `FOR UPDATE SKIP LOCKED`, `next_attempt_at <= now`): `ItemValidity` failure → `REMOVED`; else new token (a retry replaces the hash), `attempts + 1`, `first_attempt_at` if empty, `last_attempt_at = now`, `template_version`, state `SENDING`, commit. `MailTransport.send` returns `ACCEPTED`, `REJECTED` (connection refused or timed out before `DATA`, any `4xx`/`5xx` reply before acceptance) or `AMBIGUOUS` (connection lost or timed out after `DATA` was sent); the app sets `Message-ID: <item_id@SENDING_DOMAIN>` and stores it in `provider_message_id`. Outcome transaction: `ACCEPTED` → `SENT`; `AMBIGUOUS` → `UNKNOWN`; both set `sent_at = last_attempt_at` and call `applyItemState`; `REJECTED` → `QUEUED` with `next_attempt_at = now + min(2^(attempts−1), 60)` minutes, or `FAILED` (with `applyItemState`, `last_error_code`) once `now ≥ first_attempt_at + 24 h`. A `SENDING` item whose `last_attempt_at` is over 10 minutes old becomes `UNKNOWN`. Failed share = `FAILED` / non-`REMOVED` items of the batch; crossing 5% raises one alert per batch. A batch with no `QUEUED` or `SENDING` item becomes `DONE`. SMTP connect, read and write timeouts are 60 s. The batch screen polls `GET /batches/{id}` every 5 s while items are `QUEUED` or `SENDING`.

## Acceptance criteria
### AC-1: Accepted send
- Given an approved batch of tenant A with two valid `QUEUED` items and GreenMail
- When the worker runs
- Then each address receives one email composed by `ReminderComposer` with `X-RD-Item` and `X-Mailin-custom` = `<A>.<item_id>`, the `Message-ID`, and a link whose token hash is the stored `objection_token_hash`; items are `SENT` with `sent_at` and `template_version`; policies are "reminder sent"; the batch is `DONE`; at most `MAIL_RATE_PER_SECOND` messages go out per second
- Verify: `SendWorkerIT` with GreenMail

### AC-2: Retries, `FAILED` and the alert
- Given Toxiproxy refusing connections, then timing out before `DATA`, and a test clock
- When the worker runs repeatedly across 24 h, then the proxy recovers for a second batch
- Then items return to `QUEUED` with growing delays and become `FAILED` 24 h after their first attempt, with policies back to "to do"; the first batch's failed share over 5% raises exactly one owner alert at that transition (`/health/alerts` → `ALERT`, Sentry event tagged `alert`); nothing is delivered twice
- Verify: `SendRetryFaultIT` (Toxiproxy, D16)

### AC-3: Ambiguous outcomes are never resent
- Given Toxiproxy cutting the connection after `DATA`, and a worker stopped after committing `SENDING`
- When the worker runs again over the next hour
- Then both items become `UNKNOWN` with `sent_at`, their policies "reminder sent", and no further attempt is made; GreenMail holds at most one copy of each
- Verify: `SendAmbiguousFaultIT` (D16)

### AC-4: Holds, send-time checks and isolation
- Given `QUEUED` items of A held by read-only, by `tenant.sending_paused` and by `account_paused`; and after release, items whose policy was renewed, whose date passed, whose client email changed and whose client objected; and seeded tenant B with `QUEUED` items
- When the worker runs during the hold, then after release, under A's context
- Then held items keep `attempts = 0`; after release the changed ones are `REMOVED` with `POLICY_CHANGED`, `RENEWAL_PASSED`, `EMAIL_NOT_OK`, `OBJECTED` and are never sent; A's run never reads or sends B's items
- Verify: `SendHoldIT` (T-008, T-031 cases)

### AC-5: Progress on screen, Flow 5 end to end
- Given local Compose with GreenMail and a user signed in through the helper
- When they approve a batch of two
- Then the batch screen moves from "en file" to "envoyé" without reload, GreenMail receives two reminders with the brokerage as sender, and batch history shows the states
- Verify: `cd frontend && npm test` — `batch-progress.spec.ts`; `cd e2e && npx playwright test tests/flow-05-batch.spec.ts`

## Files / components
- `rd/sending/worker/` — `SendWorker`, claim and outcome transactions, stale-`SENDING` sweep, failed-share alert, rate limiter.
- `rd/notifications/MailTransport.java` — send with extra headers and the three-way outcome.
- `application.yml` — SMTP timeouts.
- `frontend/src/app/broker/batch/` — progress polling.
- `e2e/tests/flow-05-batch.spec.ts` — sending case.
- `backend/src/test/java/rd/sending/worker/` — tests above (Toxiproxy suite).

## Out of scope
- Provider events and bounces (WI-035); `uncertain_since` and the at-risk tag (WI-034); setting pauses (WI-036); `reconcile-sends` (WI-037); SPF, DKIM and DMARC (WI-046).

## Verification
1. `cd backend && ./mvnw verify` — tests above and the whole NFR-027 suite green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-05-batch.spec.ts` — green.

## Rollback
Set `SEND_WORKER_ENABLED=false` and restart (stops sending within 10 s), then revert. Emails already sent cannot be recalled; items stay in their recorded state. Under 10 minutes.
