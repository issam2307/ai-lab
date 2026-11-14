---
id: backlog
type: backlog
status: draft
version: 0.1
depends_on: [brief, nfr, quality, design, ux, threat-model]
last_updated: 2026-10-17
---

# Backlog — RenewalDesk

<!-- Written by ai-lab:backlog-planner: outline approved (Q-103), items WI-001 – WI-049 written in draft mode. Draft-mode changes to the outline: four dependency edges added (WI-005 → WI-006, WI-013 → WI-014, WI-037 → WI-041, WI-041 → WI-047), which moves WI-006 from wave 3 to wave 4; no split, merge or hours change. Batch WI-009 – WI-018 adds the edge WI-008 → WI-010 (TOTP secrets use WI-008's `KeyRing`); no wave change. Batch WI-019 – WI-028 adds the edges WI-016 → WI-024 (the import audit label goes into WI-016's `action-labels.ts`) and WI-021 → WI-028 (the template refuses values through WI-021's `TextRules`); no wave change. Batch WI-029 – WI-038 adds the edges WI-016 → WI-031 and WI-016 → WI-038 (their audit labels go into WI-016's `action-labels.ts`; no wave change) and WI-033 → WI-032 (the Flow 7 and NFR-014 E2E follow a real reminder's objection link, and tokens are created by the send worker), which moves WI-032 from wave 18 to wave 19; no split, merge or hours change. Batch WI-039 – WI-048: sizing rule S3 (max 8 files) forces one split — the per-screen disabling of editing controls in read-only (UX-11) moves from WI-039 to the new WI-049 (S, 1.5 h taken from WI-039's P share, which falls from 5 h to 3.5 h; total unchanged; reported to the owner as a decision). Edges added: WI-032 and WI-040 → WI-039 (its filter test covers the objection route and grant revocation; no wave change); WI-009, WI-027 and WI-036 → WI-043 (the `ops` image packages their scripts; the evaluator runs the heartbeat check); WI-035 → WI-046 (Brevo webhook check); WI-014, WI-032, WI-042 and WI-044 → WI-045 (`replay-journal` reuses user removal, objection handling, `TenantDeletion` and `ObjectStorage.list`), which moves WI-045 from wave 22 to wave 24; WI-014, WI-015, WI-024, WI-034, WI-036, WI-039 and WI-040 → WI-049 (the screens it changes); WI-025 and WI-049 → WI-048 (the pipeline screen is in its keyboard pass; new item). No wave change except WI-045's. The French labels of WI-040's and WI-041's audit actions are added by WI-039, because both share a wave with another editor of `action-labels.ts` (new Late audit actions contract). No merge and no other hours change. -->

## Milestones
<!-- Each milestone is a releasable increment. Release criteria are checked by /ai-lab:release-readiness. -->
| ID | Milestone | Outcome (goals / metrics) | Release criteria |
|---|---|---|---|
| MS-01 | Book in, on staging (WI-001 – WI-026, 137 h) | G-03: the pilots' anonymised files go through the import (rehearses M-05 and M-09, tests A-002 / RISK-010 before any client data). G-01: pipeline and at-risk list visible. First slice (WI-001, WI-002, WI-005) confirms A-017. WI-001 – WI-024 (127 h) are the KC-04 50% mark. | A-017 record from WI-005 (`rolbypassrls` false for `rd_app`, cross-tenant RLS test passes as `rd_app` on staging); schema, endpoint-inventory and role-matrix tests green; E2E for ux.md Flows 1, 2, 3, 4, 6, 8, 9 green on staging; each pilot's anonymised file imported with preview ≤ 30 s (NFR-026, UX-05); two-container deploy rehearsed on staging (NFR-031). Staging only, no client data. |
| MS-02 | Reminders go out, on staging (WI-027 – WI-037, 59 h) | G-02: batches prepared, reviewed, approved and sent at most once; objection and bounces handled (the paths M-03, M-04 and M-08 are read from). G-01: "envoi incertain" in the at-risk list. | E2E Flows 5 and 7 green; NFR-027 fault-injection suite green (D16); NFR-014 E2E (object → re-import → prepare → absent); both NFR-023 pause rules tested; template test green and the C-03 wording sign-off linked (NFR-019, DoR R3). Staging only, email to GreenMail. |
| MS-03 | Pilot launch on production by 2027-04-30 (WI-038 – WI-049, 53 h) | G-04: M-06 (2 pilots paying within 30 days of launch). G-01 / G-02 / G-03: M-01 – M-05, M-08, M-09 measured from pilot onboarding; KC-05 read in pilot weeks 3–6. | WI-046 go-live checks done (A-018, A-024 at database creation, SPF/DKIM/DMARC, TLS and header scan, monitors, billing alerts, DPA register); NFR-026 Gatling report; restore test with post-restore dry run (NFR-025); alert test (NFR-029); outage-notice test (NFR-030); breach-runbook rehearsal (NFR-017); axe and keyboard pass, cookie audit (NFR-035, NFR-018); A-027 confirmed and SAQ completed before the first pilot invoice (NFR-022); second legal engagement items (NFR-020, NFR-036); C-12 Brevo check done. |

