---
id: WI-024
type: work-item
status: draft
version: 0.1
depends_on: [WI-016, WI-023, brief, nfr, design, ux, ADR-0002, ADR-0007, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-05
traces: [R-006, R-007, NFR-033, NFR-013, NFR-023, NFR-040, NFR-010, NFR-007, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, intent-gap]
files: [backend/src/main/java/rd/importing/rows/, backend/src/main/java/rd/importing/commit/, backend/src/main/java/rd/platform/csv/, frontend/src/app/broker/import/, frontend/src/app/broker/audit/action-labels.ts, e2e/tests/flow-03-import.spec.ts, backend/src/test/java/rd/importing/, backend/src/test/resources/import/]
size: M
---

# WI-024: Preview the import, download rejected rows and commit

## Goal
A user sees every row that will be imported, flagged or rejected with its reason, downloads the flagged and rejected rows, and commits the import into the book under the tenant context, with an audit event and the file deleted.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-006, R-007 (rejected or flagged rows listed with the reason and downloadable).
- [ADR-0007 Consequences](../../decisions/ADR-0007-import-pipeline.md#consequences) — row rules (rejected: missing or unreadable renewal date, missing client name, text rule, duplicate in file or tenant; flagged: "Doublon possible", invalid email or no MX imported without email); client matching (normalised email, else same normalised name without email, else new); DNS once per distinct domain, in parallel, 2 s timeout, timeout valid; commit in one transaction per 1,000 rows with an audit event (counts only); CSV format (UTF-8 with BOM, `;`, formula prefix).
- [design § Import](../../03-design/design.md#import) and [§ Book](../../03-design/design.md#book) — steps, required fields, "sans e-mail" rows, email status.
- [design § Resources](../../03-design/design.md#resources) — `GET /imports/{id}/preview`, `GET /imports/{id}/rejected.csv`, `POST /imports/{id}/commit`; [design § Audit](../../03-design/design.md#audit) — imports are recorded.
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-033, NFR-013, NFR-040, NFR-023 (import MX rule), NFR-026 (preview of 5,000 rows ≤ 30 s).
- [ux.md Flow 3](../../03-design/ux.md#flow-3--import-a-spreadsheet) — steps 3–4: counters, first 50 ready rows, the reason texts, download, "Importer N polices", progress, summary links; UX-04 and UX-05 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [WI-023](WI-023-import-upload-mapping.md) — job, parsers, mapping; [WI-021](WI-021-policies.md) — `TextRules`, `DuplicateKeys`; [WI-020](WI-020-clients.md) — `EmailValidator`, client service; [WI-016](WI-016-audit-log-views.md) — `action-labels.ts`.
- [quality § Definition of Ready](../quality.md#definition-of-ready) — R4 (pilots' files as fixtures).
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-017.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — CSV format, Duplicate keys, Insurer and policy-type text, Email status, DPA guard, Object storage keys, Audit writers, Client-table grant clause, E2E sign-in helper, Test registries.
- Planner decisions: preview sets `PREVIEWED`; commit requires `PREVIEWED`, re-parses and re-checks every row against the current book, then sets `COMMITTED`. A failed chunk leaves earlier chunks committed and the job `PREVIEWED`; committing again rejects the rows already imported as duplicates. Dates: xlsx date cells, else `jj/mm/aaaa` text (one-digit day or month accepted). Premium accepts `1 234,56`, `1234.56` and a trailing `€`. Rows pass through an ordered `RowCheck` list so WI-032 can add the suppression match ("Adresse ayant demandé à ne plus recevoir de rappels") without changing this pipeline. Audit action `IMPORT_COMMITTED`, label "Import de fichier". The summary links to the pipeline and home.
- Unreadable values: [NEEDS CLARIFICATION: ADR-0007 and Flow 3 give no rule for a premium or term that cannot be read. Reject the row; import it with the field empty (term 12) and flag it with a new reason; or import it with the field empty and no flag?]

## Acceptance criteria
### AC-1: Row rules in the preview
- Given a mapped job of tenant A whose file holds one row per case: valid; missing date; unreadable date; missing client name; 61-character insurer; insurer with "www."; duplicate inside the file; duplicate of a policy of A; fallback match with empty insurer; invalid email; domain without MX; DNS timeout; client matched by email; client matched by name without email
- When `GET /api/v1/imports/{id}/preview` runs
- Then the "prêtes", "signalées" and "rejetées" counts match, the first 50 ready rows return, each flagged or rejected row carries its Flow 3 reason, the timeout row is ready, and each distinct domain is resolved once
- Verify: `ImportPreviewIT`, `RowRulesTest`

### AC-2: Rejected and flagged rows file (UX-04)
- Given the same job, with a rejected row whose client name starts with `=`
- When `GET /imports/{id}/rejected.csv` is downloaded
- Then it is UTF-8 with BOM, `;`-separated, holds exactly the flagged and rejected rows with a reason column, and the `=` cell is prefixed with `'`
- Verify: `RejectedRowsCsvIT` (T-017)

### AC-3: Commit, isolation and roles
- Given the previewed job of A, seeded tenant B, and tenant C without DPA
- When A commits; a user of B commits A's job ID; a user of C calls preview and commit (the guard runs before the job lookup); an Admin, a Member, an Operator without and with a grant, and an anonymous caller call the three endpoints
- Then ready and flagged rows land in A in chunks of 1,000 (invalid addresses empty with `missing`, matched clients reused), the existing duplicate is unchanged, one audit event holds counts only, the object is deleted and the job `COMMITTED`; B gets `404` and nothing lands in B; C gets `409 DPA_REQUIRED`; the matrix statuses hold
- Verify: `ImportCommitIT` (cross-tenant case, audit row, registry entries); `RoleMatrixTest` rows

### AC-4: Formats and scale (NFR-033, NFR-013)
- Given the pilots' anonymised files, both encodings and separators, an xlsx, a file without policy numbers, a file with unmapped extra columns, and a generated 10,000-row file
- When each is previewed and committed
- Then all import; extra columns are stored nowhere; the preview of 5,000 rows takes ≤ 30 s
- Verify: `ImportFormatsIT` (preview time logged in the report)

### AC-5: Preview and summary screens, Flow 3 end to end
- Given a user signed in through the helper
- When they upload a fixture, keep the suggested mapping, read the preview and the flagged-and-rejected tab, download the file, commit, then cancel a second import
- Then counters, reasons, "Télécharger les lignes rejetées et signalées (CSV)", "Importer N polices", progress and the summary with its links show in French; the cancelled job's file is gone; the audit log shows "Import de fichier"; axe finds no violation on the import screens (UX-13)
- Verify: `cd frontend && npm test` — `import-preview.spec.ts`; `cd e2e && npx playwright test tests/flow-03-import.spec.ts`

## Files / components
- `rd/importing/rows/` — row rules, `RowCheck` list, preview and rejected-rows endpoints.
- `rd/importing/commit/` — commit endpoint, chunked writer, audit event.
- `rd/platform/csv/` — CSV writer in the ADR-0007 format (reused by WI-041).
- `frontend/src/app/broker/import/` — preview, commit and summary steps; `frontend/src/app/broker/audit/action-labels.ts` — the import label.
- `e2e/tests/flow-03-import.spec.ts` — Flow 3.
- `backend/src/test/java/rd/importing/`, `backend/src/test/resources/import/` — tests above and the row-rule fixture.

## Out of scope
- The suppression match at import (WI-032 adds a `RowCheck`); the NFR-026 load test (WI-047); the hourly file cleanup (WI-044); read-only refusals (WI-039).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-03-import.spec.ts` — green.

## Rollback
Revert the commit; no schema change. Rows imported on staging are fake data and can be deleted with their clients. Under 10 minutes.
