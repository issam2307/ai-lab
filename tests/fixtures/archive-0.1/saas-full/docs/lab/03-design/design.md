---
id: design
type: design
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# Solution design — RenewalDesk

<!-- Every section answers "what must an executor know that the code will not tell them". Reference R/NFR IDs; structural choices get an ADR. Headings are link targets for work items: keep them stable. -->

## Overview
<!-- One paragraph + one diagram (Mermaid) of components/steps and external parties. -->
RenewalDesk is one Spring Boot application run with Docker Compose behind Caddy on one Scaleway instance in Paris (ADR-0001). It serves a REST API, the Angular single-page app (broker area and operator area) and the background jobs. All tenants share one managed PostgreSQL database; every tenant table carries `tenant_id`, and row-level security enforces the scope, including at entry points that act before a tenant is known (ADR-0002). Import files sit in client-side-encrypted object storage (ADR-0007). Reminders leave over SMTP through Brevo, with no standby provider in the MVP (ADR-0005). A database-backed state machine sends each approved reminder at most once (ADR-0004).

The MVP serves the 2 pilot brokerages only (brief Scope, CR-001). Each pilot pays through its own Stripe payment link and manages billing in Stripe's no-code customer portal. The app has no Stripe integration: the Operator records subscriptions, switches accounts to read-only and sets deletion dates by hand (ADR-0006). Data-return exports are run by the Operator with a script under the tenant's context (ADR-0012). Support, outage notices and billing notices go out from an EU mailbox (ADR-0011).

Deliberately excluded: self-serve signup (R-001) and what CR-001 deferred to the self-serve CR (Checkout, Customer Portal integration, seat sync, Stripe webhooks and trial automation, the R-019 export screen, the R-023 digest, the NFR-034 10× target, a standby email provider); policy assignment (R-021); brief Non-goals; high availability; e-invoicing (NFR-021, RISK-006).

```mermaid
flowchart LR
  U[Broker users<br/>Admin / Member] & OP[Operator] -->|HTTPS| CA[Caddy fr-par<br/>TLS, HSTS]
  CL[Broker's client] -->|objection link| CA
  CA --> APP[RenewalDesk app fr-par<br/>API + SPA + jobs]
  OP -->|SSH: export-tenant| APP
  APP --> DB[(Managed PostgreSQL fr-par<br/>DB-DEV-S, RLS, encrypted)] & OS[(Object storage fr-par<br/>imports / exports)]
  OPS[ops container<br/>dump, audit purge, seed] --> DB & OS2[(Object storage<br/>2nd EU region)]
  APP -->|SMTP| BR[Brevo] -->|reminder| CL
  BR -->|events| CA
  U -->|payment link, portal| ST[Stripe-hosted pages]
  OP -->|dashboard| ST
  U & OP <-->|support, notices| MB[OVHcloud support mailbox]
  APP --> SE[Sentry EU]
  UR[UptimeRobot] -->|checks| CA
```

