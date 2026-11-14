---
id: WI-042
type: work-item
status: draft
version: 0.1
depends_on: [WI-035, WI-039, WI-040, brief, nfr, design, ux, ADR-0002, ADR-0006, ADR-0009, ADR-0012, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-09
traces: [R-020, R-018, R-019, NFR-015, NFR-036, NFR-016, NFR-007, NFR-038, NFR-001]
kind: new
execution: todo
risk_flags: [irreversible, personal-data, wide-footprint]
files: [backend/src/main/resources/db/migration/V042_1__tenant_deletion.sql, backend/src/main/java/rd/lifecycle/, backend/src/main/java/rd/operator/tenants/, frontend/src/app/broker/account/, frontend/src/app/operator/tenants/, frontend/src/app/broker/audit/action-labels.ts, e2e/tests/flow-11-account.spec.ts, backend/src/test/java/rd/lifecycle/]
size: M
---

# WI-042: Let an Admin close the account, let the Operator set the deletion date, and delete the tenant on that date

## Goal
An Admin closes the brokerage (read-only `closed`) from "Données et compte"; the Operator sets a deletion date the app refuses before the later of 30 days after the read-only switch and the paid-through date; on that date the `account-lifecycle` job deletes all the tenant's rows in one transaction and keeps the tombstone and audit events.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-020 (closure, deletion date by hand, export hold), R-018 (deletion 30 days after read-only), R-019 (export requested by email).
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-015 (the date rule, export check), NFR-036 (controller records kept).
- [design § Account lifecycle](../../03-design/design.md#account-lifecycle) — closure (type the name; `closed`; portal link to cancel), deletion date (date, paid-through, no-open-export confirmation; refusal rule; both in the audit event), deletion (one transaction, tombstone `tenant.id`, name, closure and deletion dates; audit events kept until 12 months).
- [design § Background jobs](../../03-design/design.md#background-jobs) — `account-lifecycle` hourly: deletion at `deletion_due_at`; expired grants closed. [§ Retention and deletion](../../03-design/design.md#retention-and-deletion) — the triggers table.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — account-state row (deletion-date action, T-061); jobs per tenant under RLS.
- [ADR-0006 Consequences](../../decisions/ADR-0006-stripe-billing-per-seat.md#consequences) — closure and deletion; [ADR-0012 Consequences](../../decisions/ADR-0012-operator-data-return-export.md#consequences) — an open request holds the date.
- [ux.md Flow 11](../../03-design/ux.md#flow-11--data-export-and-closing-the-account) — export and closure texts, disabled confirm; [Flow 14](../../03-design/ux.md#flow-14--operator-billing-check-and-account-state) — "Date de suppression" fields, "Aucune demande d'export en cours", "Date trop proche : au plus tôt le <date>", "date de suppression à fixer"; UX-15, UX-16 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [WI-039](WI-039-read-only-account-state.md) — access-state service, banner; [WI-040](WI-040-support-grants-sessions.md) — `active_grant_id`; [WI-038](WI-038-pilot-billing-page.md) — `portalUrl`; [WI-008](WI-008-journal-jobs-storage.md) — `JournalWriter`, `TenantJobRunner`; [WI-009](WI-009-sign-in-core-operator-accounts.md) — `SessionRevocation`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-011, T-060, T-061.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Tenant deletion (defined here), Late audit actions (this item's codes and labels), Read-only writes (closure allowed), Account state in the SPA, Privacy journal (`tenant_deleted`), Background jobs, `tenant` table, Audit writers, Migration naming, Test registries, E2E sign-in helper.
- Planner decisions: `POST /account/closure {brokerageName}` (Admin): the trimmed name must equal `tenant.name`, else `400 VALIDATION_FAILED`, field `brokerageName`, code `NAME_MISMATCH`; allowed from `FREE_PERIOD`, `ACTIVE` and a not-yet-closed `READ_ONLY`; sets `READ_ONLY`, reason `closed`, `closed_at`, and `read_only_since` only when not already read-only; event `ACCOUNT_CLOSED`. `PUT /operator/tenants/{id}/deletion-date {date, paidThrough, openExportsChecked}`: tenant `READ_ONLY`, box ticked, `date` ≥ the later of the Paris date of `read_only_since` + 30 days and `paidThrough`, else `400 VALIDATION_FAILED`, field `date`, code `DATE_TOO_EARLY`, with the problem member `earliestDate`; can be set again; `deletion_due_at` = `date` at 00:00 Europe/Paris; event `DELETION_DATE_SET` (meta date, paid-through date). `TenantDeletion.delete`: revokes the users' sessions, deletes every row of the tenant's tables except `audit_event`, writes `tenant_deleted`, sets `access_state = DELETED`, clears every `tenant` field except `id`, `name`, `closed_at`, `deletion_due_at`, writes `TENANT_DELETED` (actor `system`); any failure rolls the tenant back. The job also clears an expired `active_grant_id`. `V042_1` grants `rd_app` the DELETE privileges this needs, never on the audit tables. Import and export objects age out under their rules (≤ 7 days). The list shows "date de suppression à fixer" for `READ_ONLY` without a date, else the date.

## Acceptance criteria
### AC-1: Closure
- Given tenant A `ACTIVE` and tenant B `READ_ONLY` (`payment_failed`), each with an Admin and a Member
- When A's Admin closes with a wrong name, then the right one; B's Admin closes; a Member and an Operator with a grant call the endpoint
- Then the wrong name changes nothing; A is `READ_ONLY` `closed` with `closed_at` and `read_only_since`; B keeps its `read_only_since`; each closure has one `ACCOUNT_CLOSED` row; the others get `403`; the Operator can no longer lift A
- Verify: `AccountClosureIT`; `RoleMatrixTest` rows; `EndpointInventoryTest` entry

### AC-2: Deletion-date rule (UX-16, T-061)
- Given A read-only since D, with paid-through P before and after D + 30 days in two cases, and tenant B
- When the Operator sets the day before the later bound, the bound itself, a date without the box, a date on an `ACTIVE` tenant; an Admin calls the endpoint
- Then early dates get `DATE_TOO_EARLY` with `earliestDate`; the unticked box and the active tenant are refused; the bound is stored with one `DELETION_DATE_SET` event in A only; B is unchanged; the Admin gets `403`; in that context a client-table read returns zero rows
- Verify: `DeletionDateRuleTest`, `DeletionDateIT`

### AC-3: Deletion job
- Given A due now with clients, policies, items, events, suppression rows, users with sessions, grants and audit rows; B not due; C with a past date but `ACTIVE`
- When `account-lifecycle` runs, and in a second case a failure is injected mid-deletion
- Then A keeps only `audit_event` rows and the tombstone (`DELETED`), its users cannot sign in, one `tenant_deleted` journal row and one `TENANT_DELETED` event exist; B and C are untouched; the failure leaves A whole; an expired grant's `active_grant_id` is cleared
- Verify: `TenantDeletionIT` (cross-tenant and rollback cases)

### AC-4: Screens
- Given the Admin's "Données et compte" and the Operator's tenant list and detail
- When they load and are used
- Then the Flow 11 export and closure texts show, the confirm stays disabled until the name matches, the portal link is offered; the list shows "date de suppression à fixer", then the date; a refused date shows "Date trop proche : au plus tôt le <date>"; this item's labels show in the Admin log; Members have no entry
- Verify: `cd frontend && npm test` — `account.spec.ts`, `operator-deletion-date.spec.ts`, `action-labels.spec.ts`

### AC-5: Flow 11 end to end
- Given local Compose, an Admin and the Operator signed in through the helper
- When the Admin closes the account, then the Operator sets a deletion date
- Then the banner shows read-only, then "Vos données seront supprimées le <date>." on the next page load; the Admin's log shows both actions with the Operator and dates (UX-15)
- Verify: `cd e2e && npx playwright test tests/flow-11-account.spec.ts`

## Files / components
- `V042_1__tenant_deletion.sql` — DELETE grants, `-- DOWN:` block.
- `rd/lifecycle/` — closure, deletion-date action, `TenantDeletion`, `account-lifecycle` job.
- `rd/operator/tenants/` — deletion date and "à fixer" flag in the list.
- `frontend/src/app/broker/account/` — "Données et compte"; `frontend/src/app/operator/tenants/` — deletion-date form, flag.
- `frontend/src/app/broker/audit/action-labels.ts` — this item's labels.
- `e2e/tests/flow-11-account.spec.ts` — Flow 11 and the deletion-date step of Flow 14.
- `backend/src/test/java/rd/lifecycle/` — tests above, registry entries, role rows.

## Out of scope
- The export itself (WI-041); D-7 and D-1 warnings and the export-request check (by hand, ADR-0011, ADR-0012); snapshot ageing (WI-046); replaying a deletion after a restore (WI-045).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-11-account.spec.ts` — green.

## Rollback
Before any real deletion: revert and run the `-- DOWN:` block of `V042_1`. A deletion that has run is not undone by rollback; only the restore runbooks bring data back, and the journal replay re-applies the deletion by design. To hold a pending deletion at once, the Operator sets a later date. Under 15 minutes.
