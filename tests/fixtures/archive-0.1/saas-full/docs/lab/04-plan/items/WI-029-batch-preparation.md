---
id: WI-029
type: work-item
status: draft
version: 0.1
depends_on: [WI-008, WI-022, WI-027, brief, nfr, design, ADR-0002, ADR-0004, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-07
traces: [R-011, R-015, NFR-014, NFR-028, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/resources/db/migration/V029_1__reminder.sql, backend/src/main/java/rd/reminders/batch/, backend/src/main/java/rd/reminders/preparation/, backend/src/test/java/rd/reminders/preparation/]
size: M
---

# WI-029: Prepare the reminder batch daily and on "Actualiser"

## Goal
Each tenant has at most one open `DRAFT` batch, filled at 06:00 and on "Actualiser" with every eligible policy exactly once, so that each renewal gets at most one reminder and a removed item stays out of its draft.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-011 (lead time, not yet reminded for this renewal, client emailable, one reminder per renewal), R-015 (bounced and complained excluded until corrected).
- [design § Reminders](../../03-design/design.md#reminders) — Preparation: the eligibility list (status "to do", date between today and today + `lead_time_days`, email `ok`, no objection or suppression match, no counted item, open-draft rule, tenant not read-only).
- [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — item states and removal reasons; partial unique index on `(policy_id, cycle_renewal_date)` for the counted states `QUEUED`, `SENDING`, `SENT`, `UNKNOWN`, `DELIVERED`; open-draft rule with the unique index `(batch_id, policy_id, cycle_renewal_date)` and its unit tests (06:00 run, "Actualiser", approval on a draft with removed items).
- [design § Entities](../../03-design/design.md#entities) — `reminder_batch` and `reminder_item` fields (both client tables).
- [design § Background jobs](../../03-design/design.md#background-jobs) — `batch-preparer` daily 06:00, off when `BATCH_PREPARER_ENABLED=false`.
- [design § Resources](../../03-design/design.md#resources) — `POST /batches/current/refresh`; [roles](../../03-design/design.md#roles-and-permissions) — batches: Admin, Member; Operator with a grant view only.
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-026: preparation p95 ≤ 2 s for 300 reminders (measured in WI-047; use set-based queries).
- [WI-008](WI-008-journal-jobs-storage.md) — `TenantJobRunner`, `JobsConfig`; [WI-027](WI-027-suppression-seed.md) — `SuppressionService`; [WI-022](WI-022-renewal-status.md) — `renewal_status`; [WI-020](WI-020-clients.md) — `ON DELETE CASCADE` rule, `email_status`, `objected_at`; [WI-019](WI-019-support-grant-clause.md) — client-table policy text, `SupportSessionFixture`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-008.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Reminder tables (defined here), Background jobs, Item states and policy status, Suppression hash, Read-only writes, Client-table grant clause, Tenant RLS policy, Migration naming, API conventions and errors, Test registries.
- Planner decisions: "today" is the Europe/Paris date; the window is inclusive at both ends. A draft is created only when at least one item is added. Items are inserted `PROPOSED` with `cycle_renewal_date = policy.renewal_date`; `recipient_email` stays empty until approval (WI-031). Inserts use `ON CONFLICT DO NOTHING` on both unique indexes, and a partial unique index allows one `DRAFT` per tenant, so a concurrent refresh and 06:00 run cannot duplicate. The preparer skips tenants whose `access_state` is `READ_ONLY` or `PENDING`. `POST /batches/current/refresh` runs the same preparation for the caller's tenant and returns `{batchId, itemCount}` (`batchId` null when nothing is open). `reminder_item` also gets `first_attempt_at` and `last_attempt_at` (timestamps for WI-033's 24 h retry window and stale-`SENDING` detection; technical fields not listed in design § Entities).

## Acceptance criteria
### AC-1: Eligibility
- Given tenant A (lead time 90 days) with one eligible policy and one policy for each exclusion: status `REMINDER_SENT`, `LOST`, date yesterday, date in 91 days, email `missing`, `bounced`, `complained`, client `objected_at`, address suppressed without `objected_at`, a `SENT` item for the same cycle in an approved batch; and a policy whose earlier item is `BOUNCED`
- When the preparer runs for A
- Then the draft holds exactly the eligible policy and the `BOUNCED` one, each `PROPOSED` with its cycle date
- Verify: `EligibilityTest`, `BatchPreparerIT`

### AC-2: Open-draft rule (ADR-0004 unit tests)
- Given A's open draft with one `PROPOSED` item and one item `REMOVED` (`USER`)
- When the 06:00 run and "Actualiser" run again; then the draft is set `APPROVED` (as WI-031 will) and preparation runs once more
- Then the open draft is unchanged (no duplicate, the removed policy stays out); after approval a new draft is created that holds the removed policy again; a refresh racing the job leaves one draft and no duplicate item
- Verify: `OpenDraftRuleTest`, `BatchPreparerIT` (concurrency case)

### AC-3: Job, switch and tenant isolation
- Given tenants A and B with eligible policies, B read-only, and a tenant C whose preparation throws
- When `batch-preparer` runs at 06:00 Paris, and again with `BATCH_PREPARER_ENABLED=false`
- Then A gets its items in its own transaction, B and C get none and C's failure does not affect A, no item of A references a row of B; with the switch off nothing runs
- Verify: `BatchPreparerJobIT` (T-008 case)

### AC-4: Refresh endpoint and access
- Given an Admin and a Member of A, an Operator without and with a grant, an anonymous caller, and A switched to `READ_ONLY`
- When each calls `POST /api/v1/batches/current/refresh`
- Then Admin and Member get `{batchId, itemCount}`; both Operators get `403`, anonymous `401`; in read-only the call gets `409 ACCOUNT_READ_ONLY` and adds nothing
- Verify: `BatchRefreshIT` (cross-tenant registry entry); `RoleMatrixTest` rows

### AC-5: Schema and cascade
- Given the migrated database
- When `SchemaTest` runs, and a client of A with a `PROPOSED` item is deleted
- Then both tables carry the grant-clause policy, the three unique indexes exist, and the client's items are deleted with it
- Verify: `SchemaTest`; `ReminderCascadeIT`

## Files / components
- `V029_1__reminder.sql` — `reminder_batch`, `reminder_item` (design fields plus the two attempt timestamps; FKs to batch, policy and client `ON DELETE CASCADE`; the three unique indexes; grant-clause policies), grants, `-- DOWN:` block.
- `rd/reminders/batch/` — batch and item entities, repositories, state and reason enums.
- `rd/reminders/preparation/` — `BatchPreparer` (eligibility query, open-draft insert), job bean, refresh controller.
- `backend/src/test/java/rd/reminders/preparation/` — tests above, registry entries, role rows.

## Out of scope
- Viewing, removing and previewing items (WI-030); approval and validity checks (WI-031); the batch screen and its "Actualiser" button (WI-030); the NFR-026 load test (WI-047).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.

## Rollback
Revert and run the `-- DOWN:` block of `V029_1` (drops both tables); only staging fake data exists and nothing has been sent. Under 15 minutes.