## Components
| Component / step | Responsibility | Implements | Owned data |
|---|---|---|---|
| Web client (Angular) | Broker area and operator area, French UI, no third-party scripts | R-002–R-018, R-020, R-022, R-024, NFR-018, NFR-035 | none (in-memory only) |
| Identity and access | Sign-in, MFA, sessions, invitations, password reset, users and roles | R-002, R-003, NFR-002–NFR-006 | `app_user`, `operator_user`, `recovery_code`, `invitation`, `password_reset`, sessions |
| Tenant context | Resolves the tenant for each request, job, script or pre-tenant entry point; sets the DB session settings | NFR-001, NFR-038 | none |
| Book | Clients, policies, renewal status, next-renewal rule | R-004, R-005, R-008, R-024, NFR-013, NFR-016 | `client`, `policy`, `renewal_outcome` |
| Import | Upload, mapping, preview, rejected rows, commit | R-006, R-007, NFR-033, NFR-040 | `import_job`, files under `imports/` |
| Pipeline and at-risk | Read-only queries for the monthly pipeline and the at-risk list | R-009, R-010, NFR-026 | none |
| Reminders | Batch preparation, review, preview, approval, template, objection page | R-011–R-014, NFR-014, NFR-019 | `reminder_batch`, `reminder_item`, `suppression` |
| Sending and deliverability | Send worker, SMTP adapter, Brevo event ingestion, bounce and pause rules | R-013, R-015, NFR-023, NFR-027 | `email_event`, `unmatched_email_event`, `sending_state` |
| Billing (pilot) | Billing page: free-period end, seats, the pilot's payment link, the portal login link; no Stripe API, key or webhook | R-017, NFR-020, NFR-022 | `tenant.payment_link_url` |
| Account lifecycle | Operator-set read-only and deletion date, Admin closure, deletion job | R-018, R-020, R-022, NFR-015 | `tenant` state fields |
| Data-return export | `export-tenant` script run by the Operator (ADR-0012) | R-019, NFR-016, NFR-039, NFR-040 | archives under `exports/` |
| Notifications | System emails: invitation, password reset, "your MFA was reset", Admin change to the support address | R-002, R-003, NFR-002, NFR-030 | none (templates in code) |
| Audit | Append-only audit trail, Admin view, Operator-global log | NFR-007, NFR-038 | `audit_event`, `operator_audit_event` |
| Operator console | Tenant creation and list, account-state and billing actions, support sessions, sending state | R-017, R-018, R-020, R-022, NFR-038 | `support_grant` (shared with Admins) |
| Background jobs | Scheduled and queued work ([table](#background-jobs)) | see table | `shedlock`, `journal_outbox` |
| Edge (Caddy) | TLS termination, HSTS, two-container swap; no access log | NFR-008, NFR-031 | certificates |
| ops container (`rd_owner`) | Weekly encrypted dump, daily audit purge, `.env` copy, one-off suppression seed and Operator reset | NFR-025, NFR-007, NFR-014, NFR-039 | `ops_heartbeat` |

### Web client
- Angular SPA built into the same image and served by Spring Boot from `/`, with same-origin cookies and the CSRF token of ADR-0003. Lazy-loaded areas `/app/**` (broker) and `/operator/**`. No analytics, CDN font or third-party script (NFR-018); front-end errors go to `/api/v1/client-errors` and on to Sentry after scrubbing (NFR-037).
- Dates `dd/mm/yyyy`, amounts `1 234,56 €`, all text French (C-08). The footer shows `support@<domain>` (ADR-0011) with "N'envoyez pas de données clients par e-mail". Screens: [ux.md](ux.md#screen-inventory).

### Identity and access
- Accounts, Argon2id, TOTP, recovery codes, sessions and throttling: ADR-0003. Invitation (R-002, R-022): single-use tenant-bound token (ADR-0002) valid 7 days. Accepting sets the password, enrols TOTP and shows the recovery codes. The first Admin's first successful TOTP code at enrolment is the single trigger that sets `free_period_started_at` and `free_period_ends_at = +14 days` (R-022, C-09). The same event is in the audit log. The recovery codes and then the DPA screen follow.
- Emails are unique across tenants; `EMAIL_ALREADY_USED` and its residual: ADR-0003. Removing a user sets `removed` and revokes sessions within 1 minute (NFR-005). The Operator's seat count on the billing date reads the active-user count (C-16, ADR-0006). The last Admin cannot be removed or demoted. An Admin becoming active (invitation accepted), removed, or moved to or from the Admin role triggers the Admin-change email after commit ([Notifications](#notifications), Q-101). Operators have no public reset; the owner resets them from the `ops` container (ADR-0003).

### Tenant context
- `TenantContext` (request-, job- or script-scoped): `tenantId`, `scope` (`user` | `operator` | `system` | `public`), `actor`, optional `grantId`. It is filled from the authenticated principal, a job iterating tenants, the export script's argument, a pre-tenant mechanism or an Operator entry point. It is never filled from request parameters. The tenant-aware `DataSource` sets `app.tenant_id`, `app.scope` and `app.grant_id` on every checkout; Hibernate `@TenantId` fills `tenant_id` on insert (ADR-0002). Client tables refuse scope `operator` without a live grant at the database.
- Pre-tenant entry points (sign-in and reset request by email, invitation, reset and objection tokens, Brevo webhooks, health and legal pages) and Operator entry points (support session, tenant-admin actions, account-state and billing actions, Operator audit events, export script) each have a named mechanism, cross-tenant test and threat row in [ADR-0002](../decisions/ADR-0002-tenant-isolation-rls.md#consequences).
- In read-only state (R-018) a filter refuses non-allowed writes with `ACCOUNT_READ_ONLY` ([Account states](#account-states)).

### Book
- Client: name, email, phone, postal address (line 1, line 2, postcode, city). Policy: insurer, policy type, policy number (optional, Q-070), renewal date, term in months (default 12), premium in EUR. No notes or free-text field (C-10, NFR-013).
- Insurer and policy type: ≤ 60 characters, no URL, no `%` or `€` (Q-069). They are checked at entry, at import and by the template test, with autocomplete from the tenant's values. Rule detail: ADR-0007.
- Email on entry or edit: refused inline when the syntax is invalid or the domain has no MX (`VALIDATION_FAILED`; a DNS timeout counts as valid), otherwise `email_status=ok`; empty → `missing`. "Corrected" (R-015, Q-071) means the normalised address value changed: that clears `bounced` or `complained`; re-saving the same value keeps it.
- Creating clients or policies, by hand or by import, is refused with `DPA_REQUIRED` until the tenant's DPA is accepted (NFR-010). Duplicate keys: ADR-0007 (`409 DUPLICATE_POLICY` on a full-key match, a warning on a partial-key match).
- Deleting a client deletes its policies and reminder items in one transaction and writes a privacy-journal entry (NFR-016, ADR-0009); if it had objected, only the suppression hash remains (NFR-014).

### Import
ADR-0007. Steps `UPLOADED → MAPPED → PREVIEWED → COMMITTED | CANCELLED | EXPIRED`. Target fields are the C-10 fields only, with a mapping suggested from French headers ("Échéance" → renewal date). Only renewal date and client name are required. A missing or invalid email imports the row flagged "sans e-mail" (un-emailable in the at-risk list, R-010).

### Pipeline and at-risk
- **Pipeline (R-009):** monthly buckets from 3 months back to 12 ahead, with count and premium total per month, filtered by insurer, policy type and status. "To do", "reminder sent" and "lost" come from `policy` (by `renewal_date`); "renewed" comes from `renewal_outcome` (by `cycle_renewal_date`), since a renewed policy has rolled forward (R-024). Indexes: `policy(tenant_id, renewal_date)`, `policy(tenant_id, renewal_status)`, `renewal_outcome(tenant_id, cycle_renewal_date)`.
- **At-risk list (R-010):** (a) "to do" policies with renewal date ≤ today + `lead_time_days`, passed dates included until an outcome is recorded (Q-065), tagged "client non joignable" when the email is missing, bounced, complained or objected; (b) "reminder sent" policies with renewal date within 15 days or passed; (c) whatever the date and status, policies whose current-cycle item is `UNKNOWN` with `uncertain_since`, tagged "envoi incertain" until an outcome is recorded (Q-068, ADR-0004). Sorted by renewal date, so the Operator reads M-01 at its top under a support grant (Q-090). Design target p95 ≤ 1 s at 5,000 policies.

### Reminders
- **Preparation (R-011):** daily at 06:00 (or on "Actualiser") the job adds eligible policies to the tenant's single open `DRAFT` batch. Eligible: status "to do"; renewal date between today and today + `lead_time_days`; client email `ok`, no objection or suppression match; no counted item for `(policy_id, renewal_date)` and no item at all for it in the open draft (ADR-0004 open-draft rule); tenant not read-only.
- **Review (R-012):** users remove items (`REMOVED`, reason `USER`) and open the server-rendered preview. A removed item's policy comes back only in the next draft, after this one is approved. M-04 is timed by owner observation (Q-080, Q-090); the app records nothing for it.
- **Approval (R-012):** Admin or Member, one transaction: ADR-0004's validity checks per item plus tenant pause, account pause and read-only, failing items removed with their reason; `recipient_email` snapshotted; the rest `QUEUED`, the batch `APPROVED`; audit event. The worker repeats the checks before each send. Marking a policy renewed or lost, or editing its renewal date, removes its `PROPOSED`/`QUEUED` items (ADR-0004).
- **Template (R-013, NFR-019):** fixed Thymeleaf template (HTML and text) using only renewal date, insurer, policy type (each phrase omitted when empty), client name and the R-016 signature fields; it names the brokerage as sender and RenewalDesk as sending service and carries the objection link. Version stored per item; wording changes need legal sign-off (C-03).
- **Objection (R-014, NFR-014):** `/o/{token}` is server-rendered, no login, no JavaScript, tenant-bound token (ADR-0002). `GET` changes nothing (mailbox link scanners). Confirming, or the one-click List-Unsubscribe `POST`, in one transaction: inserts `suppression`, marks every client of that tenant with that address objected, removes their `PROPOSED`/`QUEUED` items, writes an audit event (actor `client`) and a privacy-journal entry (ADR-0009).
- **Suppression hash:** `HMAC-SHA256(SUPPRESSION_KEY[key_id], tenant_id || lowercase(trim(email)))`, checked at preparation, approval, send, client save and import (NFR-014, NFR-016). Concierge objections are seeded at tenant creation (ADR-0010).

### Sending and deliverability
- Transport, identity and event mapping: ADR-0005. The send worker (ADR-0004) throttles to `MAIL_RATE_PER_SECOND` (default 5; A-022). Bounced → item `BOUNCED`, client `bounced`, policy back to "to do". Complaint → client `complained`. Both are excluded until corrected (R-015, Q-071).
- **Per-tenant pause (NFR-023, Q-050, Q-071):** window from the later of (now − 30 days) and `pause_lifted_at`; pause when hard bounces > 2% of reminders sent (once ≥ 50 sent) or complaints > 0.1%; automatic lift when no client is `bounced` or `complained`, which sets `pause_lifted_at`; `blocked` events count for the lift, not the rate. While paused, approval returns `SENDING_PAUSED` and the batch screen lists the addresses to fix.
- **Account-wide pause (NFR-023):** rolling 7 days, > 1.5% hard bounces or > 0.15% complaints; numerator all hard bounces and complaints, matched and unmatched, denominator reminders sent (safe side). It stops reminders for every tenant and alerts the owner, who lifts it in the console (audit-logged); system emails continue (Q-065). The same switch holds sending during a Brevo suspension (RISK-002, ADR-0005).
- A batch with > 5% `FAILED` items raises an owner alert at the `FAILED` transition (ADR-0004, NFR-029).

### Billing (pilot)
ADR-0006. The Admin's billing page (`GET /billing`) shows the free-period end or the account state, the active-user count at €29 HT per seat, "S'abonner" (the tenant's `payment_link_url`, set by the Operator, `https://buy.stripe.com/` only), "Gérer la facturation" (the portal login link from configuration) and the terms of sale (L441-1, NFR-020). Billing starts on the day of subscription, even inside the free period, and the page says so (Q-100); invoices carry VAT through Stripe Tax on the link (Q-099). Subscriptions, seat quantities, failed payments and cancellations exist only in Stripe; the Operator reads them at the twice-weekly check and records their effect in the console (NFR-028).

### Account lifecycle
- **Read-only switch (R-018, R-022; [Account states](#account-states)):** the Operator switches a tenant in the console with a reason: `free_period_ended` (no subscription at the first check after day 14, ≤ 4 days), `payment_failed` (still failing 7 days after the first failure), `subscription_ended` (cancelled, at the first check after the period end). Recording a paid subscription lifts it (never for `closed`). Each change writes a tenant audit event visible to Admins (NFR-007, NFR-038).
- **Closure (R-020):** the Admin types the brokerage name; the account becomes read-only (`closed`) and the tenant list shows "date de suppression à fixer". The confirmation links to the portal to cancel at period end; a subscription still running at the next check is cancelled at period end by the Operator (C-16, NFR-038 notice).
- **Deletion date (R-018, R-020, NFR-015):** the Operator enters `deletion_due_at`, the paid-through date read in Stripe, and confirms no export request is open (Q-087, Q-097); the app refuses a date before the later of `read_only_since + 30 days` and the paid-through date, and stores both in the audit event. The checks go in the support log; a later export request moves the date. D-7 and D-1 warnings are sent by hand from the support mailbox (ADR-0011).
- **Deletion:** at `deletion_due_at` the `account-lifecycle` job deletes all the tenant's rows in one transaction, keeping a tombstone (`tenant.id`, name, closure and deletion dates) and audit events until 12 months old (NFR-036, NFR-007). Snapshots and dumps age out within 30 days (NFR-015).

### Data-return export
ADR-0012. On an Admin's written request (R-019), the Operator calls the brokerage's recorded phone (R-016 settings, as Q-061) and confirms the requester is a listed Admin. Within 5 business days the Operator runs `export-tenant --tenant <id> --request <ref>` over SSH: as `rd_app` under RLS (scope `system`), it writes `clients.csv`, `policies.csv`, `reminders.csv` (ADR-0007 format) into an AES-256 zip, uploads it to `tenants/<id>/exports/` (7-day lifecycle, NFR-040), prints a presigned link and a one-time password (never logged) and writes the tenant audit event. The link goes to the Admin's registered address from the support mailbox, the password by phone; the session is entered in the NFR-039 access log. Target ≤ 2 min for 10,000 policies (NFR-016).

### Notifications
System emails go out through Brevo from `ne-pas-repondre@<sending subdomain>` (French Thymeleaf templates): invitation (R-002, R-022), password reset (R-003, NFR-003), "your MFA was reset" (NFR-002), and the **Admin-change email** (NFR-030, Q-101). That one goes to the configured support address (`SUPPORT_ADDRESS`) on each [Admin change](#identity-and-access). It holds only the brokerage name, the Admin's name and email and the change type: controller data, kept 12 months in the mailbox (NFR-036). The owner updates the pilot-Admin list from it (ADR-0011). Deletion warnings, billing-change notices, export deliveries and outage notices are sent by hand from the support mailbox, Admins in BCC, using that list (NFR-030, ADR-0011).

### Audit
- `audit_event` (tenant-scoped, `tenant_id not null`) and `operator_audit_event` (Operator-global, no RLS, Operators only) are append-only: `rd_app` holds INSERT and SELECT only. Entries hold IDs, counts and dates, never client field values. The > 12-month purge runs as `rd_owner` in the `ops` container (ADR-0002).
- Recorded (NFR-007): sign-in, failed MFA, user and role changes, MFA resets, settings changes, DPA acceptance, imports, batch approvals, closure, support grants, objections, invitation attempts, pause lifts, and every Operator action. Operator actions include tenant creation, invitation, MFA reset, actions under a grant, read-only switches, deletion dates, payment-link changes and data-return exports. Operator actions on a tenant go to that tenant's `audit_event` through `OperatorAuditWriter` (ADR-0002); the rest go to `operator_audit_event`. Admins see their tenant's log with Operator events highlighted (NFR-038).

### Operator console
- Create a tenant (name, declared book size for M-05, optional pre-assigned UUID for the concierge pilots, ADR-0010) and send the first Admin invitation (R-022). The tenant list shows state, free-period end (flagged when passed without a recorded subscription), deletion date and the grant badge confirmed by `grant_lookup`; the tenant detail adds the active-user count for the seat quantity. No client data.
- Set the payment link, switch read-only or back, set the deletion date ([Account lifecycle](#account-lifecycle)); view and lift the account-wide pause.
- Open a support session under an active grant (NFR-038, [allowed actions](#operator-support-access), Q-063). Pilot metrics are read under a grant from the at-risk list, batch history, pipeline and client count (Q-090).

### Background jobs
App jobs run inside the app (ADR-0001, ADR-0004) on Europe/Paris time, ShedLock-protected and idempotent; `ops` jobs run from the `ops` container's cron as `rd_owner` and write `ops_heartbeat`.

| Job | Schedule | Does | Implements |
|---|---|---|---|
| batch-preparer | daily 06:00 (off when `BATCH_PREPARER_ENABLED=false`) | Adds eligible policies to each tenant's open draft batch | R-011 |
| send-worker | every 10 s (off when `SEND_WORKER_ENABLED=false`) | Claims due `QUEUED` items (`SKIP LOCKED`), re-checks validity, sends, retries, raises the > 5% failed alert | R-012, NFR-027, NFR-029 |
| journal-shipper | every minute | Uploads `journal_outbox` entries, encrypted, to the second-region bucket | NFR-014, NFR-016 |
| unknown-resolver | hourly | `UNKNOWN` items older than 24 h get `uncertain_since` | NFR-027, Q-068 |
| deliverability-evaluator | every 15 min and on each event | Per-tenant and account-wide rates → pause, lift, alert; stale `ops_heartbeat` → alert | NFR-023, NFR-029 |
| account-lifecycle | hourly | Deletion at the Operator-set `deletion_due_at`; expired grants closed | R-018, R-020, NFR-015, NFR-038 |
| file-cleanup | hourly | Deletes import files older than 24 h or finished, export archives older than 7 days | NFR-040 |
| retention | daily 04:00 | `email_event` and `unmatched_email_event` > 35 days, expired tokens and invitations, removed users > 30 days | NFR-036 |
| audit-purge, weekly-dump, backup-env (ops) | daily 04:30; Sunday 02:00; manual at every key rotation | Deletes audit rows > 12 months; `pg_dump` → `age` → second-region bucket; `.env` → `age` → `secrets/` and offline copy (ADR-0009) | NFR-007, NFR-036, NFR-025, NFR-002 |

## Data
<!-- Entities/assets, key fields, ownership, retention, personal-data flags. -->
PostgreSQL schema managed by Flyway; random UUID primary keys. PD = personal data; "processor" = brokerage client data (NFR-010); "controller" = RenewalDesk's own data.

### Entities
| Entity | Key fields | Tenant-scoped (RLS) | PD | Retention |
|---|---|---|---|---|
| `tenant` | name, reply_to, postal address, phone, orias_number, lead_time_days (90), declared_book_size, access_state, read_only_reason (`free_period_ended`/`payment_failed`/`subscription_ended`/`closed`), read_only_since, closed_at, deletion_due_at, free_period_started_at, free_period_ends_at, payment_link_url, dpa_version, dpa_accepted_at, dpa_accepted_by, sending_paused, paused_reason, pause_lifted_at, active_grant_id | own policy (ADR-0002) | controller (contact details) | Tombstone after deletion (NFR-036) |
| `app_user` | tenant_id, email (unique), password_hash, role (`ADMIN`/`MEMBER`), status (`invited`/`active`/`removed`), totp_secret_enc, totp_last_step, mfa_enrolled_at, failed_attempts, throttled_until, last_sign_in_at | yes (pre-tenant lookup: `auth_lookup`, ADR-0002) | controller | With tenant (NFR-015); removed users after 30 days |
| `recovery_code`; `invitation`, `password_reset` | tenant_id, user ref, code_hash, used_at; tenant_id, token_hash, email, expires_at, used_at | yes (tenant-admin table; tenant-bound token) | controller | With user; 7 days after expiry |
| `operator_user`, `operator_recovery_code`; `spring_session*` | email, password_hash, totp fields, code hashes; Spring Session JDBC tables | no | controller; session IDs | While staff; expiry |
| `client` | tenant_id, name, email, email_status (`ok`/`missing`/`bounced`/`complained`), phone, address fields, objected_at | yes | processor | Until the tenant's deletion date (NFR-015); delete ≤ 1 min (NFR-016) |
| `policy` | tenant_id, client_id, insurer (≤ 60), policy_type (≤ 60), policy_number (nullable), renewal_date, term_months, premium, renewal_status | yes | processor | Same as client |
| `renewal_outcome` | tenant_id, policy_id, cycle_renewal_date, outcome (`RENEWED`/`LOST`), premium, decided_by, decided_at | yes | processor | Same as client |
| `reminder_batch` | tenant_id, status (`DRAFT`/`APPROVED`/`DONE`), created_at, approved_by, approved_at | yes | — | Same as client |
| `reminder_item` | tenant_id, batch_id, policy_id, client_id, cycle_renewal_date, recipient_email, state, removed_reason, attempts, next_attempt_at, uncertain_since, provider_message_id, objection_token_hash, template_version, last_error_code, sent_at; unique `(batch_id, policy_id, cycle_renewal_date)` | yes | processor | Same as client (reminder history, R-019) |
| `email_event`; `unmatched_email_event` | tenant_id, item_id, type, occurred_at; type, occurred_at, email_hmac | yes; no (Operators only) | —; pseudonymous | 35 days |
| `suppression` | tenant_id, email_hmac, key_id, created_at | yes | pseudonymous | Until the tenant is deleted |
| `import_job` | tenant_id, user_id, object_key, file_name, mapping (jsonb), counts, status, timestamps | yes | file name only | 30 days (metadata) |
| `support_grant` | tenant_id, granted_by, granted_at, expires_at (≤ 24 h), revoked_at, revoked_by | yes | — | 12 months |
| `audit_event` | tenant_id, actor_type (`user`/`operator`/`system`/`client`), actor_id, action, target_type, target_id, meta (jsonb: IDs, counts, dates only), ip, at | yes | controller (user IDs, IP) | 12 months (NFR-007) |
| `operator_audit_event` | actor_id, action, target_type, target_id, meta, ip, at | no (Operators only) | controller | 12 months (NFR-007) |
| `journal_outbox` | kind (`objection`/`client_deleted`/`tenant_deleted`/`user_removed`), tenant_id, subject ID or email HMAC + key_id, at | no (IDs and HMACs only) | pseudonymous | Until shipped; bucket copy 30 days (ADR-0009) |
| `sending_state`, `ops_heartbeat`, `shedlock` | single row account_paused, since, reason; job, last_success_at; ShedLock table | no | — | — |

Files: `tenants/<id>/imports/<job>.enc` (≤ 24 h, AES-GCM with `FILE_ENCRYPTION_KEY`) and `tenants/<id>/exports/<run>.zip` (7 days, AES-256 zip with a one-time password, ADR-0012). Neither is backed up (NFR-008, NFR-040).

### Renewal status and outcomes
- Transitions: an item `SENT` or `UNKNOWN` sets "reminder sent", an item `BOUNCED` or `FAILED` sets "to do" again; users can set any status; "lost" can be reopened.
- "Renewed" (R-008, R-024) writes `renewal_outcome(RENEWED)` for the current cycle, moves `renewal_date` forward by `term_months` (pre-filled, editable) and sets "to do". "Lost" writes `renewal_outcome(LOST)`. Both remove the policy's `PROPOSED`/`QUEUED` items (ADR-0004).
- M-01 = policies in `TODO` or `REMINDER_SENT` whose `renewal_date < today − 15 days`.

### Retention and deletion
| Trigger | Effect | Backups | Source |
|---|---|---|---|
| Client deleted by user | Rows deleted at once; suppression hash kept if the client objected | Out of snapshots and dumps ≤ 30 days | NFR-016 |
| Read-only switch by the Operator (free period ended, payment failing, subscription ended) | Exports on request; deletion date set by the Operator; D-7 and D-1 warnings by hand | — | R-018, NFR-015 |
| Account closed by an Admin | Read-only; deletion date set by the Operator after the export and paid-through checks | — | R-020, NFR-015 |
| Deletion date reached | All tenant rows deleted, tombstone kept, audit events kept until 12 months old | ≤ 30 days | NFR-015, NFR-036 |
| Import file / export archive / privacy journal | Deleted at commit or cancel (≤ 24 h) / after 7 days / second-region objects after 30 days (IDs and HMACs only) | n/a | NFR-040, NFR-015, NFR-016 |
| Support emails, incl. billing-change notices, export deliveries and Admin-change emails | Deleted 12 months after the thread's last message | n/a | NFR-036, NFR-038 |
| Pilot-Admin list (support mailbox) | Current Admins only; removed entries and superseded versions deleted at the monthly purge; a brokerage's entry at its deletion | n/a | NFR-030, NFR-036 |
| Invoices | Kept by Stripe; downloaded monthly by the owner for the 10-year archive | n/a | NFR-036 |

### Migrations
Flyway runs as a one-shot `migrate` container under `rd_owner` before the new app container starts (ADR-0001); `rd_app` cannot run DDL. Every migration is backward compatible with the running release (expand, then contract) and ships a down-script or a forward-fix note (NFR-031). A new tenant table ships its RLS policy in the same migration, and a new SECURITY DEFINER function joins the allow-list; the schema test enforces both (ADR-0002).

## Integrations
| External party | Purpose | Interface | Limits / terms | Failure handling |
|---|---|---|---|---|
| Brevo | Reminder and system email; delivery and bounce events | SMTP relay (STARTTLS) and HTTPS webhooks with a secret header ([create-webhook](https://developers.brevo.com/reference/create-webhook)) | Price, suspension thresholds, DPA, data location and multi-tenant sending assumed (C-12). SMTP rate limits and header handling: A-022. | Retry ≤ 24 h, ambiguous outcomes held as `UNKNOWN` (ADR-0004); pauses (NFR-023); on suspension, account-wide pause and a second provider within ≤ 5 business days (RISK-002, ADR-0005) |
| Stripe | Pilots' payment links, subscriptions, invoices, no-code customer portal | None from the app: links on the billing page; the owner works in the Dashboard | Fees in nfr.md. Payment Links support subscriptions, Smart Retries, Stripe Tax and `client_reference_id` ≤ 200 characters ([Payment Links](https://docs.stripe.com/payment-links), [URL parameters](https://docs.stripe.com/payment-links/url-parameters)); no manual tax-rate parameter ([API](https://docs.stripe.com/api/payment-link/create)); portal quantity changes off by default ([portal settings](https://docs.stripe.com/customer-management/configure-portal)) | Twice-weekly check (NFR-028); a due invoice not issued by Stripe is issued by hand (nfr.md); app access unaffected |
| Scaleway Managed PostgreSQL | Primary data | JDBC over TLS, private network | DB-DEV-S, no SLA (NFR-025); snapshot retention set to 30 days (A-018, A-024) | Restore runbooks (ADR-0009) |
| Scaleway Object Storage | Import files, export archives; weekly dumps in a second region | S3 API, presigned GET for exports ([presigned URLs](https://www.scaleway.com/en/docs/object-storage/troubleshooting/presigned-url-errors/)) | Prices in nfr.md; second region: A-021 | User retries import; the Operator re-runs an export; dump failure → owner alert |
| Sentry (EU); UptimeRobot Solo | Error tracking; downtime and alert monitors | Java SDK with `sendDefaultPii=false` and `beforeSend` scrubber; HTTPS checks of `/health` and `/health/alerts` | Free Developer plan, EU region fixed at org creation (nfr.md); €10/month, keyword monitoring included ([pricing](https://uptimerobot.com/pricing/), verified 2026-10-17) | Logs remain (NFR-029); Sentry alert emails as second channel |
| OVHcloud Email Pro (ADR-0011) | Support mailbox, pilot-Admin list, manual notices | IMAP/SMTP, webmail | €1.59/month, France ([Email Pro](https://www.ovhcloud.com/fr/emails/email-pro/)); DPA annex (A-025) | Phone to the owner; MX change to another host |
| Gandi | Domain, DNS (app, sending subdomain, SPF, DKIM, DMARC, support MX) | Gandi console | nfr.md | Auto-renew on; zone export kept |

GitHub and the Scaleway Container Registry: ADR-0008. Sub-processors receiving client data (NFR-010 list, NFR-037 register): Scaleway, Brevo, Sentry (scrubbed errors only), OVHcloud (support mailbox). Stripe receives billing data only.

## Tenancy and access
<!-- tenancy model, isolation point, roles and permissions -->
### Isolation
- One brokerage = one tenant, shared schema with RLS (ADR-0002). Isolation points: the database (RLS on every tenant table, pre-tenant mechanisms); object storage keys built server-side under `tenants/<id>/`; jobs and the export script (per-tenant transactions under RLS); logs and Sentry (IDs only); the audit log (tenant rows vs `operator_audit_event`).
- No in-memory cache of tenant data; any later cache keys on `tenant_id` and gets an isolation test (NFR-001).

### Roles and permissions
Server-side checks use `@PreAuthorize` on every controller method; the endpoint × role matrix test covers every handler mapping (NFR-006).

| Capability | Admin | Member | Operator (no grant) | Operator (active grant, Q-063) |
|---|---|---|---|---|
| Clients, policies, statuses, import | ✔ | ✔ | ✘ | ✔ (audit-logged) |
| Pipeline, at-risk list, batches (view, remove items, preview) | ✔ | ✔ | ✘ | view only |
| Approve a batch | ✔ | ✔ | ✘ | ✘ (R-012) |
| Users, roles, MFA reset of a Member | ✔ | ✘ | ✘ | ✘ |
| MFA reset of a tenant's only Admin, after a call-back (Q-061) | ✘ | ✘ | ✔ | ✔ |
| Brokerage settings, DPA acceptance | ✔ | ✘ | ✘ | ✘ |
| Billing page (payment link, portal link) | ✔ | ✘ | ✘ | ✘ |
| Account closure; data-return export request (by email, verified by call-back) | ✔ | ✘ | ✘ | ✘ |
| Audit log of the tenant; grant or revoke support access | ✔ | ✘ | ✘ | ✘ |
| Create tenant, first Admin invitation, tenant list, pause lift | ✘ | ✘ | ✔ | ✔ |
| Payment link, read-only switch, deletion date (audit-logged, visible to Admins) | ✘ | ✘ | ✔ | ✔ |
| Run `export-tenant` (infrastructure access, NFR-039) | ✘ | ✘ | ✔ | ✔ |

### Operator support access
An Admin creates a grant of 1–24 h (default 4 h) and can revoke it at any time (NFR-038). The Operator's support session carries `grantId`; `TenantContext` takes the tenant from the grant, and each request re-checks it. Every request under a grant writes an audit event (method, route template, target IDs) visible to the tenant's Admins; a banner shows the Operator the remaining time.

### Account states
```mermaid
stateDiagram-v2
  [*] --> PENDING: Operator creates tenant (R-022)
  PENDING --> FREE_PERIOD: first Admin sign-in (14 days)
  FREE_PERIOD --> ACTIVE: Operator records the subscription
  FREE_PERIOD --> READ_ONLY: Operator, free period ended unpaid
  ACTIVE --> READ_ONLY: Operator, payment failing 7 days or subscription ended
  FREE_PERIOD --> READ_ONLY: Admin closes (closed)
  ACTIVE --> READ_ONLY: Admin closes (closed)
  READ_ONLY --> ACTIVE: Operator, subscription paid (not when closed)
  READ_ONLY --> DELETED: deletion job at the Operator-set date
```
- In `READ_ONLY`, users can sign in, read everything, open the billing page, close the account and manage their own password and MFA. Every other write returns `409 ACCOUNT_READ_ONLY`. Batch preparation and sending stop (R-018). Admins can still request a data-return export (R-019).

## API surface
<!-- resources, versioning, error model -->
### Conventions
- JSON REST under `/api/v1`, consumed only by the bundled SPA, backward compatible across one release (two-container swap); a breaking change gets `/api/v2`. ISO dates, money as decimal strings in EUR, UUID IDs. Lists take `?page&size` (size ≤ 100) and return `{items, page, size, total}`, with whitelisted sort keys. Session cookie and `X-XSRF-TOKEN` on every state-changing call.

### Resources
| Area | Endpoints | Requirements |
|---|---|---|
| Session and account | `POST/DELETE /session`, `POST /session/mfa`, `GET /me`, `POST /me/mfa/enrolment`, `POST /me/mfa/enrolment/confirm`, `POST /me/recovery-codes`, `PUT /me/password`, `POST /password-resets`, `POST /password-resets/{token}`, `GET/POST /invitations/{token}` | R-003, NFR-002–NFR-005 |
| Users | `GET/POST /users`, `PATCH/DELETE /users/{id}`, `POST /users/{id}/mfa-reset` | R-002 |
| Clients and policies | `GET/POST /clients`, `GET/PUT/DELETE /clients/{id}`, `GET/POST /clients/{id}/policies`, `GET/PUT/DELETE /policies/{id}`, `POST /policies/{id}/status` (`todo`, `reminder_sent`, `renewed` with optional `nextRenewalDate`, `lost`) | R-004, R-005, R-008, R-024 |
| Import | `POST /imports` (multipart), `GET/DELETE /imports/{id}`, `PUT /imports/{id}/mapping`, `GET /imports/{id}/preview`, `GET /imports/{id}/rejected.csv`, `POST /imports/{id}/commit` | R-006, R-007 |
| Pipeline, at-risk | `GET /pipeline?from&to&insurer&policyType&status`, `GET /pipeline/{yyyy-mm}/policies`, `GET /at-risk` | R-009, R-010 |
| Batches | `GET /batches/current`, `POST /batches/current/refresh`, `GET /batches`, `GET /batches/{id}`, `DELETE /batches/{id}/items/{itemId}`, `GET /batches/{id}/items/{itemId}/preview`, `POST /batches/{id}/approve` | R-011, R-012 |
| Settings and DPA | `GET/PUT /settings`, `GET /dpa`, `POST /dpa/acceptance` | R-016, NFR-010 |
| Billing and closure | `GET /billing`, `POST /account/closure` | R-017, R-020 |
| Audit and support | `GET /audit-events`, `GET/POST /support-grants`, `DELETE /support-grants/{id}` | NFR-007, NFR-038 |
| Operator | `GET/POST /operator/tenants` (optional pre-assigned `id`), `GET /operator/tenants/{id}`, `POST /operator/tenants/{id}/admin-invitation`, `PUT /operator/tenants/{id}/payment-link`, `POST /operator/tenants/{id}/access-state` (`ACTIVE` or `READ_ONLY` + reason), `PUT /operator/tenants/{id}/deletion-date` (date, paidThrough, openExportsChecked), `POST /operator/tenants/{id}/users/{userId}/mfa-reset` (sole Admin, Q-061), `POST /operator/support-sessions` (grantId), `DELETE /operator/support-sessions/current`, `GET/POST /operator/sending`, `GET /operator/audit-events` | R-017, R-018, R-020, R-022, NFR-038 |
| Client errors | `POST /client-errors`: forwarded to Sentry only with a valid session; 10 per IP per minute, 30 per session per hour; body ≤ 8 KB, scrubbed; no DB access | NFR-029, NFR-037 |

### Public endpoints
Outside `/api`, no session; tenant resolution and tests per [ADR-0002](../decisions/ADR-0002-tenant-isolation-rls.md#consequences): `GET/POST /o/{token}` (R-014); `POST /webhooks/brevo/{secret}` (secret header and path); `GET /health` (liveness, DB check); `GET /health/alerts` (`OK` or `ALERT` only); static legal pages: privacy notice with cookie list (NFR-018), sub-processor list (NFR-010), terms of sale (NFR-020).

### Error model
- RFC 9457 `application/problem+json`: `type`, `title`, `status`, `detail`, a stable `code`, optional `fieldErrors[{field, code}]`; the SPA maps `code` to French messages.
- Codes: `VALIDATION_FAILED` (field codes include `TEXT_NOT_ALLOWED`, `EMAIL_INVALID`, `URL_NOT_ALLOWED`, `DATE_TOO_EARLY`), `NOT_FOUND`, `FORBIDDEN`, `MFA_REQUIRED`, `MFA_ENROLMENT_REQUIRED`, `ACCOUNT_READ_ONLY`, `DPA_REQUIRED`, `SENDING_PAUSED`, `RATE_LIMITED` (429 with `Retry-After`), `EMAIL_ALREADY_USED`, `LAST_ADMIN`, `DUPLICATE_POLICY`, `IMPORT_TOO_LARGE`, `IMPORT_EXPIRED`, `GRANT_EXPIRED`.
- Another tenant's record returns `404`, never `403`.

## Security
<!-- authN/authZ, secrets, data protection — reference NFR IDs -->
### Authentication
ADR-0003: passwords per CNIL 2022-100 (NFR-003), mandatory TOTP and recovery codes (NFR-002), throttling with the reset-clears-counter rule (NFR-004), sessions with revocation (NFR-005). Operators use the same machinery in a separate table.

### Authorization
Enforced server-side per method with the role matrix (NFR-006) and tenant isolation at the database (NFR-001, ADR-0002); Operator access to client data through grants (NFR-038) or a verified export (NFR-039). Every refusal is logged with IDs only.

### Secrets and keys
- Runtime secrets in `/opt/renewaldesk/.env` (owner-only, mode 600), injected by Docker Compose; CI secrets in GitHub Actions secrets; nothing in the repository or image, enforced by gitleaks (NFR-008, ADR-0008).
- Keys: `DB_APP_PASSWORD`, `DB_OWNER_PASSWORD` (ops and migrate only); `TOTP_ENCRYPTION_KEY` and `FILE_ENCRYPTION_KEY` (256-bit, key ID stored with each ciphertext, rotated by re-encryption); `SUPPRESSION_KEY`; Brevo SMTP credentials and webhook secret; S3 keys; Sentry DSN; the `age` public key (private key offline). No Stripe key exists on the instance (ADR-0006).
- `SUPPRESSION_KEY` cannot be rotated by re-hashing: each `suppression` row stores its `key_id` and checks compute the HMAC under every key ID present. It is generated before the concierge seed (ADR-0010).
- The whole `.env` is `age`-encrypted, kept offline and in the second-region bucket `secrets/`, refreshed at every rotation (ADR-0009); without it a rebuilt instance could not decrypt TOTP secrets or match objections.

### Data protection
- **In transit:** TLS 1.2+ everywhere (Caddy defaults, SMTP STARTTLS required, JDBC `sslmode=verify-full`), HSTS on the app (NFR-008).
- **At rest:** DB encryption at rest enabled at creation, autobackups as Block Storage snapshots (A-024); import files AES-GCM by the app; export archives AES-256 zips with a one-time password (ADR-0012); dumps `age`-encrypted (ADR-0009).
- **Minimisation:** only the C-10 fields (NFR-013). Logs carry IDs and route templates only, kept 30 days. Caddy runs without an access log, so tokens in `/o/{token}`, `/api/v1/invitations/{token}`, `/api/v1/password-resets/{token}`, `/webhooks/brevo/{secret}` and the SPA routes `/invitation/:token`, `/password-reset/:token` are written nowhere; the SPA reports route templates, never `location.href`. Sentry receives no bodies, query strings, token URLs or user emails, through a tested scrubber (NFR-029, NFR-037). The export password and link are printed to the Operator's terminal only.
- **EU residency:** client data stays at Scaleway `fr-par`, the second-region bucket, Brevo (C-12), Sentry EU and the OVHcloud mailbox (France). Stripe receives billing data and the tenant ID only (NFR-012).
- **Cookies:** the session cookie and `XSRF-TOKEN` only (NFR-018).

### Web hardening
- CSP `default-src 'self'`, `frame-ancestors 'none'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`. Uploads are checked by content type and magic bytes, with POI protections on (ADR-0007). The email preview is rendered server-side with escaping in a sandboxed iframe. Payment links render only for `https://buy.stripe.com/` URLs.

### Legal review items (C-03)
First engagement (by 2026-10-30): reminder wording and objection handling (NFR-019, R-014); insurer and policy-type limits (Q-069); whether a spam complaint is an objection (Q-071); the concierge mailer's terms (ADR-0010); the DPA and sub-processor list, including the support mailbox and the Operator's data-return access (NFR-010, C-11, NFR-039). Second engagement: a payment-link invoice sample (NFR-020) and retention periods, support emails included (NFR-036).

## Verification strategy
<!-- How each NFR and kind of requirement will be proven: test levels, tools, environments, evidence produced. -->
Tools: JUnit 5 and Spring Boot Test; Testcontainers PostgreSQL (production major version, real RLS and roles); GreenMail and Toxiproxy; Playwright with `@axe-core/playwright`; Gatling OSS; gitleaks and Trivy. Evidence goes to `docs/lab/evidence/`.

| Subject | Level / tool | Environment | Evidence |
|---|---|---|---|
| Functional requirements (R-002–R-020, R-022, R-024) | Unit tests for rules (eligibility, open-draft rule, validity checks, R-024 roll-forward, at-risk groups incl. "envoi incertain", duplicate keys, deletion-date rule); integration tests per endpoint; E2E for the flows in [ux.md](ux.md#flows) | CI | CI report |
| NFR-001 isolation | Cross-tenant integration test per endpoint, job and script. Pre-tenant entry points of ADR-0002: `auth_lookup` exact match, token and webhook prefix swaps, public routes. Operator entry points: `grant_lookup` with revoked, expired and other-tenant grants; tenant-admin and account-state actions see zero client rows; `OperatorAuditWriter` lands in the target tenant only; `export-tenant` for tenant A holds no row of seeded tenant B and refuses without a tenant. Schema test: single RLS policy, `tenant_id not null`, grant clause, SECURITY DEFINER allow-list. Endpoint-inventory test fails on an untested route. | CI | CI report |
| NFR-002–NFR-005 | E2E: no data before MFA; password-policy unit tests; integration tests per limit and revocation trigger, expired and reused reset links, reset clears the counter | CI | CI report |
| NFR-006, NFR-038 | Endpoint × role matrix incl. Operator with and without a grant; grant expiry and revocation; Operator account-state and billing actions visible in the Admin's log; Admin endpoints never return Operator-global rows. Monthly support-log review: each Stripe-dashboard change has its same-day email to the Admins. | CI, production | CI report, support-log review |
| NFR-007 | Integration test per audited action, including read-only switch, deletion date, payment link and export; UPDATE or DELETE on either audit table as `rd_app` fails; the `rd_owner` purge deletes only rows > 12 months | CI | CI report |
| NFR-008, NFR-009 | gitleaks and Trivy in CI plus the daily Trivy scan of the deployed tag (ADR-0008); TLS scan and header check before launch; log sample review | CI, production | Scan reports, patch dates |
| NFR-010, NFR-011, NFR-017, NFR-019, NFR-036 | Client creation, policy creation and import blocked without DPA; template test (brokerage, RenewalDesk mention, objection link, no free text, forbidden insurer values refused); legal sign-offs (C-03); records dated before 2026-11-02; breach-runbook rehearsal | CI, documents | Sign-offs, rehearsal record |
| NFR-012, NFR-013, NFR-033, NFR-037 | Provider region settings at deploy; DPA register incl. OVHcloud; a Sentry event carries no client field or token URL; anonymous `/client-errors` reports dropped; schema review; import tests with extra columns, both encodings and separators, dd/mm/yyyy, no policy number, 10,000 rows, the pilots' anonymised files | Production setup, CI | DPA register, CI report |
| NFR-014, NFR-016 | E2E: object → re-import → prepare batch → client absent; seed-script HMAC equals the app's; delete client → gone ≤ 1 min; journal objects shipped and replayed; `export-tenant` timed at ≤ 2 min for 10,000 policies | CI, staging (timing) | CI report, timing log |
| NFR-015, NFR-040 | Integration tests: the deletion job runs at the Operator-set date; a date before the rule is refused; file lifecycle. Monthly support-log review: each deletion date matches the recorded paid-through date and no export was open. Bucket lifecycle and snapshot retention checked. | CI, production | CI report, review record |
| NFR-020, NFR-021, NFR-022 | Sample payment-link invoice in the second legal engagement; overseas check recorded at tenant creation; e-invoicing contract by 2027-06-30 (RISK-006); design review: no card field and no Stripe integration in the app; SAQ A eligibility confirmed with Stripe (A-027) and the questionnaire completed before the first pilot invoice | Documents | Sign-off, SAQ |
| NFR-023 | DNS check (SPF, DKIM, DMARC) before the first send; integration tests of both pause rules, lift on address change only, rate after the lift, `blocked` excluded; concierge and pilot batch rates | Production, CI | DNS report, CI report, batch stats |
| NFR-024, NFR-029, NFR-030 | Uptime monthly report. Pre-launch alert test: app stopped, > 5% failed batch, pause, stale `ops_heartbeat`. One outage notice from the OVHcloud mailbox to every listed Admin, in BCC, while the app is stopped. Admin list checked against the user list monthly; support-log review. Integration test (GreenMail): an Admin activated, removed, promoted or demoted sends one email to `SUPPORT_ADDRESS` with only the brokerage name, Admin name and email and change type; a Member change sends none. | Production, staging, CI | Reports, CI report |
| NFR-025, NFR-039 | Quarterly restore test alternating snapshot and dump, post-restore steps in dry run, even quarters decrypt the `.env` copy (ADR-0009). Monthly access-log review: each export has a call-back record, an audit event and a delivery within 5 business days. | Production project | Restore record, access log |
| NFR-026 | Gatling on the NFR-026 dataset (a brokerage with 5,000 policies), production-sized instance: pipeline and at-risk list p95 ≤ 1 s, batch preparation and preview p95 ≤ 2 s for 300 items, import preview of 5,000 rows ≤ 30 s | Staging | Gatling report |
| NFR-027 | Fault injection: SMTP timeout, cut after DATA, worker killed while `SENDING`: no duplicate in GreenMail; `UNKNOWN` after 24 h stays counted and shows "envoi incertain"; items of changed or past-date policies never sent; `reconcile-sends` never re-sends a logged item | CI | CI report |
| NFR-028 | Twice-weekly checks recorded in the support log; integration test: in read-only, no batch can be approved or sent | Production, CI | Support log, CI report |
| NFR-031, NFR-032 | Migration review in the DoD and rehearsal on staging; monthly bill review against nfr.md and [Operating cost additions](#operating-cost-additions), billing alerts where offered | Staging, production | PR checklist, bill review |
| NFR-018, NFR-035 | Playwright cookie check on every page; axe checks in CI on the top 5 screens; manual browser audit and keyboard pass before launch | CI, staging | Report |
| NFR-041 | Concierge storage, handling and DPA records before 2026-11-02; deletion record incl. the HMAC seed file (ADR-0010) | Documents | Records |

## Operability
<!-- deployment, environments, monitoring, backup/restore, rollback -->
### Deployment
- Compose services: `caddy`, `app-a` and `app-b` (swap), `migrate` (one-shot), `ops` (cron). Release (ADR-0008): the CI deploy job connects over SSH, pulls the tag, runs `migrate`, starts the idle app service, waits for `/health`, lets Caddy's health-checked upstream pick it up, stops the old service. Jobs are safe during the overlap (ShedLock, `SKIP LOCKED`); sessions survive (JDBC store).
- App CLIs (`export-tenant`, `replay-journal`, `reconcile-sends`) run as one-off containers of the current image with `rd_app` credentials (`docker compose run --rm app <command>`).
- Non-backward-compatible migrations go in an announced window outside Mon–Fri 08:00–19:00 Paris (NFR-024, NFR-031). Unattended OS security upgrades; images rebuilt on base-image updates (NFR-009). SSH keys only; the security group allows SSH and HTTPS only. Infrastructure sessions use personal accounts and are logged per NFR-039.

### Environments
| Environment | What | Data | When |
|---|---|---|---|
| Local | Owner's machine, Compose with PostgreSQL and GreenMail | Seeded fake data | Always |
| CI | GitHub Actions, Testcontainers | Fixtures | Every push; daily image scan |
| Staging | BASIC2-A2C-4G and DB-DEV-S created by script, deleted after use; email to GreenMail | Generated fake data: the NFR-026 dataset plus a second tenant | Deploy and migration rehearsal, load test, export timing, restore-procedure rehearsal |
| Restore test | Temporary Database Instance in the production project | Client data (production-classified) | Quarterly, deleted the same day (ADR-0009, Q-058) |
| Production | Scaleway fr-par: BASIC2-A2C-4G, DB-DEV-S (encrypted, snapshots 30 days), Object Storage | Client data | — |

### Monitoring and alerts
- **Owner alerts within 5 minutes (NFR-029):** UptimeRobot HTTPS monitor on `/health`; keyword monitor on `/health/alerts`, which returns `ALERT` while any owner alert is active (account-wide pause, a batch with > 5% failed, weekly dump not succeeded for 8 days, audit purge not succeeded for 2 days via `ops_heartbeat`). Each alert also raises a Sentry event tagged `alert`.
- Sentry EU for application errors with scrubbing (NFR-037). JSON logs to daily rolling files, `maxHistory=30`, IDs only (NFR-029). Billing alerts at 80% of the €300 cap where offered (NFR-032).

### Backup and restore
ADR-0009: daily encrypted snapshots kept 30 days (RPO 24 h); weekly `age`-encrypted dump in a second EU region (RPO 7 days on region loss); `age`-encrypted `.env` copy; two runbooks timed against the 8-business-hour RTO; quarterly restore test. Import and export buckets are not backed up (NFR-040). Post-restore steps (paused start, privacy-journal replay, send reconciliation against Brevo's log, A-026) ensure a restore never undoes an objection or erasure and never re-sends a reminder.

### Rollback
Redeploy the previous image tag through the same swap; backward-compatible migrations let the previous release run on the new schema. A faulty migration gets its down-script or forward fix (NFR-031). Data loss is handled by the restore runbooks, never by rollback.

### Operating cost additions
nfr.md 2.0's Operating cost (≈ €81.03/month) holds every item this design priced (IPv4, volume, registry, staging, restore DB, support mailbox, second-region journal and `.env` objects); CI, scanners, Gatling, TOTP and the concierge mailer cost €0. The TEM, Topics and Events and Admin-contact-copy lines are gone with CR-001. One new item:

| Item | Unit cost (source) | Monthly (pilots) | Note |
|---|---|---|---|
| Stripe Tax Basic on the payment links (VAT on invoices, NFR-020) | 0.5% per transaction, no-code integrations ([Stripe Tax pricing](https://stripe.com/fr/tax/pricing)) | ≈ €0.87 (5 seats × €29 × 1.2 = €174) | Q-099. Revenue-proportional Stripe fee, outside the €300 cap (NFR-032) like nfr.md's other Stripe fees. Owner setup before the first pilot link: Stripe Tax on, France registration (ADR-0006). |

### Owner workload (C-05)
Architect's estimate, not measured. Design share: weekly patch and scan review ≈ 2 h/month; monthly bill, invoice, access-log, support-log and uptime reviews ≈ 1.25 h; mailbox purge of threads > 12 months ≈ 0.25 h (ADR-0011); quarterly restore test with dry run 3.5 h (≈ 0.9 h/month). The TEM test send is gone with the standby, so the design share falls from 4.75 to **≈ 4.4 h/month**. CR-001's manual work adds **3.75 h/month** (Q-093: billing and seat counts 1, failed-payment checks 0.5, read-only, warnings and deletion 0.5, exports 0.5, metric reads 1, Admin list 0.25), plus 2 h/month of M-04 observation in pilot weeks 3–6. **Total ≈ 8.1 h/month** (≈ 10.1 h in pilot weeks 3–6), within RISK-008's ≈ 8.5 h/month, before support volume (NFR-030, RISK-007).

### Design-added work (C-02)
One row per separately estimable piece of work the design adds beyond the brief's wording (Q-076, C-02, KC-04). The last column is the owner's. Concierge-only operations before coding (ADR-0010) and the owner's Stripe Dashboard setup are outside the backlog.

| # | Work | Component / ADR | Traces (R/NFR/Q) | Owner estimate (h) |
|---|---|---|---|---|
| 1 | `auth_lookup` SECURITY DEFINER function, sign-in and reset-request wiring, cross-tenant tests | Identity and access / ADR-0002 | NFR-001, R-003 | 3 |
| 2 | Tenant-bound token format for invitation, reset and objection links, with prefix-swap tests | Identity, Reminders / ADR-0002 | NFR-001, R-002, R-014 | 2 |
| 3 | Webhook tenant resolution from the `X-RD-Item` prefix, `unmatched_email_event` table, tests | Sending / ADR-0002, ADR-0005 | NFR-001, R-015 | 2 |
| 4, 9–11, 14, 15, 24–27 | Removed by CR-001 (Q-078 – Q-087): 4 Stripe webhook tenant resolution (1.5); 9 `operator-snapshots`, `tenant_metric`, metrics page (2); 10 `admin_contact`, operator CSV (1); 11 `contacts-copy` and its outage procedure (1.5); 14 TEM standby (3); 15 M-04 review timing (1); 24 late-trial Checkout path (1); 25 Checkout address re-check (1); 26 failed-payment email to Admins (1); 27 app-computed closure deletion date (0.5) | — | — | removed (13.5) |
| 5 | Client-table grant clause (`grant_active()`, `app.grant_id`) and schema test | Tenant context / ADR-0002 | NFR-001, NFR-038 | 2 |
| 6 | `grant_lookup` function, support-session start from a grant ID, tenant-list grant badge, tests | Operator console / ADR-0002 | NFR-038, Q-063 | 2 |
| 7 | Tenant-admin context for the first Admin invitation and sole-Admin MFA reset, with tests | Operator console / ADR-0002, ADR-0003 | R-022, Q-061, NFR-001 | 2 |
| 8 | `OperatorAuditWriter`, `operator_audit_event` table and Operator audit view | Audit / ADR-0002 | NFR-007, NFR-038 | 2 |
| 12 | Audit purge ops job as `rd_owner`, with the `rd_app` no-delete test | ops container / ADR-0002 | NFR-007, NFR-036 | 1 |
| 13 | `ops_heartbeat` table, ops job heartbeats, stale-heartbeat alert | ops container / ADR-0009 | NFR-029, NFR-025 | 1.5 |
| 16 | "Envoi incertain": unknown-resolver, at-risk tag independent of status, status-dialog notice | Reminders, Pipeline / ADR-0004 | Q-068, NFR-027, R-010 | 2 |
| 17 | Item validity checks at approval and send, removal of items on renewed, lost or date change | Reminders / ADR-0004 | R-011, NFR-027 | 2 |
| 18 | Open-draft rule and `(batch_id, policy_id, cycle_renewal_date)` unique index, with unit tests | Reminders / ADR-0004 | R-011, R-012 | 1 |
| 19 | Immediate > 5% failed alert at the `FAILED` transition | Sending / ADR-0004 | NFR-029 | 0.5 |
| 20 | Insurer and policy-type text rules at entry, import and in the template test | Book, Import / ADR-0007 | Q-069, NFR-019 | 1 |
| 21 | Optional policy number, fallback duplicate key, "Doublon possible" flag, form warning | Import, Book / ADR-0007 | Q-070, R-007 | 2 |
| 22 | Per-tenant pause lift rules (changed address only, window from the last lift) | Sending | Q-071, NFR-023 | 1 |
| 23 | Account-wide rate including unmatched events; `blocked` event mapping | Sending / ADR-0005 | NFR-023 | 1 |
| 28 | Suppression `key_id` and multi-key matching | Reminders | NFR-014 | 1 |
| 29 | Concierge seed script, HMAC equality test, pre-assigned tenant UUID | ops container, Operator console / ADR-0010 | NFR-014, NFR-041 | 1.5 |
| 30 | Operator credentials: ops reset command, `operator_recovery_code` table | Identity and access / ADR-0003 | R-003, NFR-002 | 1.5 |
| 31 | Reset clears the sign-in lock; per-Admin invitation limit | Identity and access / ADR-0003 | NFR-004 | 1 |
| 32 | Logging hygiene: no Caddy access log, route templates, SPA route-template error reports, token scrubber | Web client, Edge / Security | NFR-029, NFR-037 | 2 |
| 33 | `/client-errors` session-only forwarding, per-IP and per-session limits | Web client / Security | NFR-029, NFR-037 | 1 |
| 34 | Daily Trivy scan of the deployed image | CI / ADR-0008 | NFR-009 | 0.5 |
| 35 | Privacy journal: `journal_outbox`, writes, `journal-shipper`, bucket and lifecycle | Background jobs / ADR-0009 | NFR-014, NFR-016 | 3 |
| 36 | `replay-journal` CLI | Background jobs / ADR-0009 | NFR-014, NFR-016, NFR-025 | 1.5 |
| 37 | `reconcile-sends` CLI against the provider message log, plus the paused-start switches | Sending / ADR-0009, ADR-0004 | NFR-027, NFR-025 | 3 |
| 38 | `backup-env` ops script and runbook 2 step | ops container / ADR-0009 | NFR-025, NFR-002 | 1 |
| 39 | Restore runbooks and verification script | Operability / ADR-0009 | NFR-025, NFR-039 | 2 |
| 40 | Support mailbox setup: OVHcloud account, MX and SPF, DPA record, footer text | Integrations / ADR-0011 | NFR-030, NFR-037 | 1 |
| 41 | Pilot billing and manual account state (CR-001 cut 12): the billing page, Operator actions for the payment link, read-only switch and deletion date with the date-rule check, free-period flag on the tenant list, active-user count on the tenant detail, and their audit events | Billing (pilot), Account lifecycle, Operator console / ADR-0006 | R-017, R-018, R-020, R-022, NFR-007, NFR-015, Q-102 | 3 |
| 42 | `export-tenant` script (CR-001 cut 13): RLS-scoped CSVs, AES-256 zip, presigned link, audit event, cross-tenant and timing tests | Data-return export / ADR-0012 | R-019, NFR-016, NFR-039, NFR-040, Q-102 | 3 |
| 43 | Admin-change email to the support address: triggers, template, `SUPPORT_ADDRESS` setting, GreenMail test | Notifications, Identity and access / ADR-0011 | NFR-030, R-002, Q-101, Q-102 | 1 |

Arithmetic: surviving Q-076 rows carry 48 h (61.5 h − 13.5 h for rows 4, 9–11, 14, 15, 24–27). **248 h = 247 h + 48 h − 53 h requirement cuts (R-023 8, R-019 screen 5, R-017 24, R-018 12, NFR-034 4) + 6 h (rows 41 and 42, confirmed at 3 h each, Q-102). Row 43 adds 1 h (Q-101): 249 h, 1 h under C-02's 250 h.**

## Decisions
<!-- Index of ADRs with one line each. -->
| ADR | Decision | Status |
|---|---|---|
| [ADR-0001](../decisions/ADR-0001-modular-monolith-single-instance.md) | One modular Spring Boot app (API, SPA, jobs) in Docker Compose behind Caddy on one Scaleway instance (Q-052) | draft |
| [ADR-0002](../decisions/ADR-0002-tenant-isolation-rls.md) | Shared schema, `tenant_id not null`, single RLS policy per table, Hibernate discriminator. Named pre-tenant mechanisms (`auth_lookup`, tenant-bound tokens and event references) and Operator entry points (`grant_lookup`, tenant-admin context, account-state actions, grant clause, `OperatorAuditWriter`, export script). Audit purge as `rd_owner`. | draft |
| [ADR-0003](../decisions/ADR-0003-authentication-sessions-mfa.md) | Own accounts, server sessions in PostgreSQL, Argon2id, TOTP and recovery codes (Q-054); sole-Admin recovery after call-back (Q-061) | draft |
| [ADR-0004](../decisions/ADR-0004-background-jobs-at-most-once-sending.md) | Database-backed jobs, at-most-once send state machine, validity checks, open-draft rule; `UNKNOWN` stays counted (Q-068) | draft |
| [ADR-0005](../decisions/ADR-0005-email-delivery-smtp-standby-provider.md) | SMTP relay behind one adapter, Brevo only; no standby provider in the MVP; switch target ≤ 5 business days (Q-083, RISK-002) | draft |
| [ADR-0006](../decisions/ADR-0006-stripe-billing-per-seat.md) | One Stripe payment link per pilot and the no-code portal (cancel at period end, no quantity changes); seats, read-only and deletion dates set by the Operator; no Stripe integration in the app (CR-001); VAT through Stripe Tax (Q-099); billing from subscription day (Q-100) | draft |
| [ADR-0007](../decisions/ADR-0007-import-pipeline.md) | Import from an encrypted stored file re-parsed per step; invalid-email rows imported without email (Q-062); optional policy number (Q-070); text limits (Q-069) | draft |
| [ADR-0008](../decisions/ADR-0008-code-hosting-ci-supply-chain.md) | GitHub Free, Actions, gitleaks and Trivy, daily scan of the deployed image, Scaleway registry (Q-053, Q-059) | draft |
| [ADR-0009](../decisions/ADR-0009-environments-backup-restore.md) | On-demand seeded staging; 30-day snapshots plus weekly `age` dump in a second region; production-classified restore tests (Q-056, Q-058); post-restore steps; encrypted `.env` copy | draft |
| [ADR-0010](../decisions/ADR-0010-concierge-test-mailer.md) | Concierge test mailer: Brevo free plan after the C-12 check, TEM script kept as concierge-only fallback (Q-060); handling rules; objections seeded as HMACs | draft |
| [ADR-0011](../decisions/ADR-0011-support-mailbox.md) | EU support mailbox on OVHcloud Email Pro (Q-074); pilot-Admin list, kept current by the app's Admin-change email (Q-101), and manual notices sent from it | draft |
| [ADR-0012](../decisions/ADR-0012-operator-data-return-export.md) | Operator-run `export-tenant` script under RLS; AES-256 archive through export storage, link by email, password by phone (R-019, Q-090) | draft |

## Open design questions
<!-- optional -->
Inferences confirmed by the owner (2026-10-17): Java / Spring Boot + Angular (C-07); Scaleway EU hosting — BASIC2-A2C-4G instance, managed PostgreSQL DB-DEV-S, object storage (nfr.md Operating cost, NFR-037); Brevo, Stripe hosted Checkout/Portal, Sentry EU, UptimeRobot Solo, Gandi DNS within €300/month (C-04, C-08, NFR-032); operated by the owner alone (C-05, RISK-007); one brokerage = one tenant, isolation at the data layer, separate Operator role (NFR-001, C-11). CR-001 (Q-078 – Q-097) supersedes the parts of Q-055, Q-057, Q-064, Q-073 and Q-076 that concern the cut rows, and replaces hosted Checkout/Portal by payment links.

| ID | Question | Answer / status | Date |
|---|---|---|---|
| Q-052 | Runtime and deployment shape? | One Spring Boot app (web + background jobs) in Docker Compose with a reverse proxy on the single Scaleway instance, managed PostgreSQL. | 2026-10-17 |
| Q-053 | Code hosting and CI? | Private GitHub repository, GitHub Actions, Dependabot and secret scanning. | 2026-10-17 |
| Q-054 | Second-factor method (NFR-002, RISK-009)? | Authenticator app (TOTP) plus one-time recovery codes. | 2026-10-17 |
| Q-055 | Fallback for Brevo failure or suspension (RISK-002)? | Second EU email provider set up and DNS-authenticated in advance, switched manually by the owner; same C-12 checks and DPA (NFR-037). | 2026-10-17 |
| Q-056 | Staging environment? | Small staging environment (smallest instance + own small database, seeded non-client data only), switched on when needed; used for restore and load tests. | 2026-10-17 |
| Q-057 | Which second email provider (ADR-0005)? | Scaleway TEM as the manual standby (ADR-0005 option A). | 2026-10-17 |
| Q-058 | Where does the quarterly production restore test run, given Q-056 keeps staging free of client data (ADR-0009)? | Temporary database in the production project, deleted the same day, with the NFR-039 notice (ADR-0009 option A). | 2026-10-17 |
| Q-059 | Secret scanning on a GitHub Free private repo, where the native feature is unavailable (ADR-0008)? | gitleaks in GitHub Actions plus a pre-commit hook (ADR-0008 option A). | 2026-10-17 |
| Q-060 | Concierge test mailer (ADR-0010), needed before 2026-11-02? | Brevo free plan once the owner's C-12 check passes by 2026-10-30; Scaleway TEM script as fallback (ADR-0010 option A). | 2026-10-17 |
| Q-061 | Recovery when a tenant's only Admin loses phone and recovery codes (ADR-0003)? | Operator MFA reset after a call-back to the brokerage's recorded phone, audit-logged and visible to Admins. | 2026-10-17 |
| Q-062 | Import rows with an invalid email or a domain without MX (ADR-0007)? | Import the policy with the email empty and flag the row; NFR-023's import rule read as rejecting the address, not the row (ADR-0007). | 2026-10-17 |
| Q-063 | What may an Operator do under a support grant ([Roles and permissions](#roles-and-permissions))? | View everything and edit clients, policies and imports; no batch approval, users, settings, billing actions, export or closure. | 2026-10-17 |
| Q-064 | How are M-01, M-03, M-04, M-05 and M-08 measured from application data? | Operator-console page with per-tenant counts only (no client data); fit within the 247 h estimate checked at planning (C-02). | 2026-10-17 |
| Q-065 | Two readings of approved text: (a) R-010's "within the lead time" includes "to do" renewals whose date has passed; (b) NFR-023's account-wide "all sending pauses" covers reminders, not system emails to broker users. | (a) Yes — past "to do" renewals stay on the at-risk list until an outcome is recorded. (b) Only client reminders pause; system emails to broker users continue. Both are now written into brief 2.0 (R-010) and nfr 2.0 (NFR-023) by CR-001; no GATE-3 confirmation needed. | 2026-10-17 |
| Q-066 | nfr.md's Operating cost omits the production IPv4 and instance volume (≈ €5.55/month, [Operating cost additions](#operating-cost-additions)). | Kept in [Operating cost additions](#operating-cost-additions); folded into nfr.md at the next change request. | 2026-10-17 |
| Q-067 | Threat-model findings T-024 (MFA on provider consoles: Scaleway, Gandi, Stripe, Brevo, GitHub, Sentry) and T-025 (unverified brokerage reply-to address). | (a) T-024: operating rule — MFA on every provider account before client data reaches it — written into conventions at phase 5; RISK-011's mitigation gains this rule at the next risks.md change request. (b) T-025: accepted by the owner as a low risk, to be entered in risks.md as a new RISK at the next change request (approved risks.md cannot be edited in this phase). | 2026-10-17 |
| Q-068 | Send with unknown outcome after 24 h (design-audit-1 #5, R-011)? | Stays counted as reminded; shown in the at-risk list as "envoi incertain" for manual follow-up; never re-proposed automatically. | 2026-10-17 |
| Q-069 | Insurer and policy-type text printed in reminders (design-audit-1 #8, NFR-019)? | ≤ 60 characters, no URLs, no "%" or "€", checked at entry, at import and by a template test; confirmed in the first legal engagement (C-03). | 2026-10-17 |
| Q-070 | Policy number in imports (design-audit-1 #9)? | Optional; duplicates on (insurer, policy number) when present, else (client, insurer, policy type, renewal date). | 2026-10-17 |
| Q-071 | Per-tenant pause lift and "corrected" address (design-audit-1 #6, NFR-023, Q-050)? | "Corrected" = the address value changed; the pause lifts when no client is in bounced/complained; the rate counts only events after the lift; the legal review (C-03) is asked whether a complaint must be treated as an objection. | 2026-10-17 |
| Q-072 | How do this phase's changes to approved artifacts (risks.md, nfr.md, brief R-010 wording) get recorded? | Held in [Pending changes to approved artifacts](#pending-changes-to-approved-artifacts) through GATE-3; applied by /ai-lab:change-request right after GATE-3, before planning. | 2026-10-17 |
| Q-073 | NFR-028 promises failed-payment email warnings "to Admins", but Stripe emails only the customer's single billing email (design-audit-1 minor). (a) The app emails every Admin on `invoice.payment_failed` — one system email, ≈ 1–2 h against C-02's 3 h margin (Recommended); (b) keep Stripe's email to the billing address plus the in-app `past_due` banner, and record that reading of NFR-028 in the next change request. | (a) The app emails every Admin on `invoice.payment_failed`. | 2026-10-17 |
| Q-074 | Support mailbox provider (design-audit-1 #13, ADR-0011)? (a) OVHcloud Email Pro, €1.59/month, France, published DPA (Recommended); (b) Gandi Standard mailbox, €4.99/month, "Europe", DPA not found. | (a) OVHcloud Email Pro (ADR-0011). | 2026-10-17 |
| Q-075 | Response to all findings remaining after the second audit pass (design-audit-2)? | Fix all now with the auditor's recommended fixes in one revise pass; GATE-3 opens without a third audit. | 2026-10-17 |
| Q-076 | Hours the design adds to the 247 h backlog (design-audit-2 #6, C-02 ceiling 250 h, KC-04 300 h)? | Owner's estimate per row of [Design-added work](#design-added-work-c-02): "1: 3, 2: 2, 3: 2, 4: 1.5, 5: 2, 6: 2, 7: 2, 8: 2, 9: 2, 10: 1, 11: 1.5, 12: 1, 13: 1.5, 14: 3, 15: 1, 16: 2, 17: 2, 18: 1, 19: 0.5, 20: 1, 21: 2, 22: 1, 23: 1, 24: 1, 25: 1, 26: 1, 27: 0.5, 28: 1, 29: 1.5, 30: 1.5, 31: 1, 32: 2, 33: 1, 34: 0.5, 35: 3, 36: 1.5, 37: 3, 38: 1, 39: 2, 40: 1" — total 61.5 h; 247 h + 61.5 h = 308.5 h, above the C-02 ceiling (250 h) and above the KC-04 kill line (300 h). | 2026-10-17 |
| Q-077 | KC-04 fired (308.5 h > 300 h): stop, re-scope, or approve as designed? | Hold GATE-3; run /ai-lab:change-request now to re-scope back under the C-02 ceiling, together with the held changes of Q-072; then resume /ai-lab:design (revise for the change-request outcome, then GATE-3). Owner: "I don't want to stop the project." | 2026-10-17 |
| Q-098 | Which ADRs without an owner answer do you accept as recommended: ADR-0002, ADR-0004, ADR-0007, ADR-0012? | All four, as recommended. | 2026-10-17 |
| Q-099 | ADR-0006: how do pilot invoices carry 20% VAT, given payment links take no manual tax rate (NFR-020)? (A) payment links with Stripe Tax Basic, 0.5% per transaction (Recommended); (B) Dashboard subscriptions with emailed invoices, through a change request weakening R-017. | (A) Stripe Tax Basic on the payment links. Owner: "under €1/month is fine." | 2026-10-17 |
| Q-100 | ADR-0006: a pilot subscribing inside its 14-day free period? (A) billing starts at subscription, stated on the billing page (Recommended); (B) the Operator publishes the link only in the free period's last days. | (A) Billing starts at subscription; the billing page says so. | 2026-10-17 |
| Q-101 | ADR-0011: how does the owner learn of Admin changes between monthly checks (NFR-030)? (A) system email to the support address on each Admin change (Recommended); (B) monthly check only, through a change request weakening NFR-030. | (A) The app emails the support address on every Admin change; NFR-030 kept as approved. | 2026-10-17 |
| Q-102 | Owner estimates for rows 41, 42 and the Admin-change email, against 248 h (C-02)? | "41: 3, 42: 3, admin-email: 1" — backlog 248 h + 1 h = 249 h, 1 h under C-02. | 2026-10-17 |

### Pending changes to approved artifacts
All held changes were applied by [CR-001](../changes/CR-001-rescope-to-c02-ceiling.md) (2026-10-17) to brief 2.0, nfr 2.0 and risks 2.0. Nothing is pending.

### Assumptions
Third-party facts the architect could not verify (2026-10-17). A-017 to A-023 were accepted by the owner with these checks. A-024 was added on the owner's instruction, A-025 with ADR-0011, A-026 with the restore reconciliation (Q-075). A-019 and A-023 are moot after CR-001. A-027 (payment links, SAQ A) is in brief.md. A-028 replaces ADR-0006's unverified proration point (2026-10-17).

| ID | Assumption | Found so far | Checked when / how | If false |
|---|---|---|---|---|
| A-017 | Scaleway managed PostgreSQL lets the admin user create the non-owner runtime role `rd_app` without BYPASSRLS, with per-table privileges (ADR-0002). | Per-database permissions exist; BYPASSRLS and ownership not documented ([Manage users](https://www.scaleway.com/en/docs/managed-databases-for-postgresql-and-mysql/how-to/manage-users/)). | First staging deploy: `rolbypassrls` is false for `rd_app`, and the cross-tenant RLS test passes as `rd_app`. | ADR-0002 revised through /ai-lab:change-request before any tenant data path is built. |
| A-018 | Autobackup snapshot retention can be set to 30 days on DB-DEV-S (ADR-0009, NFR-025). | Configurable, default 7 days; no maximum documented ([Manage snapshots](https://www.scaleway.com/en/docs/managed-databases-for-postgresql-and-mysql/how-to/manage-snapshots/)). | At production database creation. | ADR-0009 revised through /ai-lab:change-request before launch. |
| A-019 | Moot (CR-001): no TEM events in the MVP. | — | — | — |
| A-020 | Dependabot works on private repositories of a personal GitHub Free account (ADR-0008). | Free plan lists Dependabot; private-repo scope not stated ([GitHub pricing](https://github.com/pricing)). | When the repository is created. | No impact on NFR-009: Trivy is the gate. |
| A-021 | A second EU region (nl-ams or pl-waw) offers Object Storage at about the Paris price (ADR-0009, NFR-025). | Not checked. | When the backup bucket is created. | Price recorded; within the NFR-032 cap. |
| A-022 | Brevo's SMTP relay keeps the sender-set List-Unsubscribe headers without adding its own, and its rate limits fit `MAIL_RATE_PER_SECOND` (ADR-0005, NFR-023). | Not checked (Brevo pages unreadable, nfr.md). | Owner's C-12 check, by 2026-10-30. | ADR-0005 revised (API instead of SMTP, or a lower rate). |
| A-023 | Moot for the MVP (CR-001, no standby). If ADR-0010's concierge fallback is used, the same check (Scaleway DPA covers TEM, third-party sending allowed) is done before its first email. | — | Before the first concierge email through TEM, if any. | Concierge fallback not used. |
| A-024 | DB-DEV-S autobackups are Block Storage snapshots, so encryption at rest covers them (ADR-0009, NFR-008). | Encryption at rest covers snapshots, not logical backups ([encryption at rest](https://www.scaleway.com/en/docs/managed-databases-for-postgresql-and-mysql/api-cli/setting-up-encryption-at-rest/)). | At production database creation. | ADR-0009 revised through /ai-lab:change-request before client data is stored. |
| A-025 | OVHcloud's DPA annex covers Email Pro, with data kept in France (ADR-0011, NFR-037). | Annex listed ([contracts](https://www.ovhcloud.com/fr/terms-and-conditions/contracts/)); France hosting stated ([Email Pro](https://www.ovhcloud.com/fr/emails/email-pro/)). | When the account is opened. | ADR-0011 option B or another EU host, through change request. |
| A-026 | Brevo keeps a per-message log for at least 7 days, searchable by the `X-RD-Item` value or message ID, which `reconcile-sends` needs after a restore (ADR-0009, NFR-027). | Not checked (Brevo pages unreadable, nfr.md). | Owner's C-12 check (by 2026-10-30), then the pre-launch restore test. | No design change: unproven items stay `UNKNOWN` ("envoi incertain"). |
| A-028 | The Stripe Dashboard lets the owner change a subscription's quantity with no proration, as `proration_behavior=none` does in the API (ADR-0006, C-16). | The prorations page documents `proration_behavior=none` for API updates only; the Dashboard is not mentioned ([prorations](https://docs.stripe.com/billing/subscriptions/prorations), read 2026-10-17). | In Stripe test mode, before the first pilot billing date. | The owner makes the quantity change with the Stripe CLI from their own machine with `proration_behavior=none`; still no Stripe key on the instance. |
