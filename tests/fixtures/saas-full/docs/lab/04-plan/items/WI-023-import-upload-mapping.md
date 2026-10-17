---
id: WI-023
type: work-item
status: draft
version: 0.1
depends_on: [WI-008, WI-021, brief, nfr, design, ux, ADR-0002, ADR-0007, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-05
traces: [R-006, NFR-033, NFR-040, NFR-013, NFR-010, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, external-party]
files: [backend/src/main/resources/db/migration/V023_1__import_job.sql, backend/src/main/java/rd/importing/, frontend/src/app/broker/import/, frontend/src/assets/import/exemple-import.csv, backend/src/test/java/rd/importing/, backend/src/test/resources/import/]
size: M
---

# WI-023: Let users upload a spreadsheet and map its columns

## Goal
A user uploads an .xlsx or CSV file within the limits, it is stored encrypted under the tenant's key, the columns are mapped to the C-10 fields with suggestions from French headers, and the job can be cancelled or expires with its file deleted.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-006 (map columns, preview, commit).
- [ADR-0007 Consequences](../../decisions/ADR-0007-import-pipeline.md#consequences) — 10 MB and 10,000 data rows; POI streaming with its zip-bomb and entity protections on; strict UTF-8 (BOM accepted) then Windows-1252; separator from the header line; `import_job` holds metadata only; cancel deletes the object; renewal date and client name are the only required fields; the pilots' anonymised files are the fixtures.
- [design § Import](../../03-design/design.md#import) — steps `UPLOADED → MAPPED → PREVIEWED → COMMITTED | CANCELLED | EXPIRED`; target fields are the C-10 fields; mapping suggested from French headers ("Échéance" → renewal date).
- [design § Web hardening](../../03-design/design.md#web-hardening) — uploads checked by content type and magic bytes.
- [design § Entities](../../03-design/design.md#entities) — `import_job` fields (client table); file key `tenants/<id>/imports/<job>.enc`.
- [design § Resources](../../03-design/design.md#resources) — `POST /imports` (multipart), `GET/DELETE /imports/{id}`, `PUT /imports/{id}/mapping`; [error model](../../03-design/design.md#error-model) — `IMPORT_TOO_LARGE`, `IMPORT_EXPIRED`, `DPA_REQUIRED`; [roles](../../03-design/design.md#roles-and-permissions) — import: Admin, Member, Operator with a grant.
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-033 (formats), NFR-040 (file deleted at commit or cancel, at the latest 24 h after upload), NFR-013 (unmapped columns discarded).
- [ux.md Flow 3](../../03-design/ux.md#flow-3--import-a-spreadsheet) — steps 1–2, errors, empty state, the DPA block.
- [WI-008](WI-008-journal-jobs-storage.md) — `ObjectStorage`, `KeyRing`; [WI-018](WI-018-dpa-acceptance-legal-pages.md) — `DpaGuard`, `shared/dpa/` status service.
- [quality § Definition of Ready](../quality.md#definition-of-ready) — R4: the pilots' anonymised spreadsheets are in the repository before this item starts.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-009, T-016.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Object storage keys, DPA guard, Client-table grant clause, Tenant RLS policy, Migration naming, API conventions and errors, SPA routes, Formats and language, Test registries.
- Planner decisions: 24 h after upload a job answers `410 IMPORT_EXPIRED`, becomes `EXPIRED` and its object is deleted then (the hourly sweep is WI-044). Over 10 MB or 10,000 data rows → `413 IMPORT_TOO_LARGE`; an unsupported or hostile file → `400 VALIDATION_FAILED`, field `file`, code `FILE_FORMAT`; no data row → same, code `FILE_EMPTY`; the import screen maps these field codes itself. xlsx: first sheet, first row as headers. The upload response lists each column (index, header, three sample values) and the suggested mapping, from a header table in code compared without case or accents: "Nom", "Client", "Raison sociale" → client name; "E-mail", "Courriel" → email; "Téléphone", "Tél" → phone; "Adresse" → address; "Code postal", "CP" → postcode; "Ville" → city; "Assureur", "Compagnie" → insurer; "Type de contrat", "Produit", "Branche" → policy type; "N° de police", "Numéro de contrat" → policy number; "Échéance", "Date d'échéance" → renewal date; "Durée" → term; "Prime" → premium. A mapping gives each field at most one column; only the mapping is stored. `exemple-import.csv` carries these headers and two fictitious rows.

## Acceptance criteria
### AC-1: Upload stored encrypted
- Given an Admin of tenant A (DPA accepted) and the fixtures: the pilots' anonymised files, an xlsx, a UTF-8 CSV with BOM and `;`, a Windows-1252 CSV with `,`
- When each is posted to `POST /api/v1/imports`
- Then each job is `UPLOADED` with its columns, samples and suggested mapping ("Échéance" → renewal date); `tenants/<A>/imports/<job>.enc` is AES-GCM ciphertext with its key ID; `import_job` holds file name, key, status and timestamps only
- Verify: `ImportUploadIT` with MinIO

### AC-2: Upload refused
- Given an 11 MB file, a 10,001-row CSV, an executable renamed `.xlsx`, an xlsx zip bomb, an xlsx with an external entity, and a header-only CSV
- When each is uploaded
- Then the first two get `413 IMPORT_TOO_LARGE`, the next three `400 VALIDATION_FAILED` `FILE_FORMAT`, the last `FILE_EMPTY`; no object and no job remain
- Verify: `ImportUploadLimitsIT` (T-016)

### AC-3: Mapping
- Given an `UPLOADED` job
- When `PUT /imports/{id}/mapping` is sent without renewal date, without client name, with one column for two fields, with an unknown column, then valid
- Then the four invalid bodies get `400 VALIDATION_FAILED` naming the field; the valid one stores the mapping and sets `MAPPED`; unmapped columns are stored nowhere
- Verify: `ImportMappingIT`, `HeaderSuggestionTest`

### AC-4: Cancel, expiry, DPA guard, isolation and roles
- Given jobs of A, tenant C without DPA, and seeded tenant B
- When A cancels a job and reads one 24 h after upload (test clock); C uploads; a user of B reads, maps and cancels A's job ID; then an Admin, a Member, an Operator without and with a grant, and an anonymous caller call each endpoint
- Then the cancelled job is `CANCELLED` with its object deleted; the old job gets `410 IMPORT_EXPIRED`, is `EXPIRED`, object gone; C gets `409 DPA_REQUIRED`; B gets `404` and A's job is unchanged; Admin, Member and the Operator with a grant succeed, the Operator without a grant gets `403`, anonymous `401`
- Verify: `ImportLifecycleIT` (registry entries); `RoleMatrixTest` rows

### AC-5: Upload and mapping screens
- Given the import wizard
- When a file is dropped and browsed, the example file is downloaded, each error comes back, a file with unreadable dates is mapped, "Annuler" is pressed, and an Admin of a tenant without DPA opens the wizard
- Then the Flow 3 texts show: the limits, "Les colonnes non associées ne seront pas importées.", sample values with the expected `jj/mm/aaaa`, "Import expiré, veuillez recharger le fichier", "Aucune ligne trouvée dans ce fichier."; cancel returns to the start; without DPA the upload is disabled with the Flow 1 message
- Verify: `cd frontend && npm test` — `import-upload.spec.ts`, `import-mapping.spec.ts`

## Files / components
- `V023_1__import_job.sql` — `import_job` with the grant-clause policy, grants, `-- DOWN:` block.
- `rd/importing/` — controller, `ImportJob`, upload checks, xlsx and CSV parsers, header suggestion.
- `frontend/src/app/broker/import/` — upload and mapping steps; `frontend/src/assets/import/exemple-import.csv` — example file.
- `backend/src/test/java/rd/importing/` — tests above, registry entries, role rows.
- `backend/src/test/resources/import/` — the pilots' anonymised files (DoR R4) and the hostile files.

## Out of scope
- Preview, rejected rows, commit and Flow 3 end to end (WI-024); the hourly file cleanup (WI-044); bucket lifecycle rules (WI-002, WI-046).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test` — green.

## Rollback
Revert and run the `-- DOWN:` block of `V023_1`; delete leftover `tenants/*/imports/` objects in the staging bucket (the 1-day lifecycle rule removes them anyway). Under 15 minutes.
