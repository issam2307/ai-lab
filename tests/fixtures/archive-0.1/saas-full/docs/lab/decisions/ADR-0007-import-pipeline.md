---
id: ADR-0007
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0007: Import from an encrypted uploaded file, re-parsed at each step, with no staged rows in the database

## Context
A user imports clients and policies from CSV or Excel: map columns, preview, commit (R-006). Rows that will be rejected or flagged are listed with a reason and can be downloaded (R-007). Formats: .xlsx and CSV in UTF-8 or Windows-1252, ";" or "," separators, dd/mm/yyyy dates, up to 10,000 rows (NFR-033). The preview of 5,000 rows must take ≤ 30 s (NFR-026). Raw files are deleted at commit or cancel and at the latest 24 h after upload, and kept out of backups (NFR-040). Unmapped columns are discarded (NFR-013). Invalid email syntax and domains without MX are rejected (NFR-023). The import is blocked until the DPA is accepted (NFR-010). This is the G-03 path measured by M-09 (≤ 60 min unaided).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. File stored encrypted in object storage under the tenant prefix; mapping, preview, rejected-rows download and commit each re-parse it | No client rows outside live tables and the file, so nothing extra enters DB backups (NFR-040). Stateless steps. | Each step re-parses the file. 10,000 rows parse in seconds. | ≈ €0 storage. Reversible. |
| B. Parsed rows staged in an `import_row` table | Fast preview paging | Staged personal data lands in DB backups for 30 days, against NFR-040's intent. Cleanup job needed. | €0. Reversible. |
| C. Client-side parsing in Angular, then JSON posted | No file stored | Validation (MX lookups, duplicates against the book) must run server-side anyway. Excel parsing in the browser adds weight. | €0. Duplicated logic. |

## Decision
**Option A.** The deciding reason: it keeps client data out of backups and staging tables while meeting the 30-second preview. Rows with an invalid email or a domain without MX are imported with the email empty and flagged: owner decision Q-062, 2026-10-17 (NFR-023's "import rejects invalid email syntax and domains without MX" read as rejecting the address, not the row). Policy number is optional, with a fallback duplicate key: owner decision Q-070, 2026-10-17. Insurer and policy-type text limits: owner decision Q-069, 2026-10-17. The ADR as a whole: owner decision Q-098, 2026-10-17.

## Consequences
- Upload limit 10 MB and 10,000 data rows. xlsx is parsed with Apache POI in streaming mode, with POI's zip-bomb and entity-expansion protections left on. CSV encoding: strict UTF-8 decode (BOM accepted), falling back to Windows-1252. The separator is detected from the header line.
- `import_job` holds only metadata: object key, file name, mapping, counts, status, timestamps. Cancel, commit and the hourly cleanup delete the object. A bucket lifecycle rule expires `imports/` after 1 day as a backstop (NFR-040).
- Mapping: renewal date and client name are the only required fields; policy number, insurer and policy type are optional (Q-070, R-005).
- Row rules (R-007):
  - Missing or unparseable renewal date, or missing client name: **rejected**.
  - Insurer or policy type longer than 60 characters, or containing a URL (`://`, `www.`, `@`, or a `word.tld` token) or the characters `%` or `€`: **rejected** "Assureur ou type de contrat non conforme" (Q-069, NFR-019). The same rule applies to the API forms (`VALIDATION_FAILED`, field code `TEXT_NOT_ALLOWED`).
  - Duplicate policy: same normalised `(insurer, policy_number)` when the policy number is present, else same `(client, insurer, policy type, renewal date)`, within the file or already in the tenant: **rejected**, and the existing policy is left unchanged (Q-070). When the fallback key applies and insurer or policy type is empty, a match is only **flagged** "Doublon possible" and the row is imported, so a client's separate policies sharing a renewal date are not lost when those columns are absent (design-audit-2 #10). Form creation applies the same keys (`409 DUPLICATE_POLICY` on a full-key match, a warning on a partial-key match).
  - Clients are matched on the normalised email; rows without a usable email match a client of the same normalised name that has no email; otherwise a client is created. The duplicate check runs after this matching.
  - Invalid email syntax or a domain without MX: the row is **imported with the email left empty and is flagged** "e-mail invalide". The policy is tracked and appears as un-emailable in the at-risk list (R-010). Owner decision Q-062, 2026-10-17.
  - DNS lookups run once per distinct domain, in parallel, with a 2 s timeout. A timeout counts as valid.
- A suppressed address (an objection hash match, NFR-014) is imported with the client marked objected.
- Commit inserts in one transaction per 1,000 rows under the tenant context (NFR-001) and writes an audit event with counts only (NFR-007).
- Files and downloads (rejected rows, exports) are UTF-8 CSV with BOM and ";" separator. Cells starting with `=`, `+`, `-`, `@`, tab or CR are prefixed with `'` (formula injection).
- The pilots' anonymised files from the concierge test become the import test fixtures (NFR-033).
