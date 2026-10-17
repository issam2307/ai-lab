---
id: WI-019
type: work-item
status: draft
version: 0.1
depends_on: [WI-005, WI-012, design, ADR-0002, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-03
traces: [NFR-001, NFR-038, NFR-006]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/resources/db/migration/V019_1__support_grant.sql, backend/src/main/java/rd/support/grant/, backend/src/test/java/rd/tenancy/SchemaTest.java, backend/src/test/java/rd/platform/security/, backend/src/test/java/rd/support/grant/]
size: S
---

# WI-019: Add the support-grant model and the client-table grant clause

## Goal
`support_grant` exists, `grant_active()` lets client-table policies refuse scope `operator` without a live grant of the current tenant, the schema test enforces that clause on every client table, and an Operator session carrying a grant runs with that tenant and grant in its `TenantContext`.

## Context
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — the 8 client tables; the clause `AND (current_setting('app.scope', true) <> 'operator' OR grant_active())`; `grant_active()` (invoker rights, STABLE) is true only when `app.grant_id` names a non-revoked, unexpired `support_grant` row of the current tenant; `support_grant` is a tenant-admin table (plain policy); the schema-test requirement.
- [design § Entities](../../03-design/design.md#entities) — `support_grant` fields (`expires_at` ≤ 24 h after `granted_at`), kept 12 months.
- [design § Operator support access](../../03-design/design.md#operator-support-access) — the session carries `grantId`, `TenantContext` takes the tenant from the grant, each request re-checks it.
- [design § Roles and permissions](../../03-design/design.md#roles-and-permissions) — the "Operator (active grant)" column the role matrix tests.
- [WI-005](WI-005-tenant-context-rls.md) — `app.grant_id` is already set on every checkout; `SchemaTest` and its lists.
- [quality § Definition of Ready](../quality.md#definition-of-ready) — R2: A-017 confirmed by WI-005 before this item.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-010, T-052 (D5 evidence).
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Client-table grant clause (defined here), Schema-test lists (only this item edits `SchemaTest`), Tenant RLS policy, Migration naming, TenantContext sources, Test registries.
- Planner decisions: an Operator session holding the session attributes `supportGrantId` and `supportTenantId` runs with `TenantContext(tenant = supportTenantId, scope operator, grantId = supportGrantId)` and gains the authority `SUPPORT_SESSION`, which client-data endpoints allow where the matrix says ✔. A filter in `rd/support/grant/`, ordered after WI-009's principal filter, does the mapping. WI-040 sets the two attributes at session start after `grant_lookup`, ends the session with `GRANT_EXPIRED` and audits each request; this item only maps them. `SupportSessionFixture` (test) inserts a live grant and builds such a session, so every later item's "Operator with grant" role rows and cross-tenant tests run against real RLS. The migration's header comment holds the exact client-table policy text that later client-table migrations copy.

## Acceptance criteria
### AC-1: `support_grant` table
- Given tenants A and B
- When grants for A are inserted with expiries 1 h, 24 h and 25 h after `granted_at`, then read under A and under B
- Then the 25 h grant is refused by a check constraint; A's grants are visible under A only
- Verify: `SupportGrantIT`

### AC-2: Grant clause fails closed
- Given a throwaway table created in the test with a client-table policy, rows of A and B, grants of A (live, revoked, expired) and a live grant of B
- When rows are read and inserted with scope `user` for A; scope `operator` for A with no grant, with each A grant and with B's grant; and after the live grant's `expires_at` is moved into the past as `rd_owner`
- Then scope `user` and the live A grant see A's rows only and can insert for A; every other case sees zero rows and its insert fails
- Verify: `GrantClauseIT` (T-010, T-052 cases)

### AC-3: Schema test enforces the clause
- Given `SchemaTest` with the 8 client tables of ADR-0002
- When it runs on the migrated database, and on a throwaway schema holding a client table whose single policy lacks the clause
- Then it passes now (client tables not yet created are skipped; each one created later must carry the clause in both `USING` and `WITH CHECK`) and fails on the negative case
- Verify: `SchemaTest` green; its negative case fails as expected

### AC-4: Support-session context
- Given an Operator session built by `SupportSessionFixture` for tenant A, and an Operator session without the attributes
- When each calls a test-only endpoint that reads the throwaway client table and requires `SUPPORT_SESSION`, before and after A's grant is revoked
- Then the first runs with tenant A, scope `operator` and the grant ID and gets A's rows, then zero rows after revocation; the second gets `403` and runs with no tenant
- Verify: `SupportSessionContextIT`; `RoleMatrixTest` wired to the fixture for the "Operator with grant" column

## Files / components
- `V019_1__support_grant.sql` — `support_grant` (plain policy, expiry check), `grant_active()`, grants to `rd_app`, header comment with the client-table policy text, `-- DOWN:` block.
- `backend/src/main/java/rd/support/grant/` — `SupportGrant` entity and repository, support-session context filter.
- `backend/src/test/java/rd/tenancy/SchemaTest.java` — grant-clause assertion.
- `backend/src/test/java/rd/platform/security/` — `SupportSessionFixture`, matrix column wiring.
- `backend/src/test/java/rd/support/grant/` — tests above.

## Out of scope
- Admin grant endpoints and screens, `grant_lookup`, session start and end, `GRANT_EXPIRED`, per-request audit events, the tenant-list badge and `tenant.active_grant_id` (WI-040); the client tables themselves (WI-020 onward).

## Verification
1. `cd backend && ./mvnw verify` — the tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.

## Rollback
Revert and run the `-- DOWN:` block of `V019_1` (drops `grant_active()` and `support_grant`); no client table exists yet and only test grants exist. Under 15 minutes.
