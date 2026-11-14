---
id: WI-008
type: work-item
status: draft
version: 0.1
depends_on: [WI-005, design, ADR-0002, ADR-0004, ADR-0009]
last_updated: 2026-10-17
profile: saas
epic: EP-01
traces: [NFR-014, NFR-016, NFR-001, NFR-040]
kind: new
execution: todo
risk_flags: [external-party, personal-data]
files: [backend/src/main/resources/db/migration/V008_1__journal_shedlock.sql, backend/src/main/java/rd/jobs/JobsConfig.java, backend/src/main/java/rd/jobs/TenantJobRunner.java, backend/src/main/java/rd/jobs/journal/, backend/src/main/java/rd/platform/storage/ObjectStorage.java, backend/src/main/java/rd/platform/crypto/KeyRing.java, backend/pom.xml, backend/src/test/java/rd/jobs/]
size: M
---

# WI-008: Add the privacy journal, tenant-safe job scheduling and the object-storage adapter

## Goal
Jobs run once across instances and per tenant in their own transaction, privacy events are journalled in the same transaction and shipped encrypted to the second region, and tenant files are stored under server-built, encrypted keys.

## Context
- [design § Background jobs](../../03-design/design.md#background-jobs) — Europe/Paris, ShedLock, idempotent; `journal-shipper` every minute.
- [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — every periodic job iterates tenants with `app.scope=system`, one transaction per tenant.
- [ADR-0009 Consequences](../../decisions/ADR-0009-environments-backup-restore.md#consequences) — privacy journal: kinds, content (IDs, HMAC + key ID), one AES-GCM object per entry under `journal/` in the second-region bucket, outbox row deleted after upload.
- [design § Entities](../../03-design/design.md#entities) — `journal_outbox` and `shedlock` fields; file key formats.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — storage keys prefixed `tenants/<tenant_id>/…`, always rebuilt server-side.
- [design § Secrets and keys](../../03-design/design.md#secrets-and-keys) — `FILE_ENCRYPTION_KEY`, 256-bit, key ID stored with each ciphertext.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Background jobs, Privacy journal, Object storage keys (all defined here), Config keys (key format), Integration test base (MinIO joins here).
- Planner decisions: MinIO (Testcontainers) stands in for Scaleway S3 in tests; the S3 client library is added to `pom.xml`.

## Acceptance criteria
### AC-1: Tenant-safe job runner
- Given tenants A and B and two scheduler instances
- When a job runs through `TenantJobRunner`
- Then the body runs once per tenant in its own transaction with scope `system` and that tenant, a failure in A does not roll back B, and ShedLock lets only one instance run it
- Verify: `TenantJobRunnerIT`

### AC-2: Journal written with the business change
- Given a transaction that calls `JournalWriter` with a kind and IDs (or HMAC + key ID)
- When it commits, and in a second case rolls back
- Then the `journal_outbox` row exists, then does not; the API accepts only the four kinds and typed IDs or HMACs
- Verify: `JournalWriterIT`

### AC-3: Journal shipped encrypted
- Given outbox rows
- When `journal-shipper` runs
- Then each row becomes one AES-GCM object (key ID stored) under `journal/` in `BACKUP_BUCKET` and the row is deleted; a failed upload keeps the row
- Verify: `JournalShipperIT` with MinIO (decrypt and compare; upload-failure case)

### AC-4: Server-built, encrypted object keys
- Given `TenantContext` for tenant A
- When a file is stored, read and presigned through `ObjectStorage`
- Then the key is `tenants/<A>/imports/<job>.enc` or `tenants/<A>/exports/<run>.zip` built from the context (no caller-supplied tenant), import files round-trip through AES-GCM with their key ID, and under tenant B the same job ID finds nothing
- Verify: `ObjectStorageIT` with MinIO; `KeyRingTest` (current key encrypts, older key IDs still decrypt)

## Files / components
- `V008_1__journal_shedlock.sql` — `journal_outbox`, `shedlock`, grants.
- `rd/jobs/JobsConfig.java` — scheduling, ShedLock, Europe/Paris.
- `rd/jobs/TenantJobRunner.java` — per-tenant iteration.
- `rd/jobs/journal/` — `JournalWriter`, `JournalShipper`.
- `rd/platform/storage/ObjectStorage.java` — S3 adapter, key builder, presign.
- `rd/platform/crypto/KeyRing.java` — AES-GCM with key IDs from the key settings.
- `backend/pom.xml` — S3 client.
- `backend/src/test/java/rd/jobs/` — tests above (storage tests included).

## Out of scope
- Bucket lifecycle rules (WI-002 staging, WI-046 production); `replay-journal` (WI-045); file cleanup (WI-044); the writers of each journal kind (WI-014, WI-020, WI-032, WI-042).

## Verification
1. `cd backend && ./mvnw verify` — the tests above and `SchemaTest` green.

## Rollback
Revert and run the `-- DOWN:` block of `V008_1`; the shipper stops with the revert. Journal objects in the backup bucket hold IDs and HMACs only and expire after 30 days. Under 15 minutes.