## Epics
| ID | Epic | Requirements | Milestone |
|---|---|---|---|
| EP-01 | Platform, isolation and observability foundation | NFR-001, NFR-008, NFR-009, NFR-029, NFR-031, NFR-037, NFR-014 (journal), NFR-016 (journal) | MS-01 |
| EP-02 | Identity and access | R-002, R-003, NFR-002, NFR-003, NFR-004, NFR-005, NFR-006, NFR-030 | MS-01 |
| EP-03 | Operator console, audit and support access | R-022, NFR-007, NFR-038 | MS-01, MS-03 |
| EP-04 | Book and brokerage settings | R-004, R-005, R-008, R-016, R-024, NFR-010, NFR-013 | MS-01 |
| EP-05 | Import | R-006, R-007, NFR-033, NFR-040 | MS-01 |
| EP-06 | Pipeline and at-risk | R-009, R-010 | MS-01 |
| EP-07 | Reminders and objection | R-011, R-012, R-013, R-014, NFR-014, NFR-019 | MS-02 |
| EP-08 | Sending and deliverability | R-015, R-010 (envoi incertain), NFR-023, NFR-027 | MS-02 |
| EP-09 | Pilot billing and account lifecycle | R-017, R-018, R-019, R-020, NFR-015, NFR-016, NFR-020, NFR-022, NFR-028, NFR-039 | MS-03 |
| EP-10 | Backup, retention and launch readiness | NFR-012, NFR-018, NFR-024, NFR-025, NFR-026, NFR-032, NFR-035, NFR-036 | MS-03 |

