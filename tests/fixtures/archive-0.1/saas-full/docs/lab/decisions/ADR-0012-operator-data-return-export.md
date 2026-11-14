---
id: ADR-0012
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0012: Operator-run data-return export under the tenant's context, delivered as an encrypted archive through export storage

## Context
CR-001 deferred the R-019 self-service export screen (5 h) and added a scripted Operator export (rough 3 h, Q-079, Q-081). R-019 2.0, NFR-039 and Q-090 set what the export must do:
- an Admin requests a CSV export of all clients, policies and reminder history; it also serves GDPR portability (C-03);
- the Operator verifies the request by a call-back to the brokerage's recorded phone;
- the export runs under that tenant's context, with a cross-tenant test;
- the file is delivered encrypted through export storage, with a 7-day expiry (NFR-040);
- the run is recorded in the tenant's audit log (NFR-007) and answered within 5 business days;
- it completes in ≤ 2 minutes for 10,000 policies (NFR-016).

C-11 allows infrastructure access for this purpose, logged and stated in the DPA. Facts checked 2026-10-17: Scaleway Object Storage serves S3 presigned URLs ([presigned URLs](https://www.scaleway.com/en/docs/object-storage/troubleshooting/presigned-url-errors/)); 7-Zip, free for Windows, opens AES-256 ZIP archives ([7-Zip](https://www.7-zip.org/)).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. App CLI `export-tenant` run by the Operator over SSH as `rd_app` under RLS. It writes an AES-256 zip with a one-time password to `tenants/<id>/exports/` and prints a presigned link. The link is emailed to the requesting Admin; the password is given by phone. | Uses RLS, so a wrong tenant cannot leak rows. No new UI. Two channels for link and password. File expires with the bucket rule. | The Admin needs a tool that opens AES-256 zips (7-Zip on Windows). The Operator handles the password by voice. | Fits CR-001's 3 h row (owner to re-estimate). €0 run cost. Reversible: the self-serve CR's screen replaces delivery. |
| B. Same CLI; Admins download in the app behind MFA, with no password | No archive tool needed | An Admin download screen is part of the deferred R-019 screen (5 h) | More hours than CR-001 allowed |
| C. Manual `psql \copy` by the Operator's personal database account | No code | Outside RLS and tenant context, no cross-tenant test: fails Q-090 and NFR-039 | — |
| D. CSV attached to an email | Simplest for the Admin | Not through export storage; the client data stays 12 months in two mailboxes (NFR-036); fails NFR-040's 7-day expiry | — |

## Decision
**Option A.** The deciding reason: it is the only option that meets Q-090's tenant context, cross-tenant test, export storage and 7-day expiry inside CR-001's replacement row. Owner decision Q-098, 2026-10-17; build estimated at 3 h (Q-102).

## Consequences
- **Run.** The command is `docker compose run --rm app export-tenant --tenant <uuid> --request <support-thread-ref> --operator <operator-email>`, using the current image and `rd_app` credentials. It sets `TenantContext(scope=system, tenant=<uuid>)`, so every read goes through RLS. It refuses a missing, unknown or deleted tenant. It never runs as `rd_owner` (ADR-0002).
- **Content.** `clients.csv`, `policies.csv` and `reminders.csv` in the ADR-0007 CSV format, with the formula-injection guard. Only C-10 fields and reminder history (R-019).
- **Archive.** An AES-256 zip with a random one-time password of at least 16 characters, streamed to `tenants/<id>/exports/<run-id>.zip`. The `exports/` lifecycle rule and the `file-cleanup` job delete it after 7 days; it is never in backups (NFR-040). The script prints the password and a presigned GET link valid until the object expires, to the Operator's terminal only, never to logs. If Scaleway caps presigned validity lower, the Operator re-issues the link on request.
- **Delivery.**
  - The call-back goes to the brokerage phone recorded in settings (R-016, as Q-061). The Operator confirms the requester is on the pilot-Admin list (ADR-0011).
  - The link goes by email from the support mailbox to that Admin's registered address only, naming 7-Zip as a tool that opens the archive.
  - The password is given by phone, never in writing.
  - The whole request is answered within 5 business days (R-019).
- **Records.** `OperatorAuditWriter` writes `DATA_RETURN_EXPORT` in the tenant's audit log, with request reference, row counts, object key and Operator. Admins see it (NFR-007, NFR-038), and it serves as the NFR-039 notice. The SSH session goes in the NFR-039 access log with purpose "data-return request".
- **Deletion.** An open request holds the deletion date (R-020, NFR-015). The Operator checks the support mailbox for open requests before setting a date.
- **Tests (NFR-001, NFR-016).** With tenants A and B seeded, the export of A contains no row of B; a missing or unknown tenant is refused; the audit event lands in A only. The export is timed on staging at ≤ 2 minutes for 10,000 policies.
- Threats: T-060 (spoofed request), T-062 (wrong tenant or outside RLS), T-023 (infrastructure access).
