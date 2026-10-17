---
id: ADR-0009
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0009: On-demand staging with seeded data, provider snapshots plus a weekly encrypted cross-region dump, and production-classified restore tests

## Context
NFR-025 sets the backup and recovery targets:
- daily provider backups kept 30 days, plus a weekly copy in a second EU region deleted after ≤ 30 days;
- RPO 24 h (7 days on region loss) and RTO 8 business hours;
- a full restore tested before launch and every quarter.

NFR-008 requires encrypted backups. NFR-015 and NFR-016 require deleted data to leave backups within 30 days. NFR-039 requires infrastructure access to be logged, and Admins to be told when it touches their client data. The load test runs on the NFR-026 dataset (a brokerage with 5,000 policies); NFR-034's 10× test is deferred to the self-serve CR (Q-084, CR-001). The owner chose a small staging environment with seeded non-client data, switched on when needed and "used for restore and load tests" (Q-056). Facts found:
- Scaleway DB autobackup defaults to daily with 7 days retention.
- Instances on Block Storage use automated **snapshots**, which can be restored into a new Database Instance.
- Encryption at rest (LUKS) covers data, logs and snapshots but **not logical backups**.

Sources: [autobackup](https://www.scaleway.com/en/docs/managed-databases/postgresql-and-mysql/how-to/enable-autobackup), [snapshots](https://www.scaleway.com/en/docs/managed-databases-for-postgresql-and-mysql/how-to/manage-snapshots/), [encryption at rest](https://www.scaleway.com/en/docs/managed-databases-for-postgresql-and-mysql/api-cli/setting-up-encryption-at-rest/).

**Conflict:** a restore test of a production backup necessarily loads client data, which Q-056 keeps out of staging.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Staging seeded-only (deploy and migration rehearsal, load tests, restore *procedure* rehearsal). The quarterly production restore goes to a **temporary Database Instance in the production project**, checked by a scripted verification and deleted the same day, logged and notified per NFR-039. | Staging never holds client data. The production restore is proven on real backups. | Each quarterly test triggers an Admin notification (NFR-039) | Temporary DB ≈ 4 h × €0.0156 ≈ €0.06 per test. Reversible. |
| B. Production restore into staging, staging reclassified as production for the test | One environment for all tests | Breaks Q-056's "seeded data only". Staging must meet production controls. | Same cost. Weakens isolation. |
| C. Restore tests only from staging backups | No client data touched, no notification | Does not prove the production backup restores (NFR-025) | €0. Fails the NFR's intent. |

## Decision
**Option A** — the quarterly production restore runs on a temporary Database Instance in the production project, deleted the same day, with the NFR-039 notice. Owner decision Q-058, 2026-10-17 (it refines Q-056: staging is used to rehearse the restore procedure, not to restore production backups). The deciding reason: it is the only option that both proves the real backup and keeps client data out of staging.

## Consequences
- Production DB is created with **encryption at rest on**, and autobackup snapshot retention is set from 7 to **30 days** (NFR-008, NFR-025). Assumption A-018 (design.md): retention is configurable (default 7 days, maximum undocumented); checked at production database creation. Assumption A-024 (design.md): DB-DEV-S autobackups are Block Storage snapshots, which encryption at rest covers (logical backups are not covered); checked at database creation; if false, this ADR is revised through a change request before client data is stored.
- A weekly `ops` container (cron, Sunday 02:00) runs `pg_dump -Fc` as `rd_owner`, encrypts the dump with `age` to the owner's offline public key, and uploads it to a bucket in a second EU region. A lifecycle rule expires objects after 30 days. Assumption A-021 (design.md): the second region (nl-ams or pl-waw) and its storage price are confirmed when the backup bucket is created.
- Each `ops` job writes its last success time to the non-tenant `ops_heartbeat` table. The app raises the owner alert (`/health/alerts` → `ALERT`, NFR-029) when the weekly dump has not succeeded for 8 days or the daily audit purge for 2 days.
- The import and export prefixes are separate from backups and carry 1-day and 7-day lifecycle rules. Import files are AES-GCM encrypted client-side by the app; export archives are AES-256 zips with a one-time password (ADR-0012) (NFR-008, NFR-040).
- **Privacy journal** (design-audit-2 #2): every objection (tenant ID, email HMAC, key ID), client deletion (tenant ID, client ID), tenant deletion (tenant ID) and user removal (tenant ID, user ID) is written in the same transaction to a `journal_outbox` table; the `journal-shipper` job (every minute) uploads each entry as one object to `journal/` in the second-region backup bucket, AES-GCM encrypted with `FILE_ENCRYPTION_KEY`, then deletes the outbox row. Entries hold IDs and HMACs only, never plain addresses. A 30-day lifecycle rule matches the oldest restorable backup and the NFR-015/NFR-016 30-day limit.
- **Secrets copy** (design-audit-2 #3): the `ops backup-env` script encrypts the full `.env` with `age` to the owner's public key and uploads it to `secrets/` in the second-region bucket (last 5 versions kept); the owner keeps the same file offline with the `age` private key. It is re-run at every key or password rotation and checked in each even-quarter test.
- The NFR-030 Admin list lives in the support mailbox, which works while the app is down (ADR-0011, Q-087); nothing about it is copied to the second region. The second-region bucket holds only dumps, `journal/` and `secrets/`, priced in nfr.md Operating cost ("Second-region objects: privacy journal, `.env` copy").
- Restore runbooks:
  - (1) Corruption: create a new Database Instance from a snapshot, repoint `DB_URL`.
  - (2) Region loss: fetch and decrypt the `secrets/` copy of `.env`, create the instance and DB in the second region from the latest dump, Caddy on the new IP, Gandi DNS TTL 300 s.
  - Both then follow the **post-restore steps** before users or clients are served: (a) start the app with `SEND_WORKER_ENABLED=false`, `BATCH_PREPARER_ENABLED=false` and `sending_state.account_paused = true`; (b) run `replay-journal --since <backup time>` (app CLI), which re-applies objections, client and tenant deletions and user removals newer than the backup; (c) run `reconcile-sends`, which matches every `QUEUED`, `SENDING` and `UNKNOWN` item against the active provider's message log for the window since the backup (assumption A-026, design.md): found → `SENT` or the logged outcome; not found → back to `QUEUED`; log unavailable → `UNKNOWN` (never resent, shown "envoi incertain"); (d) the owner re-enables the jobs and lifts the pause (audit-logged), and sends the NFR-039 notice.
  - Both are timed against the 8-business-hour RTO.
- The quarterly test alternates its source: snapshot restore (runbook 1) in odd quarters, restore of the latest weekly dump from the second region with the `secrets/` copy of `.env` (runbook 2, decrypted with the offline `age` key) in even quarters; the pre-launch test does both. Each test runs the post-restore steps on the temporary DB in dry-run mode.
- Manual sessions on the production database use the owner's personal database account (not `rd_owner`), opened through the MFA-protected Scaleway console account, each entered in the NFR-039 access log.
- Quarterly test record (`docs/lab/evidence/`): source (snapshot ID or dump name), timings, verification output (row counts per table, a checksum sample, an app smoke start in read-only mode on the temporary DB with paused sending), journal entries replayed, items reconciled by outcome, for even quarters the `.env` copy decrypted and a TOTP secret sample decryptable, deletion time, NFR-039 log entry and Admin notification date.
- Staging is a BASIC2-A2C-4G created from a script when needed, with a DB-DEV-S created and seeded by a generator with fake data: the NFR-026 dataset (one brokerage with 5,000 policies) plus a second tenant for isolation checks. Both are deleted afterwards. It also times the `export-tenant` script (NFR-016, ADR-0012). Email goes to a sink (GreenMail), so staging never sends real email; the app has no Stripe integration to test (ADR-0006).
