---
id: WI-045
type: work-item
status: draft
version: 0.1
depends_on: [WI-008, WI-014, WI-032, WI-037, WI-042, WI-043, WI-044, nfr, design, ADR-0002, ADR-0009, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-10
traces: [NFR-025, NFR-014, NFR-016, NFR-039, NFR-002, NFR-001]
kind: new
execution: todo
risk_flags: [irreversible, personal-data, intent-gap]
files: [backend/src/main/java/rd/jobs/journal/, backend/src/main/java/rd/platform/cli/, ops/backup-env.sh, ops/restore/, docs/runbooks/, backend/src/test/java/rd/jobs/journal/, backend/src/test/java/rd/ops/]
size: M
---

# WI-045: Add `replay-journal`, the encrypted `.env` copy and the restore runbooks

## Goal
After a restore, `replay-journal` re-applies every objection, client deletion, tenant deletion and user removal newer than the backup; an `age`-encrypted `.env` copy sits in the second region; and two timed runbooks with a verification script take the owner from a backup to a safe, paused start.

## Context
- [ADR-0009 Consequences](../../decisions/ADR-0009-environments-backup-restore.md#consequences) — runbooks (1) corruption and (2) region loss; post-restore steps (a)–(d) in order; `replay-journal --since <backup time>`; `backup-env` (`age` to the owner's key, `secrets/` keeping the last 5 versions, offline copy, re-run at every rotation, checked in even quarters); quarterly alternation, dry-run steps, the test-record contents; personal DB account and the NFR-039 log.
- [design § Backup and restore](../../03-design/design.md#backup-and-restore) — RTO 8 business hours; [§ Deployment](../../03-design/design.md#deployment) — app CLIs as one-off containers; [§ Secrets and keys](../../03-design/design.md#secrets-and-keys) — why the `.env` copy matters.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — CLIs run as `rd_app` under RLS.
- [design § Assumptions](../../03-design/design.md#assumptions) — A-026; [WI-037](WI-037-reconcile-sends.md)'s open point decides the log source `reconcile-sends` uses in step (c).
- [WI-008](WI-008-journal-jobs-storage.md) — journal entry format, `KeyRing`; [WI-044](WI-044-retention-file-cleanup.md) — `ObjectStorage.list`; [WI-032](WI-032-objection-page.md) — objection effects; [WI-020](WI-020-clients.md) — client deletion; [WI-014](WI-014-user-management-admin-change-email.md) — user removal; [WI-042](WI-042-closure-deletion.md) — `TenantDeletion`; [WI-037](WI-037-reconcile-sends.md) — `CliRunner`, `reconcile-sends`, paused start; [WI-036](WI-036-deliverability-pauses.md) — account-wide pause in the console; [WI-043](WI-043-ops-jobs-heartbeats.md) — `ops` image.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-022, T-029, T-058, T-059.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — App CLI, Ops image, Object listing, Tenant deletion, Privacy journal, Suppression hash, Item removal, Session revocation, Config keys, Test registries.
- Planner decisions: `replay-journal --since <ISO time> [--dry-run]` lists every `journal/` object, decrypts it, keeps entries whose `at` is after `--since` and applies them in `at` order, each in its own transaction under the entry's tenant (scope `system`): `objection` → suppression row with the same `key_id` and HMAC if absent, that tenant's clients whose address matches marked objected, their `PROPOSED`/`QUEUED` items removed (`OBJECTED`); `client_deleted` → the client deleted if present; `user_removed` → the user `removed`, sessions revoked; `tenant_deleted` → `TenantDeletion.delete` unless already `DELETED`. Re-applying is harmless; output is counts per kind; no `--since` → exit 2. `backup-env.sh` runs as `docker compose run --rm -v /opt/renewaldesk/.env:/run/env/.env:ro ops backup-env`, uploads `secrets/env-<timestamp>.age`, then deletes all but the 5 newest. `ops/restore/verify.sh <db-url>` prints row counts per table, a checksum of a fixed ID-ordered sample and the result of a smoke start (read-only state, sending paused). `docs/runbooks/` holds `restore-1-snapshot.md`, `restore-2-region-loss.md` and `post-restore.md` (steps (a)–(d) with exact commands, the dry-run variant, the record template), each with a timing table against the RTO.

## Acceptance criteria
### AC-1: Replay
- Given journal objects in MinIO for tenants A and B — an objection, a client deletion, a user removal, a tenant deletion — dated before and after `--since`, and a database holding the state before all of them
- When `replay-journal --since <t>` runs, then again; and on a fresh copy with `--dry-run`
- Then only entries after `t` apply, each in its own tenant: the objected address is suppressed and its queued items removed, the client and the tenant are deleted, the user is removed and signed out; the second run changes nothing; the dry run changes nothing and prints the same counts
- Verify: `ReplayJournalIT` (cross-tenant case)

### AC-2: Post-restore steps keep privacy and at-most-once (T-058)
- Given a database copy taken before an objection, a client deletion and a sent reminder, with the journal and a stub provider log
- When the steps run in order: paused start, `replay-journal`, `reconcile-sends`, pause lifted and jobs on
- Then the objected client is never prepared again, the deleted client stays deleted, and the sent reminder is not sent again
- Verify: `RestoreStepsIT` with GreenMail

### AC-3: `.env` copy (T-059)
- Given a test `.env`, a test `age` key pair and MinIO
- When `backup-env` runs six times
- Then each upload decrypts with the private key to the exact file, only the 5 newest remain, and nothing from the file is printed
- Verify: `BackupEnvIT` (runs the `ops` image)

### AC-4: Runbooks rehearsed on staging
- Given staging up with the seeded dataset and a snapshot
- When the owner follows runbook 1 into a new staging database, runs the post-restore steps in dry-run mode and `verify.sh`, timing each step
- Then every command works as written, `verify.sh` prints counts, checksum and the smoke-start result, and the total fits 8 business hours; runbook 2 is walked through step by step against ADR-0009
- Verify: rehearsal record in `docs/lab/evidence/` (manual-check)

## Files / components
- `rd/jobs/journal/` — `ReplayJournalCommand`; `rd/platform/cli/` — register `replay-journal`.
- `ops/backup-env.sh` — encrypted `.env` copy; `ops/restore/` — `verify.sh`.
- `docs/runbooks/` — the three runbooks.
- `backend/src/test/java/rd/jobs/journal/`, `backend/src/test/java/rd/ops/` — tests above.

## Out of scope
- The production restore test itself and its NFR-039 notice (owner, quarterly; the pre-launch one is an MS-03 release criterion); the `reconcile-sends` log source (WI-037's open point); bucket rules (WI-046).

## Verification
1. `cd backend && ./mvnw verify` — tests above green.
2. Staging rehearsal of AC-4 — record in evidence.

## Rollback
Revert the commit; the CLI and scripts run only by hand. A replay already applied only re-applies privacy events and is not undone. Extra `secrets/` objects can be deleted in the console. Under 10 minutes.