## Shared contracts
<!-- Formats, rules and interfaces more than one item relies on. Each is defined here once (or cites the design section that defines it); items link #shared-contracts instead of restating it. -->
| Contract | Rule | Used by | Defined in |
|---|---|---|---|
| Repository layout | `backend/` Maven project, base package `rd`, one package per design component (`rd.platform`, `rd.tenancy`, `rd.audit`, `rd.identity`, `rd.operator`, `rd.notifications`, `rd.settings`, `rd.book`, `rd.importing`, `rd.pipeline`, `rd.reminders`, `rd.sending`, `rd.billing`, `rd.lifecycle`, `rd.support`, `rd.export`, `rd.jobs`); migrations in `backend/src/main/resources/db/migration/`; `frontend/` Angular with `src/app/{public,broker,operator,shared}/<feature>/`; `e2e/tests/flow-NN-<slug>.spec.ts`; `deploy/`, `ops/`, `loadtest/`, `docs/runbooks/` | WI-001 (creates), all | Planner decision (components from [design#components](../03-design/design.md#components)) |
| Build dependencies | WI-001 declares every library the design names: in `backend/pom.xml` Spring Boot web, security, data JPA, mail, Thymeleaf, Spring Session JDBC, Flyway, ShedLock, Bucket4j, Apache POI, Sentry, Testcontainers, GreenMail, Toxiproxy, ArchUnit; in `frontend/package.json` and `e2e/package.json` Angular, Playwright, `@axe-core/playwright`. An item needing a library the design does not name adds it and lists the build file | all | Planner decision (names from [design#verification-strategy](../03-design/design.md#verification-strategy) and the ADRs) |
| Integration test base | Testcontainers PostgreSQL at the production major version; an init script creates `rd_owner` (owner) and `rd_app` (no BYPASSRLS, owns nothing); Flyway migrates as `rd_owner`, the app connects as `rd_app`. WI-005 adds the two-tenant fixture (tenants A and B seeded) that every cross-tenant test uses; GreenMail (WI-004) and MinIO as the S3 stand-in (WI-008) join where needed | WI-001 (creates), WI-004, WI-005, WI-008, every integration test | Planner decision; rules from [design#verification-strategy](../03-design/design.md#verification-strategy), [ADR-0002 Consequences](../decisions/ADR-0002-tenant-isolation-rls.md#consequences) |
| DPA guard | One check, `DpaGuard`, refuses client creation, policy creation and every import step with `409 DPA_REQUIRED` until the tenant's DPA is accepted | WI-018 (defines), WI-020, WI-021, WI-023, WI-024 | [design#book](../03-design/design.md#book) (NFR-010) |
| Policy cycle change event | Marking a policy renewed or lost, or editing its renewal date, publishes `PolicyCycleChanged(policyId)` synchronously inside the transaction; WI-031's listener turns that policy's `PROPOSED`/`QUEUED` items `REMOVED` (`POLICY_CHANGED`) in the same transaction | WI-022 (publishes, incl. the date edit in WI-021's service), WI-031 (listens) | Planner decision; rule from [ADR-0004 Consequences](../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) |
| Objection token lifecycle | The send worker creates each item's tenant-bound objection token in the transaction that commits `SENDING`, stores only the SHA-256 of the random part in `objection_token_hash`, and puts the raw token in the body link and `List-Unsubscribe`; the preview shows a placeholder link | WI-028 (renders), WI-030 (preview), WI-032 (resolves), WI-033 (creates) | Planner decision (the raw token cannot be stored, so it is made at send); rules from [ADR-0005 Consequences](../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) |
| Send timestamps | `sent_at` is set when an item becomes `SENT` or `UNKNOWN` (time of that attempt); the unknown-resolver's 24 h runs from it | WI-033 (sets), WI-034 (reads) | Planner decision |
| E2E sign-in helper | `e2e/support/session.ts` signs a seeded user or Operator in through the API (password, then a TOTP code computed from the enrolment secret); E2E specs after WI-012 reuse it | WI-012 (creates), every later E2E spec | Planner decision |
| Tenant RLS policy | Every tenant table: `tenant_id uuid not null`, RLS on, exactly one policy; a new tenant table ships its policy in the same migration | every item that creates a table | [ADR-0002 Consequences](../decisions/ADR-0002-tenant-isolation-rls.md#consequences), [design#migrations](../03-design/design.md#migrations) |
| Client-table grant clause | The 8 client tables of ADR-0002 extend the single policy with the `grant_active()` clause; Operator scope without a live grant sees zero rows | WI-019 (defines), WI-020 – WI-024, WI-029, WI-032, WI-035 | [ADR-0002 Consequences](../decisions/ADR-0002-tenant-isolation-rls.md#consequences) |
| Schema-test lists | WI-005 writes the schema test with the complete lists from the design: global tables (entities marked "no"), the 8 client tables, SECURITY DEFINER allow-list (`auth_lookup`, `grant_lookup`). Only WI-019 edits it (grant-clause assertion) | WI-005, WI-019 | Planner decision (lists from [ADR-0002](../decisions/ADR-0002-tenant-isolation-rls.md#consequences), [design#entities](../03-design/design.md#entities)) |
| TenantContext sources | Filled only from the principal, a job iterating tenants, the export argument, a pre-tenant mechanism or an Operator entry point; never from request parameters | all data-path items | [design#tenant-context](../03-design/design.md#tenant-context) |
| `tenant` table | WI-005 creates `tenant` with every field listed in the design; later items read and write those fields without altering the table | WI-005, WI-011, WI-012, WI-017, WI-018, WI-036, WI-038, WI-039, WI-042 | Planner decision (fields from [design#entities](../03-design/design.md#entities)) |
| Migration naming | Flyway `V<item number>_<n>__<slug>.sql` (e.g. `V020_1__client.sql`); the down-script is a commented `-- DOWN:` block at the end of the same file (run by hand), or a `-- FORWARD-FIX:` note; the migration grants `rd_app` the privileges its tables need (INSERT and SELECT only on the audit tables) | every migration item | Planner decision; rules in [design#migrations](../03-design/design.md#migrations) |
| Config keys | WI-001 declares in `application.yml` and `.env.example`: `DB_URL`, `DB_APP_PASSWORD`, `DB_OWNER_PASSWORD`, `TOTP_ENCRYPTION_KEY`, `FILE_ENCRYPTION_KEY`, `SUPPRESSION_KEY`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `BREVO_WEBHOOK_PATH_SECRET`, `BREVO_WEBHOOK_HEADER_SECRET`, `S3_ENDPOINT`, `S3_REGION`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_BUCKET`, `BACKUP_S3_ENDPOINT`, `BACKUP_S3_REGION`, `BACKUP_BUCKET`, `SENTRY_DSN`, `AGE_PUBLIC_KEY`, `MAIL_RATE_PER_SECOND` (5), `BATCH_PREPARER_ENABLED` and `SEND_WORKER_ENABLED` (true), `SUPPORT_ADDRESS`, `STRIPE_PORTAL_LOGIN_URL`, `APP_BASE_URL`, `SENDING_DOMAIN`. The three key settings hold comma-separated `keyId:base64Key` entries, the first one current. Items set values, never add keys (a key the owner's answer to WI-037's open point adds is the one exception) | all | Planner decision (names from [design#secrets-and-keys](../03-design/design.md#secrets-and-keys), [design#background-jobs](../03-design/design.md#background-jobs), [design#billing-pilot](../03-design/design.md#billing-pilot)) |
| API conventions and errors | `/api/v1`, ISO dates, money as EUR decimal strings, `{items, page, size, total}` with size ≤ 100, `X-XSRF-TOKEN`; RFC 9457 with stable `code`; another tenant's record → 404. WI-003 creates the SPA code → French message map with every design code | all API items | [design#conventions](../03-design/design.md#conventions), [design#error-model](../03-design/design.md#error-model) |
| SPA routes | WI-003 creates the route table and navigation for every screen of the screen inventory, each pointing to its own feature folder with a placeholder; feature items fill only their folder | all UI items | Planner decision (screens from [ux.md#screen-inventory](../03-design/ux.md#screen-inventory)) |
| Formats and language | `dd/mm/yyyy`, `1 234,56 €`, Europe/Paris, all text French | all UI and email items | [design#web-client](../03-design/design.md#web-client) |
| Test registries | Cross-tenant entries (endpoint inventory, WI-005) and endpoint × role rows (WI-009) live in per-feature test files the harness discovers; no shared table file | all endpoint items (D7, D11) | Planner decision; rules in [design#verification-strategy](../03-design/design.md#verification-strategy) |
| Tenant-bound token | `<tenant_id>.<128 random bits>`; SHA-256 of the random part stored in a tenant table; handler sets the tenant from the prefix (scope `public`) | WI-011 (defines), WI-013, WI-028, WI-032 | [ADR-0002 Consequences](../decisions/ADR-0002-tenant-isolation-rls.md#consequences) |
| Audit writers | Tenant events through `AuditWriter`; Operator events on a tenant through `OperatorAuditWriter`; Operator-global events in `operator_audit_event`; meta holds IDs, counts and dates only | WI-007 (defines), every audited action (D12) | [design#audit](../03-design/design.md#audit), [ADR-0002 Consequences](../decisions/ADR-0002-tenant-isolation-rls.md#consequences) |
| Session revocation | One service revokes all of a user's sessions within 1 minute (password change, MFA reset, removal) | WI-009 (defines), WI-013, WI-014, WI-015 | [design#identity-and-access](../03-design/design.md#identity-and-access), [ADR-0003](../decisions/ADR-0003-authentication-sessions-mfa.md) |
| Free-period start | The first Admin's first successful TOTP code sets `free_period_started_at` and `free_period_ends_at = +14 days`, with an audit event | WI-012 (sets), WI-038 (billing page and tenant-list flag) | [design#identity-and-access](../03-design/design.md#identity-and-access) |
| Admin-change email | Admin activated, removed, promoted or demoted → one email to `SUPPORT_ADDRESS` after commit, brokerage name, Admin name and email, change type only | WI-014 (defines and hooks WI-012's acceptance) | [design#notifications](../03-design/design.md#notifications) |
| Background jobs | Europe/Paris, ShedLock, idempotent, one transaction per tenant under scope `system`; `*_ENABLED` switches | WI-008 (defines), WI-029, WI-033, WI-034, WI-036, WI-042, WI-044 | [design#background-jobs](../03-design/design.md#background-jobs) |
| Owner alert | Raising an alert makes `/health/alerts` return `ALERT` while active and sends a Sentry event tagged `alert` | WI-006 (defines), WI-033, WI-036, WI-043 | [design#monitoring-and-alerts](../03-design/design.md#monitoring-and-alerts) |
| Privacy journal | `journal_outbox` kinds `objection`, `client_deleted`, `tenant_deleted`, `user_removed`; IDs or HMAC + key_id only; written in the same transaction | WI-008 (defines), WI-014, WI-020, WI-032, WI-042, WI-045 | [design#entities](../03-design/design.md#entities), [ADR-0009](../decisions/ADR-0009-environments-backup-restore.md) |
| Object storage keys | `tenants/<id>/imports/<job>.enc` (AES-GCM, key ID stored) and `tenants/<id>/exports/<run>.zip`; key rebuilt server-side from the context | WI-008 (adapter), WI-023, WI-041, WI-044 | [design#entities](../03-design/design.md#entities), [ADR-0002 Consequences](../decisions/ADR-0002-tenant-isolation-rls.md#consequences) |
| Email status | `ok` / `missing` / `bounced` / `complained`; syntax + MX check, DNS timeout counts as valid; "corrected" = normalised value changed | WI-020 (defines), WI-024, WI-026, WI-035, WI-036 | [design#book](../03-design/design.md#book) |
| Insurer and policy-type text | ≤ 60 characters, no URL, no `%` or `€`; one validator | WI-021 (defines), WI-024, WI-028 | [design#book](../03-design/design.md#book), [ADR-0007](../decisions/ADR-0007-import-pipeline.md) |
| Duplicate keys | (insurer, policy number) when present, else (client, insurer, policy type, renewal date); full match `409 DUPLICATE_POLICY`, partial match warning | WI-021 (defines), WI-024 | [design#book](../03-design/design.md#book), [ADR-0007](../decisions/ADR-0007-import-pipeline.md) |
| CSV format | ADR-0007 format for the rejected-rows file and the export CSVs | WI-024, WI-041 | [ADR-0007](../decisions/ADR-0007-import-pipeline.md) |
| Suppression hash | `HMAC-SHA256(SUPPRESSION_KEY[key_id], tenant_id ‖ lowercase(trim(email)))`, checked under every key ID present | WI-027 (defines), WI-029, WI-031, WI-032, WI-033 | [design#reminders](../03-design/design.md#reminders) |
| Item states and policy status | ADR-0004 state machine; `SENT`/`UNKNOWN` → "reminder sent", `BOUNCED`/`FAILED` → "to do"; renewed, lost or date edit removes `PROPOSED`/`QUEUED` items | WI-022, WI-029, WI-031, WI-033, WI-034, WI-035 | [design#renewal-status-and-outcomes](../03-design/design.md#renewal-status-and-outcomes), [ADR-0004](../decisions/ADR-0004-background-jobs-at-most-once-sending.md) |
| Item validity checks | One check used at approval and again before each send | WI-031 (defines), WI-033 | [design#reminders](../03-design/design.md#reminders), [ADR-0004](../decisions/ADR-0004-background-jobs-at-most-once-sending.md) |
| Provider reference | `X-RD-Item: <tenant_id>.<item_id>`, also in `X-Mailin-custom` | WI-033 (sets), WI-035, WI-037 | [ADR-0005](../decisions/ADR-0005-email-delivery-smtp-standby-provider.md), [ADR-0002 Consequences](../decisions/ADR-0002-tenant-isolation-rls.md#consequences) |
| Read-only writes | In `READ_ONLY` every state-changing `/api/v1` request returns `409 ACCOUNT_READ_ONLY` except the allowed list: `POST/DELETE /session`, `POST /session/mfa`, `POST /me/mfa/enrolment`, `POST /me/mfa/enrolment/confirm`, `POST /me/recovery-codes`, `PUT /me/password`, `POST /password-resets`, `POST /password-resets/{token}`, `POST /account/closure`, `DELETE /support-grants/{id}` (revocation at any time, NFR-038), `POST /client-errors`, and `/api/v1/operator/**`; routes outside `/api` (`/o/{token}`, the Brevo webhook) are not filtered; `GET` is never refused; preparation and sending stop | WI-039 (filter), WI-029, WI-031, WI-033, WI-038, WI-042, WI-049 | [design#account-states](../03-design/design.md#account-states); allowed list: Planner decision |
| Account state in the SPA | `GET /me` returns `account {state, readOnlyReason, readOnlySince, deletionDueAt}` (broker users; an Operator in support mode gets the grant tenant's); `frontend/src/app/shared/account-state/` holds `AccountStateService` (reloaded on each navigation) and the `rdWrite` directive, which disables its host with `aria-disabled` and the title "Compte en lecture seule" while `READ_ONLY` | WI-039 (defines), WI-042, WI-049 | Planner decision; rules from [design#account-states](../03-design/design.md#account-states), [ux.md UX-11](../03-design/ux.md#ux-acceptance-criteria) |
| Late audit actions | Codes and French labels — WI-039: `SUBSCRIPTION_RECORDED` "Abonnement constaté", `READ_ONLY_SET` "Compte passé en lecture seule" + reason (`free_period_ended` "période gratuite terminée", `payment_failed` "paiement en échec depuis 7 jours", `subscription_ended` "abonnement terminé", `closed` "fermeture du compte"); WI-040: `SUPPORT_GRANT_CREATED` "Accès support autorisé", `SUPPORT_GRANT_REVOKED` "Accès support révoqué", `SUPPORT_SESSION_STARTED` "Session support ouverte", `SUPPORT_SESSION_ENDED` "Session support terminée", `SUPPORT_REQUEST` "Action en session support"; WI-041: `DATA_RETURN_EXPORT` "Export des données réalisé"; WI-042: `ACCOUNT_CLOSED` "Compte fermé", `DELETION_DATE_SET` "Date de suppression fixée", `TENANT_DELETED` "Données du cabinet supprimées". WI-039 adds the WI-039 – WI-041 labels to `action-labels.ts`; WI-042 adds its own | WI-039 (labels), WI-040, WI-041, WI-042 | Planner decision (WI-040 and WI-041 share a wave with another `action-labels.ts` editor) |
| Tenant deletion | `TenantDeletion.delete(tenantId)`: in one transaction under scope `system`, revokes the users' sessions, deletes every tenant row except `audit_event`, writes `tenant_deleted` to the journal, leaves the tombstone (`id`, `name`, `closed_at`, `deletion_due_at`, `DELETED`) | WI-042 (defines), WI-045 | [design#account-lifecycle](../03-design/design.md#account-lifecycle) |
| Object listing | `ObjectStorage.list(area, prefix)`: area `TENANT` lists under the context-built `tenants/<id>/imports/` or `exports/` (no tenant argument), area `JOURNAL` lists `journal/` in `BACKUP_BUCKET`; returns key and last-modified | WI-044 (adds), WI-045 | Planner decision; keys from the Object storage keys row |
| Ops image | `ops/Dockerfile` copies the whole `ops/` tree and is built, scanned and pushed with the app's tag; scripts run as `docker compose run --rm ops <script> [args]` with `rd_owner` credentials and print counts only (WI-009's reset prints its one password); scheduled jobs write `ops_heartbeat (job, last_success_at)` only after success; each manual run is an NFR-039 access-log entry | WI-043 (defines), WI-045, WI-046; scripts of WI-009, WI-027 | Planner decision; rules from [design#components](../03-design/design.md#components), [ADR-0009](../decisions/ADR-0009-environments-backup-restore.md#consequences) |
| Reminder tables | WI-029 creates `reminder_batch` and `reminder_item` with every design field plus `first_attempt_at` and `last_attempt_at` (WI-033's 24 h retry window and stale-`SENDING` sweep), FKs `ON DELETE CASCADE`, unique `(batch_id, policy_id, cycle_renewal_date)`, the partial unique index on `(policy_id, cycle_renewal_date)` for `QUEUED`/`SENDING`/`SENT`/`UNKNOWN`/`DELIVERED`, one `DRAFT` per tenant; later items read and write those columns without altering the tables | WI-029 (creates), WI-030 – WI-037, WI-041, WI-042 | Planner decision (fields from [design#entities](../03-design/design.md#entities), indexes from [ADR-0004](../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences)) |
| Item removal | `ItemRemoval.forPolicy(policyId, reason)` and `ItemRemoval.forClients(clientIds, reason)` turn `PROPOSED`/`QUEUED` items `REMOVED` in the caller's transaction; items in other states are untouched | WI-031 (defines), WI-032 | Planner decision; rules from [ADR-0004](../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) |
| Approval block reason | `GET /batches/current` carries `approvalBlockedReason` (`READ_ONLY`, `TENANT_PAUSED`, `ACCOUNT_PAUSED` or null) and, while the tenant is paused, `clientsToFix` (ID, name, email, status) | WI-031 (reason), WI-036 (`clientsToFix`) | Planner decision; texts from [ux.md Flow 5](../03-design/ux.md#flow-5--review-and-approve-the-reminder-batch) |
| Item-state labels | `frontend/src/app/broker/batch/item-state-labels.ts`: `PROPOSED` "à envoyer", `QUEUED`/`SENDING` "en file", `SENT`/`DELIVERED` "envoyé", `BOUNCED` "rebond", `FAILED` "échec", `UNKNOWN` "incertain", `REMOVED` "retiré" with reason `USER` "retiré par un utilisateur", `POLICY_CHANGED` "police modifiée", `RENEWAL_PASSED` "échéance passée", `OBJECTED` "opposition du client", `EMAIL_NOT_OK` "adresse e-mail à corriger" | WI-030 (defines), WI-031, WI-033 | Planner decision (Flow 5 gives en file, envoyé, rebond, échec, incertain) |
| Email event hook | After commit, the webhook publishes `EmailEventRecorded(tenantId or null, type)` for every stored event; matched events are unique per `(item_id, type)` | WI-035 (publishes), WI-036 (listens) | Planner decision; trigger from [design#background-jobs](../03-design/design.md#background-jobs) ("on each event") |
| App CLI | The image runs `<command> [args]` through `CliRunner` (`rd.platform.cli`): web server and schedulers off, `rd_app` credentials, scope `system`, counts-only output (`export-tenant` also prints its link and one-time password to the terminal, ADR-0012), exit 0 on success and 2 on a usage error; `deploy/compose.yml` has a one-off `app` service (profile `cli`) for `docker compose run --rm app <command>` | WI-037 (defines), WI-041, WI-045 | Planner decision; rules from [design#deployment](../03-design/design.md#deployment), [ADR-0002 Consequences](../decisions/ADR-0002-tenant-isolation-rls.md#consequences) |

## Delivery order
<!-- Topological order: every item comes in a later wave than each item it depends on. Items in one wave are parallel-safe (no shared files). -->
Hours: **O** = owner estimate, row n of [Design-added work](../03-design/design.md#design-added-work-c-02) (Q-076, Q-101, Q-102); **P** = planner allocation of the owner's 194 h baseline total (247 h − 53 h of CR-001 requirement cuts; Q-048, Q-079, Q-085, Q-092). P is not an owner per-item figure. Rows 7 and 41 are split across items as shown.

| Wave | Item | Epic | Depends on | Size | Hours |
|---|---|---|---|---|---|
| 1 | WI-001 Repository, build and CI pipeline | EP-01 | — | M | 4 (P) |
| 2 | WI-002 Staging environment and deploy pipeline | EP-01 | WI-001 | M | 6.5 (O r34 0.5 + P 6) |
| 2 | WI-003 Web shell and API conventions | EP-01 | WI-001 | M | 5 (P) |
| 2 | WI-004 System email adapter and notification base | EP-02 | WI-001 | S | 3 (P) |
| 3 | WI-005 Tenant context, RLS foundation and A-017 check on staging | EP-01 | WI-002 | M | 6 (P) |
| 4 | WI-006 Error tracking, logging hygiene and owner alerts | EP-01 | WI-003, WI-005 | M | 5 (O r32 2 + r33 1 + P 2) |
| 4 | WI-007 Audit trail core | EP-03 | WI-005 | M | 4 (O r8 2 + P 2) |
| 4 | WI-008 Privacy journal, job scheduling and object storage | EP-01 | WI-005 | M | 5 (O r35 3 + P 2) |
| 5 | WI-009 Sign-in core and Operator accounts | EP-02 | WI-003, WI-007 | M | 6.5 (O r30 1.5 + P 5) |
| 6 | WI-010 TOTP second factor and recovery codes | EP-02 | WI-008, WI-009 | M | 5 (P) |
| 7 | WI-011 Operator creates a tenant and invites the first Admin | EP-03 | WI-004, WI-007, WI-010 | M | 8 (O r2 2 + r7 1 + P 5) |
| 8 | WI-012 Invitation acceptance, broker sign-in and free-period start | EP-02 | WI-011 | M | 6 (O r1 3 + P 3) |
| 9 | WI-013 Password reset, throttling and rate limits | EP-02 | WI-012 | M | 6 (O r31 1 + P 5) |
| 9 | WI-016 Audit log views (Admin, Operator) | EP-03 | WI-007, WI-012 | S | 3 (P) |
| 9 | WI-017 Brokerage settings | EP-04 | WI-012 | S | 3 (P) |
| 9 | WI-018 DPA acceptance and legal pages | EP-04 | WI-012 | M | 4 (P) |
| 9 | WI-019 Support-grant model and client-table grant clause | EP-03 | WI-005, WI-012 | S | 3 (O r5 2 + P 1) |
| 10 | WI-014 User management and Admin-change email | EP-02 | WI-008, WI-012, WI-013 | M | 6 (O r43 1 + P 5) |
| 10 | WI-020 Clients | EP-04 | WI-008, WI-018, WI-019 | M | 7 (P) |
| 11 | WI-015 MFA resets (Admin → Member, Operator → sole Admin) | EP-02 | WI-014 | S | 3 (O r7 1 + P 2) |
| 11 | WI-021 Policies | EP-04 | WI-020 | M | 8 (O r20 1 + r21 2 + P 5) |
| 12 | WI-022 Renewal status and next-renewal rule | EP-04 | WI-021 | M | 5 (P) |
| 12 | WI-023 Import upload and column mapping | EP-05 | WI-008, WI-021 | M | 7 (P) |
| 13 | WI-024 Import preview, rejected rows and commit | EP-05 | WI-016, WI-023 | M | 8 (P) |
| 13 | WI-025 Monthly pipeline | EP-06 | WI-022 | M | 5 (P) |
| 13 | WI-026 At-risk list | EP-06 | WI-022 | M | 5 (P) |
| 14 | WI-027 Suppression list and concierge objection seed | EP-07 | WI-011, WI-020 | S | 3.5 (O r28 1 + r29 1.5 + P 1) |
| 14 | WI-028 Reminder email template | EP-07 | WI-004, WI-011, WI-017, WI-021 | M | 4 (P) |
| 15 | WI-029 Batch preparation | EP-07 | WI-008, WI-022, WI-027 | M | 8 (O r18 1 + P 7) |
| 16 | WI-030 Batch review and email preview | EP-07 | WI-028, WI-029 | M | 6 (P) |
| 17 | WI-031 Batch approval and validity checks | EP-07 | WI-016, WI-030 | M | 5 (O r17 2 + P 3) |
| 18 | WI-033 Send worker with at-most-once delivery | EP-08 | WI-006, WI-031 | M | 8.5 (O r19 0.5 + P 8) |
| 19 | WI-032 Objection page and one-click unsubscribe | EP-07 | WI-024, WI-027, WI-028, WI-031, WI-033 | M | 7 (P) |
| 19 | WI-034 Uncertain sends ("envoi incertain") | EP-08 | WI-026, WI-033 | S | 2 (O r16 2) |
| 19 | WI-035 Brevo events and bounce handling | EP-08 | WI-033 | M | 6 (O r3 2 + P 4) |
| 19 | WI-037 reconcile-sends CLI and paused start | EP-08 | WI-033 | S | 3 (O r37 3) |
| 20 | WI-036 Deliverability pauses and account-wide switch | EP-08 | WI-035 | M | 6 (O r22 1 + r23 1 + P 4) |
| 20 | WI-040 Support grants and Operator support sessions | EP-03 | WI-011, WI-016, WI-019, WI-021 | M | 7 (O r6 2 + P 5) |
| 21 | WI-038 Pilot billing page and payment link | EP-09 | WI-012, WI-016, WI-018 | S | 3 (O r41 1 + P 2) |
| 21 | WI-041 Data-return export script | EP-09 | WI-007, WI-024, WI-033, WI-037 | S | 3 (O r42 3) |
| 21 | WI-043 ops jobs: weekly dump, audit purge, heartbeats | EP-10 | WI-006, WI-007, WI-009, WI-027, WI-036 | M | 5.5 (O r12 1 + r13 1.5 + P 3) |
| 22 | WI-039 Read-only account state | EP-09 | WI-032, WI-033, WI-038, WI-040 | M | 3.5 (O r41 1 + P 2.5) |
| 22 | WI-044 Retention and file-cleanup jobs | EP-10 | WI-014, WI-024, WI-035, WI-041 | S | 3 (P) |
| 22 | WI-046 Production environment and go-live checks | EP-10 | WI-002, WI-006, WI-035, WI-043 | M | 6 (O r40 1 + P 5) |
| 23 | WI-042 Account closure, deletion date and deletion job | EP-09 | WI-035, WI-039, WI-040 | M | 8 (O r41 1 + P 7) |
| 23 | WI-047 NFR-026 load test | EP-10 | WI-024, WI-025, WI-026, WI-030, WI-041 | M | 5 (P) |
| 23 | WI-049 Read-only controls on the broker screens (split from WI-039, S3) | EP-09 | WI-014, WI-015, WI-024, WI-034, WI-036, WI-039, WI-040 | S | 1.5 (P) |
| 24 | WI-045 Restore path: replay-journal, backup-env, runbooks | EP-10 | WI-008, WI-014, WI-032, WI-037, WI-042, WI-043, WI-044 | M | 4.5 (O r36 1.5 + r38 1 + r39 2) |
| 24 | WI-048 Accessibility and cookie audit before launch | EP-10 | WI-025, WI-034, WI-036, WI-039, WI-040, WI-042, WI-049 | S | 3 (P) |

**Totals:** 49 items (13 S, 36 M), **249 h** = 55 h O + 194 h P — C-02 (≤ 250 h): fits, 1 h margin; KC-04 (> 300 h): clear. MS-01 137 h, MS-02 59 h, MS-03 53 h. **KC-04 progress mark:** WI-001 – WI-024 = 127 h (≥ 124.5 h = 50%) accepted by 2027-01-31.

## Coverage
<!-- One row per requirement R-nnn in the brief: the items that deliver it, or "deferred — <reason, owner answer Q-nnn or Supersedes line>". lab_check refuses uncovered requirements at the gate. -->
| Requirement | Work items |
|---|---|
| R-001 | deferred — brief Scope and R-001: self-serve CR after KC-03 passes, built after 2027-04-30 (Q-040, Q-041, Q-088, Q-096) |
| R-002 | WI-004, WI-011, WI-012, WI-014, WI-015 |
| R-003 | WI-009, WI-010, WI-012, WI-013 |
| R-004 | WI-020 |
| R-005 | WI-021 |
| R-006 | WI-023, WI-024 |
| R-007 | WI-024 (duplicate keys from WI-021) |
| R-008 | WI-022, WI-033 (automatic status on send) |
| R-009 | WI-025 |
| R-010 | WI-026, WI-034 |
| R-011 | WI-029, WI-031 |
| R-012 | WI-030, WI-031, WI-033 |
| R-013 | WI-028, WI-030, WI-033 |
| R-014 | WI-027, WI-032 |
| R-015 | WI-035 (exclusion applied in WI-029) |
| R-016 | WI-017 |
| R-017 | WI-038 |
| R-018 | WI-039, WI-042, WI-049 (read-only controls) |
| R-019 | WI-041, WI-042 (export instructions on the "Données et compte" screen) |
| R-020 | WI-042 |
| R-021 | deferred — dropped from the MVP to stay under 250 h (Q-048) |
| R-022 | WI-011, WI-012, WI-038 |
| R-023 | deferred — CR-001 (Q-079); reinstated by change request if RISK-014 triggers (Q-089, Q-096) |
| R-024 | WI-022 |
| NFR-001 | WI-005; mechanisms in WI-011, WI-012, WI-019, WI-035, WI-040, WI-041; cross-tenant test in every data-path item (D7) |
| NFR-002 | WI-010, WI-012, WI-015 |
| NFR-003 | WI-009, WI-013 |
| NFR-004 | WI-013 |
| NFR-005 | WI-009, WI-013, WI-014, WI-015 |
| NFR-006 | WI-009 (matrix harness), WI-040; every endpoint item (D11) |
| NFR-007 | WI-007, WI-016, WI-043; every audited action (D12) |
| NFR-008 | WI-001, WI-002, WI-046 |
| NFR-009 | WI-001, WI-002 |
| NFR-010 | WI-018, WI-020, WI-024 |
| NFR-011 | no work item — processor and controller records dated before 2026-11-02 (documents) |
| NFR-012 | WI-006, WI-046 |
| NFR-013 | WI-020, WI-021, WI-024; D14 |
| NFR-014 | WI-008, WI-027, WI-032 |
| NFR-015 | WI-042, WI-046 (snapshot retention) |
| NFR-016 | WI-008, WI-020, WI-041, WI-045, WI-047 (export timed on staging) |
| NFR-017 | no work item — breach runbook (document); rehearsal is an MS-03 release criterion |
| NFR-018 | WI-003, WI-018, WI-048 |
| NFR-019 | WI-028 |
| NFR-020 | WI-018 (terms of sale), WI-038; invoice sample in the second legal engagement |
| NFR-021 | no work item — platform chosen by 2027-06-30, work added by change request (RISK-006) |
| NFR-022 | WI-038; SAQ A confirmation by the owner (A-027) |
| NFR-023 | WI-020, WI-024 (MX check), WI-028 (List-Unsubscribe), WI-035, WI-036, WI-046 (DNS) |
| NFR-024 | WI-002, WI-046 |
| NFR-025 | WI-037, WI-043, WI-045, WI-046 |
| NFR-026 | WI-047 |
| NFR-027 | WI-031, WI-033, WI-034, WI-037 |
| NFR-028 | WI-039 |
| NFR-029 | WI-006, WI-033, WI-043 |
| NFR-030 | WI-014 (Admin-change email), WI-046 (support mailbox); outage-notice test is an MS-03 release criterion |
| NFR-031 | WI-001, WI-002; D8 |
| NFR-032 | WI-046 |
| NFR-033 | WI-023, WI-024 |
| NFR-034 | deferred — CR-001 (Q-084, Q-085, Q-088) |
| NFR-035 | WI-003, WI-048; D17 |
| NFR-036 | WI-042, WI-043, WI-044 |
| NFR-037 | WI-006, WI-046 |
| NFR-038 | WI-007, WI-016, WI-019, WI-039, WI-040 |
| NFR-039 | WI-041; access log kept by the owner |
| NFR-040 | WI-023, WI-024, WI-041, WI-044 |
| NFR-041 | no work item — concierge records and deletion record (documents, before coding) |

## Planning decisions
<!-- optional -->
<!-- Owner answers taken during planning (milestone cut, deferrals, scope calls). Supersedes lines go here too. -->
| ID | Question | Answer | Date |
|---|---|---|---|
| Q-103 | Outline of 48 items, 249 h (C-02 ≤ 250 h; ≈ 3 h schedule slack at the build share inferred from RISK-008): write as outlined, trim to fit, or change the order or first slice? | Write the items as outlined — "249 h fits my ~15 h/week and the 250 h ceiling." | 2026-10-17 |
| Q-104 | WI-039 split forced by S3 (8 files): keep the split (WI-039 3.5 h + WI-049 S 1.5 h), fold control disabling into WI-048, or server refusal only? | (a) Keep the split. | 2026-10-17 |
| Q-105 | Production domain, staging hostname, sending subdomain and support address (WI-002, WI-046)? | **Open** — "I don't know — not decided yet." WI-002 and WI-046 keep their clarification markers and stay in draft until answered. | 2026-10-17 |
| Q-106 | Where is the C-03 signed-off reminder wording and objection-link text stored, for WI-028 to link (DoR R3)? | (a) The owner commits the signed-off text to the repository under `legal/first-send/`. | 2026-10-17 |
| Q-107 | Who supplies the signed-off DPA, privacy notice (with cookie list), sub-processor list and terms of sale for WI-018, and by when? | (a) All four come from the first legal engagement, by 2026-10-30. | 2026-10-17 |
| Q-108 | PostgreSQL major version of the Scaleway DB-DEV-S (WI-001 Testcontainers pin)? | **Open** — "Not checked yet." WI-001 keeps its clarification marker and stays in draft until the Scaleway console is checked. | 2026-10-17 |
| Q-109 | Removed users after 30 days (WI-044): erase personal data in place, or delete the row? | (a) Erase in place: email, password hash, TOTP secret, last sign-in and recovery codes wiped; the row ID stays so references stay valid. | 2026-10-17 |
| Q-110 | Grant revocation while the account is read-only (WI-039): supersede design § Account states, keep it, or change request? | (a) Supersede — "an Admin can also revoke a support grant while read-only; this weakens no requirement." | 2026-10-17 |
| Q-111 | UX-01 gate (WI-010): server-enforced acknowledgement call, or SPA guard only? | (a) Server-enforced: `confirm` checks the code, a second call `acknowledge-recovery-codes` grants `MFA_VERIFIED`; tenant APIs return `MFA_ENROLMENT_REQUIRED` until then. | 2026-10-17 |
| Q-112 | Admin name in the Admin-change email and Flow 9's removal dialog (WI-014), `app_user` having no name field? | (a) Use the user's email address; no schema change. | 2026-10-17 |
| Q-113 | Import row whose premium or term cannot be read (WI-024)? | (a) Import it with the field empty (term defaults to 12) and flag it "valeur illisible"; shown in the preview and the rejected-rows file. | 2026-10-17 |
| Q-114 | One-off owner alert lifetime and storage (WI-006, WI-033)? | (a) `/health/alerts` stays `ALERT` for 24 h, held in a `failure_alert_until` column on `sending_state`; no clear action; Sentry event tagged `alert` carries the detail. | 2026-10-17 |
| Q-115 | Allowed `lead_time_days` range (WI-017)? | (a) 30–120 days, default 90. | 2026-10-17 |
| Q-116 | Concierge HMAC suppression file timing (WI-027, ADR-0010 deadline 2026-12-30)? | (a) The owner writes and runs `hmac-file.sh` as a concierge operation before 2026-12-30, outside the backlog; WI-027 tests the file unchanged and adds the loader. | 2026-10-17 |
| Q-117 | Account-wide re-pause after an Operator lift (WI-036)? | (a) The account-wide rate counts only events after the last lift (`lifted_at` on `sending_state`), as the per-tenant rule does. | 2026-10-17 |
| Q-118 | `reconcile-sends` log source (WI-037, A-026)? | (a) Decide by the C-12 result, rule recorded now: Brevo API (`BREVO_API_KEY`) if C-12 shows search by message ID or `X-RD-Item`; otherwise a console log export passed with `--log <file>`. WI-037 gets a DoR line: the C-12 result is recorded before it starts. | 2026-10-17 |

Supersedes: design.md#account-states — in `READ_ONLY`, an Admin can also revoke an active support grant; creating a grant and accepting an invitation stay refused (Q-110).

## Risks accepted in this phase
<!-- optional -->
<!-- New risks found in this phase and accepted by the owner (Q-nnn). The approved risk register is not edited; release-readiness reads these sections too. -->
| ID | Risk | Likelihood | Impact | Response (owner answer) |
|---|---|---|---|---|
