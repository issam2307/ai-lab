---
id: WI-044
type: work-item
status: draft
version: 0.1
depends_on: [WI-014, WI-024, WI-035, WI-041, nfr, design, ADR-0002, ADR-0007, ADR-0012, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-10
traces: [NFR-036, NFR-040, NFR-015, NFR-001]
kind: new
execution: todo
risk_flags: [irreversible, personal-data]
files: [backend/src/main/resources/db/migration/V044_1__retention.sql, backend/src/main/java/rd/jobs/retention/, backend/src/main/java/rd/jobs/cleanup/, backend/src/main/java/rd/platform/storage/ObjectStorage.java, backend/src/test/java/rd/jobs/]
size: S
---

# WI-044: Purge expired events, tokens and removed users, and delete finished import files and old exports

## Goal
The daily `retention` job removes email events after 35 days, expired tokens and invitations, old import metadata and the personal data of users removed more than 30 days ago, and the hourly `file-cleanup` job deletes finished or day-old import files and export archives older than 7 days, each tenant under its own context.

## Context
- [design § Background jobs](../../03-design/design.md#background-jobs) — `retention` daily 04:00 (`email_event` and `unmatched_email_event` > 35 days, expired tokens and invitations, removed users > 30 days); `file-cleanup` hourly (import files older than 24 h or finished, export archives older than 7 days).
- [design § Entities](../../03-design/design.md#entities) — retention column: `invitation` and `password_reset` 7 days after expiry, `import_job` metadata 30 days, removed users after 30 days, events 35 days.
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-040 (import files deleted at commit or cancel, ≤ 24 h; exports 7 days), NFR-036.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — jobs per tenant under RLS; storage keys rebuilt server-side from the context.
- [ADR-0007 Consequences](../../decisions/ADR-0007-import-pipeline.md#consequences) — import file lifecycle; [ADR-0012 Consequences](../../decisions/ADR-0012-operator-data-return-export.md#consequences) — archives deleted after 7 days by the bucket rule and `file-cleanup`.
- [WI-023](WI-023-import-upload-mapping.md) — `EXPIRED` at 24 h; [WI-008](WI-008-journal-jobs-storage.md) — `ObjectStorage`, `TenantJobRunner`; [WI-014](WI-014-user-management-admin-change-email.md) — removal sets `removed`; [WI-035](WI-035-brevo-events-bounces.md) — event tables; [WI-041](WI-041-export-tenant-script.md) — export keys.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-008, T-009.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Object listing (defined here), Object storage keys, Background jobs, Migration naming, Test registries.
- Planner decisions: both jobs run per tenant through `TenantJobRunner`; `unmatched_email_event` is purged in one global step. Retention deletes events whose `occurred_at` is over 35 days old, `invitation` and `password_reset` rows whose `expires_at` is over 7 days past, and `import_job` rows over 30 days old. `V044_1` adds `app_user.removed_at`, set by a trigger when the status becomes `removed` (users already removed get the migration time). Thirty days after `removed_at`, the user's `recovery_code` rows are deleted and its personal fields erased in place — email set to `<user_id>@supprime.invalid`, password hash, TOTP secret and last sign-in cleared — so batches, outcomes, imports, grants and audit rows that refer to the user stay valid (reported as an owner decision). File cleanup deletes the object of each job in `COMMITTED`, `CANCELLED` or `EXPIRED`, and of each unfinished job older than 24 h (set `EXPIRED`); a missing object is not an error. It lists the tenant's `exports/` and deletes objects older than 7 days.

## Acceptance criteria
### AC-1: Retention purge
- Given tenants A and B with events 34 and 36 days old, unmatched events of both ages, invitations and reset tokens expired 6 and 8 days ago, and `import_job` rows 29 and 31 days old
- When `retention` runs twice
- Then only the older rows are gone, each tenant handled under its own context; the second run changes nothing
- Verify: `RetentionJobIT`

### AC-2: Removed users
- Given users of A removed 29 and 31 days ago, the second referenced by a batch approval and an outcome, and an active user
- When `retention` runs
- Then the 31-day user's email, password hash, TOTP secret and recovery codes are gone, its references and audit rows remain, and `auth_lookup` no longer finds its old address; the others are unchanged; `removed_at` was set by the trigger
- Verify: `RemovedUserRetentionIT`

### AC-3: Import files
- Given MinIO objects of A for jobs committed, cancelled, uploaded 23 h and 25 h ago, and a job of B
- When `file-cleanup` runs
- Then the finished and 25-h objects are deleted and that job is `EXPIRED`, the 23-h object stays, B's objects are handled only in B's run
- Verify: `ImportFileCleanupIT` (cross-tenant case)

### AC-4: Export archives and listing
- Given A's archives aged 6 and 8 days and B's archive aged 8 days
- When `file-cleanup` runs under A, then under B
- Then each run deletes only its tenant's 8-day archive; `ObjectStorage.list` builds the tenant prefix from the context and takes no tenant argument
- Verify: `ExportCleanupIT`; `ObjectStorageIT` list cases

## Files / components
- `V044_1__retention.sql` — `removed_at`, trigger, `-- DOWN:` block.
- `rd/jobs/retention/` — `RetentionJob`.
- `rd/jobs/cleanup/` — `FileCleanupJob`.
- `rd/platform/storage/ObjectStorage.java` — `list(area, prefix)`.
- `backend/src/test/java/rd/jobs/` — tests above.

## Out of scope
- Tenant deletion (WI-042); audit purge (WI-043); bucket lifecycle rules (WI-046); the journal's own expiry (bucket rule, WI-046).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest` green.

## Rollback
Revert and run the `-- DOWN:` block of `V044_1` (drops the trigger and the column). Rows and files already purged are gone by design and come back only from backups that still hold them. Under 15 minutes.
