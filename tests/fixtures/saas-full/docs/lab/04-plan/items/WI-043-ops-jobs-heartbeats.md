---
id: WI-043
type: work-item
status: draft
version: 0.1
depends_on: [WI-006, WI-007, WI-009, WI-027, WI-036, design, ADR-0002, ADR-0008, ADR-0009, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-10
traces: [NFR-025, NFR-007, NFR-036, NFR-029, NFR-008]
kind: new
execution: todo
risk_flags: [irreversible, personal-data, external-party]
files: [backend/src/main/resources/db/migration/V043_1__ops_heartbeat.sql, ops/, deploy/compose.yml, .github/workflows/deploy.yml, backend/src/main/java/rd/platform/observability/, backend/src/main/java/rd/sending/deliverability/, backend/src/test/java/rd/ops/]
size: M
---

# WI-043: Run the weekly dump, the audit purge and their heartbeats from the `ops` container

## Goal
An `ops` container running as `rd_owner` uploads an `age`-encrypted weekly dump to the second-region bucket, purges audit rows older than 12 months daily, records each success in `ops_heartbeat`, and the owner is alerted when either job goes stale.

## Context
- [design § Components](../../03-design/design.md#components) — `ops` container (`rd_owner`): weekly encrypted dump, daily audit purge, `.env` copy, one-off seed and Operator reset.
- [design § Background jobs](../../03-design/design.md#background-jobs) — audit-purge daily 04:30, weekly-dump Sunday 02:00, from the container's cron as `rd_owner`, writing `ops_heartbeat`; the deliverability-evaluator raises the stale-heartbeat alert.
- [ADR-0009 Consequences](../../decisions/ADR-0009-environments-backup-restore.md#consequences) — `pg_dump -Fc` as `rd_owner`, `age` to the owner's offline public key, second-region bucket with a 30-day lifecycle (A-021); alert when the dump has not succeeded for 8 days or the purge for 2 days.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — purge `DELETE … WHERE at < now() - interval '12 months'` on both audit tables as `rd_owner`; RLS not forced so `rd_owner` can dump; the purge test.
- [design § Monitoring and alerts](../../03-design/design.md#monitoring-and-alerts) — `/health/alerts` `ALERT` while any alert is active, Sentry event tagged `alert`; [§ Entities](../../03-design/design.md#entities) — `ops_heartbeat (job, last_success_at)`, non-tenant.
- [design § Secrets and keys](../../03-design/design.md#secrets-and-keys) — `DB_OWNER_PASSWORD` only for `ops` and `migrate`; the `age` public key. [ADR-0008 Consequences](../../decisions/ADR-0008-code-hosting-ci-supply-chain.md#consequences) — images built once per tag, scanned, pushed to the registry.
- [WI-006](WI-006-error-tracking-alerts.md) — `OwnerAlerts`, `/health/alerts`; [WI-036](WI-036-deliverability-pauses.md) — the evaluator's 15-minute run; [WI-009](WI-009-sign-in-core-operator-accounts.md) — `ops/operator-account.sh`; [WI-027](WI-027-suppression-seed.md) — `ops/suppression-seed/`; [WI-002](WI-002-staging-deploy-pipeline.md) — `deploy/compose.yml`, `deploy.yml`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-022, T-028, T-029.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Ops image (defined here), Owner alert, Config keys (`DB_OWNER_PASSWORD`, `BACKUP_S3_ENDPOINT`, `BACKUP_S3_REGION`, `BACKUP_BUCKET`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `AGE_PUBLIC_KEY`), Migration naming, Test registries.
- Planner decisions: `ops/Dockerfile` builds on the PostgreSQL client at the production major version with `age`, an S3 CLI and `cron`, `TZ=Europe/Paris`, and copies the whole `ops/` tree; `deploy.yml` builds, scans and pushes it with the app's tag. Dump key `dumps/<yyyy-mm-dd>.dump.age` in `BACKUP_BUCKET`, with the S3 keys of the Config keys row. The purge statements live in `ops/jobs/audit-purge.sql`, which the test runs. A job writes `ops_heartbeat` only after success (upload confirmed, purge committed); a failure exits non-zero and writes nothing; output holds counts and sizes only. `V043_1` creates the table with rows for `weekly-dump` and `audit-purge` stamped at migration time; `rd_owner` writes, `rd_app` has SELECT only. Each evaluator run calls `HeartbeatCheck`; `/health/alerts` is `ALERT` while a heartbeat is stale (condition-based, so this alert needs no clear action and WI-006's open point does not apply to it); one Sentry event tagged `alert` is sent when a heartbeat turns stale.

## Acceptance criteria
### AC-1: Weekly dump
- Given the built `ops` image, a Testcontainers database with tenants A and B, MinIO as the backup bucket and a test `age` key pair
- When `weekly-dump` runs, and in a second case the upload fails
- Then one object `dumps/<date>.dump.age` exists that decrypts with the test private key into a dump `pg_restore --list` reads with both tenants' tables; the heartbeat moves; the failed run exits non-zero and leaves the heartbeat unchanged; no row content is printed
- Verify: `WeeklyDumpIT` (runs the image)

### AC-2: Audit purge
- Given `audit_event` rows of A and B and `operator_audit_event` rows aged 11 and 13 months
- When `audit-purge` runs as `rd_owner`, and its SQL is tried as `rd_app`
- Then only the 13-month rows are gone from both tables and the heartbeat moves; as `rd_app` the statements fail with a permission error
- Verify: `AuditPurgeIT`

### AC-3: Stale-heartbeat alert
- Given heartbeats fresh; then `weekly-dump` 8 days and 1 minute old; then `audit-purge` 2 days and 1 minute old; then both fresh
- When the evaluator runs and `/health/alerts` is called after each step
- Then it answers `OK`, `ALERT` with one Sentry event tagged `alert`, `ALERT` with one more event, then `OK`; the body holds `OK` or `ALERT` only
- Verify: `HeartbeatAlertIT`

### AC-4: Service, schedule and packaged scripts
- Given `deploy/compose.yml` on local Compose and a pushed tag
- When the `ops` service starts, its crontab is listed and `docker compose run --rm ops ls -R /ops` runs; `deploy.yml` runs for the tag
- Then the service connects as `rd_owner`, exposes no port, carries the two schedules in Europe/Paris and holds `operator-account.sh` and `suppression-seed/`; the workflow pushes an `ops` image with the same tag after the Trivy gate
- Verify: `OpsImageTest` (crontab lines, file list); manual run on local Compose and workflow log in evidence

## Files / components
- `V043_1__ops_heartbeat.sql` — `ops_heartbeat`, seed rows, grants, `-- DOWN:` block.
- `ops/` — `Dockerfile`, `crontab`, `jobs/` (`weekly-dump.sh`, `audit-purge.sh`, `audit-purge.sql`, heartbeat helper); existing scripts unchanged.
- `deploy/compose.yml` — `ops` service with the `rd_owner` and backup settings.
- `.github/workflows/deploy.yml` — build, scan and push the `ops` image.
- `rd/platform/observability/` — `HeartbeatCheck`, stale heartbeats in `/health/alerts`.
- `rd/sending/deliverability/` — the evaluator run calls `HeartbeatCheck`.
- `backend/src/test/java/rd/ops/` — tests above.

## Out of scope
- `backup-env` and the restore runbooks (WI-045); the second-region bucket, its lifecycle rule and UptimeRobot (WI-046); the `.env` values on the server (owner).

## Verification
1. `cd backend && ./mvnw verify` — tests above green.
2. Local Compose: `docker compose up ops`, crontab listing, file list — output in evidence.

## Rollback
Revert, stop the `ops` service and run the `-- DOWN:` block of `V043_1`. Audit rows already purged are older than 12 months and gone by design; dumps already uploaded expire after 30 days. Under 15 minutes.
