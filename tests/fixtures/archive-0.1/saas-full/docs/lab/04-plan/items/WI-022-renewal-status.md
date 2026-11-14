---
id: WI-022
type: work-item
status: draft
version: 0.1
depends_on: [WI-021, brief, design, ux, ADR-0002, ADR-0004]
last_updated: 2026-10-17
profile: saas
epic: EP-04
traces: [R-008, R-024, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/resources/db/migration/V022_1__renewal_outcome.sql, backend/src/main/java/rd/book/status/, backend/src/main/java/rd/book/policy/, frontend/src/app/shared/renewal-status/, frontend/src/app/broker/clients/, e2e/tests/flow-04-clients-policies.spec.ts, backend/src/test/java/rd/book/status/]
size: M
---

# WI-022: Add renewal statuses, outcomes and the next-renewal rule

## Goal
Users set a policy's status; "renewed" records the outcome and rolls the policy to its next renewal date; "lost" records the outcome; every change that ends or moves a renewal cycle publishes `PolicyCycleChanged`; item states have one entry point to move the status.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-008 (four statuses, automatic on send, changeable by the user), R-024 (renewed → date + term, back to "to do", date editable).
- [design § Renewal status and outcomes](../../03-design/design.md#renewal-status-and-outcomes) — transitions; renewed writes `renewal_outcome(RENEWED)` for the current cycle, moves `renewal_date` by `term_months` (pre-filled, editable) and sets "to do"; lost writes `LOST`; "lost" can be reopened.
- [design § Entities](../../03-design/design.md#entities) — `renewal_outcome` fields; client table. [Pipeline and at-risk](../../03-design/design.md#pipeline-and-at-risk) — index `renewal_outcome(tenant_id, cycle_renewal_date)`.
- [design § Resources](../../03-design/design.md#resources) — `POST /policies/{id}/status` (`todo`, `reminder_sent`, `renewed` with optional `nextRenewalDate`, `lost`); [roles](../../03-design/design.md#roles-and-permissions) — statuses: Admin, Member, Operator with a grant.
- [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — renewed, lost or a date edit removes `PROPOSED`/`QUEUED` items in the same transaction; item states drive the status; the "envoi incertain" tag follows the item.
- [ux.md Flow 4](../../03-design/ux.md#flow-4--manage-clients-and-policies) step 3 — "Statut" options À faire, Rappel envoyé, Renouvelée, Perdue; "Prochaine échéance : <date + durée>"; UX-06 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [WI-021](WI-021-policies.md) — policy service (date edit through `PUT /policies/{id}`), `renewal_status` values.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Policy cycle change event (published here), Item states and policy status, Client-table grant clause, Tenant RLS policy, Migration naming, Formats and language, E2E sign-in helper, Test registries.
- Planner decisions: D + T adds calendar months, clamped to month end (31/01 + 1 month → 28 or 29/02). The policy response carries `nextRenewalDate` (D + T) so the dialog shows the server's value. A `nextRenewalDate` not after the current renewal date gets `400 VALIDATION_FAILED`, field code `DATE_TOO_EARLY`. One outcome per `(policy_id, cycle_renewal_date)` (unique index): a later outcome for the same cycle replaces the earlier one, and reopening a lost policy deletes that cycle's `LOST` row. The outcome's premium is the policy's premium at that moment. `RenewalStatusService.applyItemState(policyId, cycleRenewalDate, state)` is the one entry for item-driven changes (WI-033, WI-035): `SENT`/`UNKNOWN` → `REMINDER_SENT`, `BOUNCED`/`FAILED` → `TODO`, applied only while `renewal_date = cycleRenewalDate` and the status is not `LOST`. The status dialog lives in `shared/renewal-status/` (WI-026 reuses it).

## Acceptance criteria
### AC-1: Renewed rolls the policy forward (UX-06)
- Given a policy of tenant A with renewal date 31/01/2027, term 1 month and premium 1 200,00, and two other policies
- When the first is set `renewed` without a date, the second with `nextRenewalDate`, the third with a date not after its renewal date
- Then the first has a `RENEWED` outcome for cycle 31/01/2027 with premium 1 200,00, date 28/02/2027 and `TODO`; the second takes the given date; the third gets `400` `DATE_TOO_EARLY` and nothing changes
- Verify: `RenewalRuleTest`, `PolicyStatusIT`

### AC-2: Lost, reopen, manual statuses and item states
- Given policies of A in each status
- When one is set `lost` then `todo`; others are set `reminder_sent` and `todo` by hand; `applyItemState` runs for `SENT`, `UNKNOWN`, `BOUNCED`, `FAILED`, then for a policy whose date moved and for a lost one
- Then `lost` writes one `LOST` outcome and sets `LOST`; reopening deletes it and sets `TODO`; manual statuses write no outcome; item states map per the planner rule and change nothing on another cycle or a lost policy
- Verify: `PolicyStatusIT`, `ApplyItemStateTest`

### AC-3: Cycle change event
- Given a test listener for `PolicyCycleChanged`
- When a policy is set renewed, set lost, has its date edited, is saved with the same date, is set `todo` and `reminder_sent`; and a renewed call whose listener throws
- Then the event fires synchronously inside the transaction, with the policy ID, for the first three only; the throwing case leaves no outcome and the old date
- Verify: `PolicyCycleChangedIT`

### AC-4: Access and isolation
- Given tenants A and B, an Admin, a Member, an Operator without and with a grant, and an anonymous caller
- When each calls `POST /policies/{id}/status`, and a user of A targets B's policy
- Then Admin, Member and the Operator with a grant succeed, the Operator without a grant gets `403`, anonymous `401`; B's policy returns `404` and no outcome is written in either tenant
- Verify: `RoleMatrixTest` rows; `PolicyStatusIT` cross-tenant case and registry entry

### AC-5: Status dialog and Flow 4 step 3
- Given a user signed in through the helper on a client page
- When they choose each "Statut" option and confirm "Renouvelée" with the proposed date, then with an edited one
- Then "Prochaine échéance : <jj/mm/aaaa>" shows D + T, the policy shows the confirmed date and "À faire", and the other choices update the status label
- Verify: `cd frontend && npm test` — `renewal-status-dialog.spec.ts`; `cd e2e && npx playwright test tests/flow-04-clients-policies.spec.ts` (UX-06)

## Files / components
- `V022_1__renewal_outcome.sql` — `renewal_outcome` (`policy_id` FK `ON DELETE CASCADE`, unique `(policy_id, cycle_renewal_date)`, index, grant-clause policy), grants, `-- DOWN:` block.
- `rd/book/status/` — status controller, `RenewalStatusService`, `PolicyCycleChanged`, outcome entity.
- `rd/book/policy/` — publish on a date edit; `nextRenewalDate` in the response.
- `frontend/src/app/shared/renewal-status/` — status dialog; `frontend/src/app/broker/clients/` — status control on policy rows.
- `e2e/tests/flow-04-clients-policies.spec.ts` — status cases.
- `backend/src/test/java/rd/book/status/` — tests above, role rows.

## Out of scope
- Removing items on the event (WI-031); the "envoi incertain" notice in the dialog (WI-034); calling `applyItemState` (WI-033, WI-035); at-risk row actions (WI-026).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-04-clients-policies.spec.ts` — green.

## Rollback
Revert and run the `-- DOWN:` block of `V022_1` (drops `renewal_outcome`); renewal dates already rolled forward stay as they are (staging fake data only). Under 15 minutes.
