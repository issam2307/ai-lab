---
id: WI-036
type: work-item
status: draft
version: 0.1
depends_on: [WI-035, brief, nfr, design, ux, ADR-0002, ADR-0005, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-08
traces: [NFR-023, NFR-029, R-015, NFR-007, NFR-006, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, intent-gap]
files: [backend/src/main/java/rd/sending/deliverability/, backend/src/main/java/rd/operator/sending/, backend/src/main/java/rd/reminders/review/, frontend/src/app/broker/batch/, frontend/src/app/operator/sending/, frontend/src/app/broker/audit/action-labels.ts, e2e/tests/flow-05-batch.spec.ts, backend/src/test/java/rd/sending/deliverability/]
size: M
---

# WI-036: Pause sending on bad bounce or complaint rates, per brokerage and account-wide

## Goal
A brokerage whose bounce or complaint rate crosses NFR-023's limits stops sending until its addresses are fixed, the whole account stops and alerts the owner when its 7-day rate crosses the account limits, and the Operator views, sets and lifts the account-wide pause in the console.

## Context
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-023 (per-tenant 30-day > 2% hard bounces once ≥ 50 sent, or > 0.1% complaints; lift when no client is bounced or complained; rate counts only events after a lift; account-wide 7-day > 1.5% / > 0.15%; system emails continue), NFR-029.
- [design § Sending and deliverability](../../03-design/design.md#sending-and-deliverability) — window from the later of now − 30 days and `pause_lifted_at`; `blocked` counts for the lift, not the rate; account-wide numerator includes unmatched events, denominator reminders sent; owner lifts in the console (audit-logged); the same switch holds sending during a Brevo suspension.
- [design § Background jobs](../../03-design/design.md#background-jobs) — `deliverability-evaluator` every 15 min and on each event; [§ Monitoring and alerts](../../03-design/design.md#monitoring-and-alerts) — account-wide pause is an owner alert.
- [design § Resources](../../03-design/design.md#resources) — `GET/POST /operator/sending`; [roles](../../03-design/design.md#roles-and-permissions) — pause lift: Operator only; [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — the account-wide lift is an Operator-global event.
- [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — on a Brevo suspension the owner sets the account-wide pause.
- [ux.md Flow 5](../../03-design/ux.md#flow-5--review-and-approve-the-reminder-batch) — pause texts; UX-08 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria); [screen inventory](../../03-design/ux.md#screen-inventory) — Operator sending state ("pause lifted").
- [WI-035](WI-035-brevo-events-bounces.md) — `email_event`, `unmatched_email_event`, `EmailEventRecorded`; [WI-006](WI-006-error-tracking-alerts.md) — `OwnerAlerts`, `sending_state`; [WI-031](WI-031-batch-approval-validity.md) — `approvalBlockedReason`; [WI-033](WI-033-send-worker.md) — holds while paused.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-013, T-020.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Email event hook, Approval block reason, Owner alert, Background jobs, Audit writers, Email status, Send timestamps, Test registries.
- Planner decisions: "sent" = items with `sent_at` in the window; hard bounces = `hard_bounce` and `invalid_email` events; complaints = `spam` events; the ≥ 50 minimum applies to the bounce rule only, as NFR-023 is worded. Pausing sets `sending_paused`, `paused_reason` (`BOUNCES` or `COMPLAINTS`); lifting clears them and sets `pause_lifted_at`; both write a tenant audit event (actor `system`): `SENDING_PAUSED` "Envois suspendus (rebonds ou plaintes)", `SENDING_RESUMED` "Envois rétablis". Account-wide: counts summed over tenants (per-tenant transactions) plus unmatched events; pausing sets `sending_state` (`since`, `reason` `RATES` or the Operator's `MANUAL`) and raises one owner alert; Operator-global events `ACCOUNT_SENDING_PAUSED` / `ACCOUNT_SENDING_LIFTED`, labels "Envois suspendus pour tous les cabinets" / "Envois rétablis pour tous les cabinets". `GET /operator/sending` returns the state and the 7-day counts and rates; `POST` takes `{paused, reason}`. `GET /batches/current` gains `clientsToFix` (ID, name, email, status) while the tenant is paused.
- Re-pause after a lift: [NEEDS CLARIFICATION: after the Operator lifts the account-wide pause, the 7-day window still holds the events that caused it, so the evaluator would pause again within 15 minutes. Should the account-wide rate count only events after the last lift (as the per-tenant rule does; needs a lift timestamp on `sending_state`), should a lift suppress automatic re-pausing for 7 days, or should the evaluator re-pause?]

## Acceptance criteria
### AC-1: Per-tenant pause
- Given tenant A in separate cases over 30 days: 49 sent with 3 hard bounces; 100 sent with 2 hard bounces and 1 `blocked`; 100 sent with 3 hard bounces; 100 sent with 1 complaint; and the 3-bounce case with the bounces before `pause_lifted_at`
- When the evaluator runs on the events and on schedule
- Then only the 3-bounce case (`BOUNCES`) and the complaint case (`COMPLAINTS`) pause, each with one audit event; the others do not; tenant B is unaffected
- Verify: `TenantPauseRuleTest`, `TenantPauseIT`

### AC-2: Lift only on corrected addresses
- Given A paused with two bounced clients and one complained
- When one address is re-saved unchanged, then all three are changed, and the evaluator runs after each
- Then A stays paused until no client is `bounced` or `complained`, then lifts with `pause_lifted_at` and an audit event; WI-033's worker sends again
- Verify: `TenantPauseLiftIT`

### AC-3: Account-wide pause and the console
- Given tenants A and B and unmatched events making the 7-day rate cross 1.5% hard bounces, then 0.15% complaints
- When the evaluator runs, a system email is sent, and an Operator calls `GET`, then `POST /api/v1/operator/sending` to lift and later to set the pause manually
- Then `account_paused` is set with one owner alert (`/health/alerts` → `ALERT`); the system email still goes out; the lift and manual pause write Operator-global events; Admin, Member and anonymous get `403`/`401` on both endpoints
- Verify: `AccountPauseIT`; `RoleMatrixTest` rows; `EndpointInventoryTest` entries

### AC-4: Batch and console screens (UX-08)
- Given a user signed in through the helper in a paused tenant, then during an account-wide pause; and the Operator's sending screen
- When the batch screen and the Operator screen open
- Then approval is disabled, the addresses to fix are listed with links to their clients, the account-wide text shows; the Operator screen shows state, since, counts and rates, with "Suspendre les envois" and "Rétablir les envois" behind a confirmation
- Verify: `cd frontend && npm test` — `batch-paused.spec.ts`, `operator-sending.spec.ts`; `cd e2e && npx playwright test tests/flow-05-batch.spec.ts` (paused case)

## Files / components
- `rd/sending/deliverability/` — evaluator job and listener, rate queries, pause and lift.
- `rd/operator/sending/` — `GET/POST /operator/sending`.
- `rd/reminders/review/` — `clientsToFix` in the current batch.
- `frontend/src/app/broker/batch/` — addresses to fix; `frontend/src/app/operator/sending/` — sending-state screen.
- `frontend/src/app/broker/audit/action-labels.ts` — the four labels.
- `e2e/tests/flow-05-batch.spec.ts` — paused case.
- `backend/src/test/java/rd/sending/deliverability/` — tests above, registry entries, role rows.

## Out of scope
- Stale `ops_heartbeat` alerts (WI-043); the provider switch procedure (owner, ADR-0005); DNS checks (WI-046).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-05-batch.spec.ts` — green.

## Rollback
Revert the commit; no schema change. If a pause was set wrongly, the Operator lifts it in the console (or `sending_state` is reset by the owner) before the revert. Under 15 minutes.
