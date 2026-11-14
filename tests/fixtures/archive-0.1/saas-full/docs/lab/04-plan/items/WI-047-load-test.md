---
id: WI-047
type: work-item
status: draft
version: 0.1
depends_on: [WI-024, WI-025, WI-026, WI-030, WI-041, nfr, design, ux, ADR-0009]
last_updated: 2026-10-17
profile: saas
epic: EP-10
traces: [NFR-026, NFR-016]
kind: new
execution: todo
risk_flags: []
files: [loadtest/, deploy/staging/seed/, deploy/staging/time-export.sh]
size: M
---

# WI-047: Load-test the top actions on the NFR-026 dataset and time the export

## Goal
On staging, with the NFR-026 dataset, a Gatling report shows whether the pipeline, at-risk list, batch preparation and preview, and import preview meet their targets, and the `export-tenant` run for 10,000 policies is timed against 2 minutes.

## Context
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-026 (5,000 policies: pipeline p95 ≤ 1 s; batch preparation and preview p95 ≤ 2 s for 300 reminders; import preview of 5,000 rows ≤ 30 s), NFR-016 (export ≤ 2 min for 10,000 policies).
- [design § Verification strategy](../../03-design/design.md#verification-strategy) — NFR-026 row (Gatling, production-sized instance, staging, Gatling report); NFR-014/NFR-016 row (export timed on staging); [§ Pipeline and at-risk](../../03-design/design.md#pipeline-and-at-risk) — at-risk design target p95 ≤ 1 s at 5,000 policies.
- [design § Environments](../../03-design/design.md#environments) — staging is BASIC2-A2C-4G + DB-DEV-S like production, generated fake data (the NFR-026 dataset plus a second tenant), email to GreenMail; [ADR-0009 Consequences](../../decisions/ADR-0009-environments-backup-restore.md#consequences) — seeded by a generator, deleted afterwards.
- [design § Operating cost additions](../../03-design/design.md#operating-cost-additions) — ≈ 5 seats per pilot (basis for 5 concurrent users).
- [ux.md Flow 3](../../03-design/ux.md#flow-3--import-a-spreadsheet) and UX-05 — import preview ≤ 30 s.
- [WI-002](WI-002-staging-deploy-pipeline.md) — `deploy/staging.sh`; [WI-012](WI-012-invitation-acceptance-sign-in.md) — `e2e/support/session.ts`; [WI-023](WI-023-import-upload-mapping.md), [WI-024](WI-024-import-preview-commit.md) — import endpoints; [WI-025](WI-025-monthly-pipeline.md), [WI-026](WI-026-at-risk-list.md) — read endpoints; [WI-029](WI-029-batch-preparation.md), [WI-030](WI-030-batch-review-preview.md) — refresh and preview; [WI-041](WI-041-export-tenant-script.md) — `export-tenant`.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — E2E sign-in helper, App CLI, API conventions and errors.
- Planner decisions: `deploy/staging/seed/` creates two tenants through the API with the sign-in helper (Operator creates, Admin accepts and accepts the DPA), then bulk-inserts fake clients and policies as `rd_owner`: tenant A 5,000 policies, ≥ 300 of them "to do" inside the lead time with `ok` emails; tenant B 10,000 policies with reminder history; it also writes a 5,000-row import file in the ADR-0007 format. Gatling (Java DSL, in `loadtest/`) reuses a session cookie produced by the helper and runs 5 concurrent users for 5 minutes on `GET /pipeline`, a month list, `GET /at-risk` and the preview of the 300 draft items. `loadtest/prepare-timing.sh` times 20 runs of `POST /batches/current/refresh` on a fresh draft (the draft deleted as `rd_owner` between runs, staging only). The import preview is timed from upload to preview answer. `deploy/staging/time-export.sh` runs `export-tenant` for B and prints the duration and row counts. Each threshold fails its run; a miss is logged in `deferred.md` and reported, not fixed here.

## Acceptance criteria
### AC-1: Dataset
- Given staging up through `deploy/staging.sh up`
- When the seed runs
- Then tenant A holds 5,000 policies with ≥ 300 eligible for a batch, tenant B 10,000 policies, all fake; the 5,000-row file exists; only counts are printed
- Verify: seed output and SQL counts in evidence

### AC-2: Pipeline and at-risk list
- Given the dataset and 5 concurrent users
- When the Gatling read simulation runs for 5 minutes
- Then pipeline, month list and at-risk p95 are ≤ 1 s with no failed request
- Verify: `cd loadtest && ./mvnw gatling:test -Dsimulation=ReadPaths`; report in `docs/lab/evidence/`

### AC-3: Batch preparation and preview
- Given tenant A with 300 eligible policies
- When `prepare-timing.sh` runs and the preview simulation runs over the 300 items
- Then preparation p95 and preview p95 are each ≤ 2 s
- Verify: script output; Gatling report in evidence

### AC-4: Import preview
- Given the 5,000-row file
- When it is uploaded, mapped and previewed three times
- Then each preview answers within 30 s
- Verify: `cd loadtest && ./mvnw gatling:test -Dsimulation=ImportPreview`; report in evidence

### AC-5: Export timing (NFR-016)
- Given tenant B
- When `deploy/staging/time-export.sh` runs
- Then `export-tenant` completes within 2 minutes and the archive's `policies.csv` holds 10,000 rows
- Verify: script output in evidence

## Files / components
- `loadtest/` — Gatling project, simulations, `prepare-timing.sh`, session setup with the helper.
- `deploy/staging/seed/` — dataset generator.
- `deploy/staging/time-export.sh` — export timing.

## Out of scope
- Fixing a missed target (a new item through the owner); the deferred 10× test (NFR-034); production load.

## Verification
1. `deploy/staging.sh up`, deploy the tag, run the seed.
2. AC-2 – AC-5 commands — every threshold met; reports in evidence.
3. `deploy/staging.sh down` — staging gone.

## Rollback
Staging only, fake data: `deploy/staging.sh down` removes everything; revert the commit to drop the scripts. Under 15 minutes.
