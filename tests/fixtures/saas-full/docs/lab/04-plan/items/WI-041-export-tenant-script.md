---
id: WI-041
type: work-item
status: draft
version: 0.1
depends_on: [WI-007, WI-024, WI-033, WI-037, brief, nfr, design, ADR-0002, ADR-0007, ADR-0012, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-09
traces: [R-019, NFR-016, NFR-039, NFR-040, NFR-007, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/java/rd/export/, backend/src/main/java/rd/platform/cli/, backend/pom.xml, backend/src/test/java/rd/export/]
size: S
---

# WI-041: Add the `export-tenant` script for verified data-return requests

## Goal
The Operator runs `export-tenant` for one brokerage and gets an AES-256 zip of its clients, policies and reminder history, read under RLS, stored under the tenant's export prefix, with a presigned link and a one-time password printed once and an audit event the Admins see.

## Context
- [ADR-0012 Consequences](../../decisions/ADR-0012-operator-data-return-export.md#consequences) — command `export-tenant --tenant <uuid> --request <support-thread-ref> --operator <operator-email>`; `TenantContext(scope=system, tenant)`; refuses a missing, unknown or deleted tenant; never `rd_owner`; `clients.csv`, `policies.csv`, `reminders.csv`, C-10 fields and reminder history only; AES-256 zip, random password ≥ 16 characters, streamed to `tenants/<id>/exports/<run-id>.zip`; password and presigned link to the terminal only, never logs; `DATA_RETURN_EXPORT` with request reference, row counts, object key and Operator; the tests.
- [design § Data-return export](../../03-design/design.md#data-return-export) — the Operator's procedure around the run (call-back, delivery, access log); ≤ 2 min for 10,000 policies (timed in WI-047).
- [ADR-0007 Consequences](../../decisions/ADR-0007-import-pipeline.md#consequences) — CSV: UTF-8 with BOM, `;`, cells starting with `= + - @`, tab or CR prefixed with `'`.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — export-script row (T-062); `OperatorAuditWriter` lands in the export tenant.
- [design § Entities](../../03-design/design.md#entities) — `client`, `policy`, `reminder_batch`, `reminder_item` fields.
- [WI-037](WI-037-reconcile-sends.md) — `CliRunner`, `CliCommand`; [WI-024](WI-024-import-preview-commit.md) — CSV writer in `rd/platform/csv/`; [WI-008](WI-008-journal-jobs-storage.md) — `ObjectStorage` (export key, presign); [WI-007](WI-007-audit-trail-core.md) — `AuditMeta` request reference and object key.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-009, T-017, T-023, T-060, T-062.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — App CLI (the export's printed link and password are its one output exception), CSV format, Object storage keys, Audit writers, Late audit actions (`DATA_RETURN_EXPORT`; label in WI-039), TenantContext sources, Build dependencies, Test registries.
- Planner decisions: zip4j writes the AES-256 zip (added to `pom.xml` as the Build dependencies contract allows). Columns, French headers — `clients.csv`: identifiant, nom, e-mail, statut e-mail, téléphone, adresse ligne 1, adresse ligne 2, code postal, ville, opposition le; `policies.csv`: identifiant, identifiant client, assureur, type de contrat, numéro de police, échéance, durée (mois), prime, statut; `reminders.csv`: identifiant, identifiant police, identifiant client, lot, approuvé le, échéance concernée, destinataire, état, motif de retrait, envoyé le. Dates `jj/mm/aaaa`, premiums `1234,56`. `--operator` must name an `operator_user` (its ID is the actor), else exit 2; a tenant in `PENDING` gives empty files. The presigned link is valid 7 days, or the store's maximum, printed with its end. Password and link go straight to standard output, never through the logger. Rows are streamed, never loaded in full.

## Acceptance criteria
### AC-1: Content under RLS (T-062)
- Given tenants A and B with clients (one objected, one named `=SUM(1)`), policies, and sent and removed reminder items
- When `export-tenant --tenant <A> --request R-1 --operator <op>` runs
- Then the archive opens with the printed password and holds the three CSVs with every row of A and none of B, in the planner columns, the formula cell prefixed, UTF-8 BOM and `;`
- Verify: `ExportTenantIT` (decrypts with zip4j, compares with A's rows)

### AC-2: Refusals
- Given no `--tenant`, an unknown UUID, a tenant in `DELETED`, and an unknown Operator email
- When each run starts
- Then each exits 2 with a usage or refusal line, writes no object and no audit row
- Verify: `ExportTenantRefusalIT`

### AC-3: Storage, link and secrecy
- Given a run for A against MinIO
- When it completes
- Then the object is at `tenants/<A>/exports/<run-id>.zip`, the printed link downloads it, the password has ≥ 16 random characters, neither password nor link is in the captured logs, and the connection's `current_user` is `rd_app`
- Verify: `ExportStorageIT` (log capture)

### AC-4: Audit event
- Given the run of AC-1
- When A's and B's logs are read
- Then A has one `DATA_RETURN_EXPORT` row (actor the Operator, request reference, row counts per file, object key) and B none
- Verify: `ExportAuditIT` (T-054 case)

## Files / components
- `rd/export/` — `ExportTenantCommand`, the three CSV builders, zip writer.
- `rd/platform/cli/` — register `export-tenant` with the runner.
- `backend/pom.xml` — zip4j.
- `backend/src/test/java/rd/export/` — tests above.

## Out of scope
- The staging timing (WI-047); deletion after 7 days (WI-044's `file-cleanup`, WI-046's bucket rule); the call-back, the delivery email and the access-log entry (Operator procedure, ADR-0012); the French label (WI-039).

## Verification
1. `cd backend && ./mvnw verify` — tests above green.
2. Local Compose: `docker compose run --rm app export-tenant --tenant <seeded id> --request TEST --operator <op>` — counts, link and password printed; output (password redacted) in evidence.

## Rollback
Revert the commit; the command only runs by hand. An archive already written expires within 7 days and can be deleted at once in the storage console. Under 10 minutes.
