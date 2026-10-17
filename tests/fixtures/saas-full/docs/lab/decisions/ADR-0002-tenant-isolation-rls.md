---
id: ADR-0002
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0002: Tenant isolation with a shared schema, PostgreSQL row-level security and a Hibernate tenant discriminator

## Context
NFR-001 requires every data access path to be scoped to one tenant at the data layer: queries, exports, import files, background jobs and the audit log. Operators may reach tenant data only under an Admin grant (NFR-038) or for a verified data-return export (NFR-039, C-11). The saas profile warns against filtering by tenant in the UI or controller. The MVP serves 2 pilots on a single DB-DEV-S (C-04); the 10× target (NFR-034) is deferred to the self-serve CR, and the shared schema keeps it reachable.

Some entry points act before any tenant is known: sign-in and reset request by email (R-003), invitation and reset links (R-002, R-022, NFR-003), the objection link (R-014) and Brevo webhooks (R-015, NFR-027). Each needs a named, tested way to find its tenant without bypassing RLS (design-audit-1 #1). Operator paths have the same need (design-audit-2 #1):
- opening a support session from a grant ID;
- the two tenant-admin actions Operators perform without a grant (R-022, Q-061);
- the account-state and billing actions of CR-001 (R-017, R-018, R-020);
- Operator audit events;
- the data-return export script (R-019, ADR-0012).

CR-001 removed Stripe webhooks, the metrics snapshot and the Admin contact table.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Shared schema, `tenant_id` on every tenant table, PostgreSQL RLS keyed on a connection setting, plus Hibernate `@TenantId` discriminator | The database refuses cross-tenant rows even when a query is wrong. One schema to migrate. Native SQL is covered too. | Connection setting must be set on every checkout. RLS policies must exist on every new table. Pre-tenant paths need explicit mechanisms (below). | No extra cost. Hard to reverse once data exists. |
| B. Shared schema, application filter only (Hibernate filter or repository convention) | Simplest | One forgotten filter leaks data, which is the profile's known pitfall. Native queries are not covered. | No extra cost. A leak is irreversible (RISK-011). |
| C. Schema per tenant | Strong separation | One schema per tenant to migrate per release (500 at the deferred NFR-034 scale). Connection routing. Cross-tenant jobs get complex. | More ops time. Hard to reverse. |
| D. Database per tenant | Strongest separation | A managed database at ≈ €11 each per tenant breaks NFR-032's ≤ €2 per brokerage | Excluded by cost. |

## Decision
**Option A.** The deciding reason: it is the only affordable option where a missing filter in code fails closed instead of leaking (NFR-001, RISK-011). Owner decision Q-098, 2026-10-17.

## Consequences
- Every tenant-scoped table has `tenant_id uuid not null`, RLS enabled and exactly one policy: `USING (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid)` with the same `WITH CHECK`. With no tenant set, queries return zero rows and inserts fail. No tenant table has nullable `tenant_id` or a second policy.
- **Client tables** (`client`, `policy`, `renewal_outcome`, `reminder_batch`, `reminder_item`, `suppression`, `email_event`, `import_job`) extend that single policy with a grant clause: `AND (current_setting('app.scope', true) <> 'operator' OR grant_active())`, where `grant_active()` (invoker rights, STABLE) checks that `app.grant_id` names a non-revoked, unexpired `support_grant` row of the current tenant. An Operator with a tenant set but no live grant therefore sees zero client rows, even through a coding error. The **tenant-admin tables** (`app_user`, `invitation`, `recovery_code`, `audit_event`, `support_grant`) keep the plain policy; `password_reset` is reached only through its token.
- `recovery_code` is tenant-scoped (`tenant_id not null`, app users); Operators' codes live in the non-tenant `operator_recovery_code` table (design-audit-2 #11).
- Operator-global records live in separate tables without RLS and without client data: `operator_audit_event` (Operator sign-in, failed MFA, account-wide pause lift) and `unmatched_email_event` (provider events without an item reference; address as HMAC only). Only Operator endpoints read them (design-audit-1 #2, design-audit-2 #1).
- Roles. `rd_owner` owns the schema and is used only by the `migrate` and `ops` containers (migrations, dumps, audit purge, suppression seeding). `rd_app` is the runtime role, also used by the app CLIs (`export-tenant`, `replay-journal`, `reconcile-sends`): it does not own tables, so RLS applies; it has INSERT and SELECT only on `audit_event` and `operator_audit_event`. RLS is not `FORCE`d, so `rd_owner` can dump (ADR-0009). Manual database sessions use a personal account per NFR-039, never `rd_owner`. Assumption A-017 (design.md), checked at the first staging deploy.
- Audit purge (> 12 months, NFR-007, NFR-036) runs daily as `rd_owner` in the `ops` container: `DELETE … WHERE at < now() - interval '12 months'` on both audit tables. The app never deletes audit rows (design-audit-1 #3).
- A tenant-aware `DataSource` wrapper runs `set_config` for `app.tenant_id`, `app.scope` (`user|operator|system|public`) and `app.grant_id` (or `''`) on every connection checkout, from `TenantContext`. Each checkout overwrites all three, so a pooled connection never carries a previous tenant or grant.
- `TenantContext` is filled only from the authenticated principal (user → its tenant; Operator → the tenant of an active grant), a job iterating tenants, one of the pre-tenant mechanisms, or one of the Operator entry points below. A tenant ID in a request parameter or body is never trusted, except the path tenant of the Operator's tenant-admin and account-state actions, which reach only tenant-admin tables and the `tenant` row, and the export script's `--tenant` argument, given by the Operator after the call-back.
- The `tenant` table has its own policy: the current tenant's row, or all rows when `app.scope` is `operator` or `system`. Client tables never accept any scope without a tenant.
- **Tenant-bound tokens.** Invitation, password-reset and objection tokens have the form `<tenant_id>.<128 random bits>`; only the SHA-256 of the random part is stored, in a tenant-scoped table. The handler sets `app.tenant_id` from the prefix (scope `public`) and looks the hash up under RLS. A swapped prefix finds nothing; the prefix is not secret.
- **Pre-tenant entry points** (each has a cross-tenant test in the endpoint inventory and a threat row in threat-model.md):

| Entry point | Mechanism | Cross-tenant test | Threat |
|---|---|---|---|
| Sign-in `POST /session` and reset request `POST /password-resets` (by email) | SECURITY DEFINER function `auth_lookup(email)` owned by `rd_owner`, `search_path` pinned, EXECUTE granted to `rd_app` only: exact match on the normalised email, returns at most one `(user_id, tenant_id)` and no other column. The app then sets that tenant and reads `app_user` under RLS. | Two tenants: lookup returns only the exact address's IDs; `%`, `_`, case and whitespace variants return nothing extra; reads after lookup see only that tenant; a schema test fails on any SECURITY DEFINER function outside the allow-list (`auth_lookup`, `grant_lookup`). | T-033 |
| Invitation `GET/POST /invitations/{token}` | Tenant-bound token | Tenant B's prefix with tenant A's secret → `404`; accepted invitation creates the user in the prefix tenant only | T-034 |
| Password reset `POST /password-resets/{token}` | Tenant-bound token | Same swap test; reset changes only that tenant's user and revokes only their sessions | T-035 |
| Objection `GET/POST /o/{token}` and one-click `POST` | Tenant-bound token on `reminder_item.objection_token_hash` | Swap test; objection writes `suppression` and marks clients in the prefix tenant only | T-036 |
| Brevo webhooks | Secret header and path (ADR-0005); every reminder carries `X-RD-Item: <tenant_id>.<item_id>` (also in `X-Mailin-custom`). The handler sets the tenant from the prefix (scope `system`) and updates the item under RLS; events without a parsable reference go to `unmatched_email_event`. | Event with tenant B's prefix and tenant A's item ID changes nothing in either tenant; unmatched event is invisible to Admin endpoints | T-037 |
| `/health`, `/health/alerts`, `/client-errors`, static legal pages | No tenant context; read only non-tenant tables (`sending_state`, `ops_heartbeat`) or nothing | Responses contain no tenant data (asserted with two seeded tenants) | T-039 |

- **Operator entry points** (Operator session, scope `operator`; each has a cross-tenant test and a threat row; design-audit-2 #1):

| Entry point | Mechanism | Cross-tenant test | Threat |
|---|---|---|---|
| Support session start `POST /operator/support-sessions` (grantId) and the tenant-list grant badge | SECURITY DEFINER `grant_lookup(grant_id)` (allow-listed, pinned `search_path`, EXECUTE for `rd_app` only) returns `(tenant_id, expires_at)` only when that one grant is neither revoked nor expired. The badge reads `tenant.active_grant_id` (set and cleared by the Admin's grant actions in the same transaction) and shows only if `grant_lookup` confirms it. The session then sets tenant and `app.grant_id`; every later request re-checks through `grant_active()`. | Revoked, expired or other-tenant grant ID → no session, no badge; under a live grant for tenant A, tenant B's rows stay invisible; after expiry the next query sees zero client rows | T-052 |
| Tenant-admin actions: first Admin invitation `POST /operator/tenants/{id}/admin-invitation` (R-022) and sole-Admin MFA reset `POST /operator/tenants/{id}/users/{userId}/mfa-reset` (Q-061) | Scope `operator`, tenant from the path, no grant. Only `app_user`, `invitation`, `recovery_code`, `audit_event` (and the `spring_session` revocation) are touched; client-table policies return nothing without a grant. | Same context reading any client table returns zero rows; a path tenant B with a user ID of tenant A → `404`; reset touches only the named sole Admin | T-053 |
| Account-state and billing actions: `PUT /operator/tenants/{id}/payment-link`, `POST /operator/tenants/{id}/access-state`, `PUT /operator/tenants/{id}/deletion-date` (R-017, R-018, R-020, ADR-0006) and the active-user count on `GET /operator/tenants/{id}` | Scope `operator`, tenant from the path, no grant. Writes only that `tenant` row (its own policy allows scope `operator`); the active-user count is a `count(*)` on `app_user`, a tenant-admin table; the audit event goes through `OperatorAuditWriter`. The deletion date is refused before the later of `read_only_since + 30 days` and the entered paid-through date. | Same context reading any client table returns zero rows; an action on tenant B changes no column of tenant A; each action's event lands in the path tenant's log | T-061 |
| Operator events in tenant `audit_event` (tenant creation, invitation, MFA reset, account-state and billing actions, exports, actions under a grant) | `OperatorAuditWriter`: inserts with `app.tenant_id` set to the target tenant (created tenant, path tenant, grant tenant or export tenant), so `WITH CHECK` passes; Operator-global events go to `operator_audit_event`. | Event lands only in the target tenant's log, visible to its Admins; insert with another tenant set fails | T-054 |
| Data-return export `export-tenant --tenant <id>` (R-019, ADR-0012) | App CLI run over SSH as `rd_app` (never `rd_owner`), scope `system`, tenant from the argument; reads client tables under RLS; writes the archive under `tenants/<id>/exports/` and the audit event through `OperatorAuditWriter`. | Export of tenant A with tenant B seeded holds no B row; missing or unknown tenant refused; audit event only in A | T-062 |

- Required tests (NFR-001 DoD): the schema test fails if a table outside the allow-list lacks `tenant_id not null` and its single policy, if a client table lacks the grant clause, or if a SECURITY DEFINER function outside the allow-list (`auth_lookup`, `grant_lookup`) exists; the endpoint-inventory test fails if a handler mapping (public and Operator routes included) has no cross-tenant test entry; an integration test proves `rd_app` cannot UPDATE or DELETE either audit table and that the `rd_owner` purge removes only rows older than 12 months.
- Object storage keys are prefixed `tenants/<tenant_id>/…`, and the key is always rebuilt server-side from the context.
