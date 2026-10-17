---
id: WI-005
type: work-item
status: draft
version: 0.1
depends_on: [WI-002, design, ADR-0002, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-01
traces: [NFR-001, NFR-038]
kind: new
execution: todo
risk_flags: [wide-footprint, personal-data]
files: [backend/src/main/resources/db/migration/V005_1__tenant.sql, backend/src/main/java/rd/tenancy/TenantContext.java, backend/src/main/java/rd/tenancy/TenantAwareDataSource.java, backend/src/main/java/rd/tenancy/TenantIdentifierResolver.java, backend/src/main/java/rd/tenancy/Tenant.java, backend/src/test/java/rd/tenancy/, deploy/staging/check-a017.sh]
size: M
---

# WI-005: Lay the tenant context and RLS foundation, and confirm A-017 on staging

## Goal
Every database connection carries the tenant, scope and grant of its `TenantContext`, the `tenant` table exists with its own policy, schema and endpoint-inventory tests guard isolation, and A-017 is confirmed (or refuted) on the staging database.

## Context
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — the single policy text, `tenant` table policy (own row, or all rows for scope `operator`/`system`), `set_config` of `app.tenant_id`, `app.scope`, `app.grant_id` on every checkout, the required schema and inventory tests.
- [design § Tenant context](../../03-design/design.md#tenant-context) — `TenantContext` fields and the only sources that may fill it; Hibernate `@TenantId` fills `tenant_id` on insert.
- [design § Entities](../../03-design/design.md#entities) — every `tenant` field (create them all now); entities marked "no" are the global allow-list.
- [design § Assumptions](../../03-design/design.md#assumptions) — A-017 and what happens if it is false.
- [quality § Definition of Ready](../quality.md#definition-of-ready) — R2: no tenant data path starts before A-017 is confirmed; this item is exempt and runs the check.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-007, T-008 (D5 evidence).
- [backlog § Shared contracts](../backlog.md#shared-contracts) — rows Tenant RLS policy, Schema-test lists, TenantContext sources, `tenant` table, Test registries, Integration test base (two-tenant fixture), Migration naming.

## Acceptance criteria
### AC-1: Context set on every checkout
- Given `TenantContext` set to tenant A with scope `user`, and a pooled connection last used for tenant B
- When a repository query and an insert run
- Then the connection carries A's settings (all three overwritten, `app.grant_id` empty), the insert gets `tenant_id` A without code setting it, and with no context set a tenant-table query returns zero rows and an insert fails
- Verify: `TenantContextIT` (pool reuse B → A, no-context case)

### AC-2: `tenant` table policy
- Given tenants A and B seeded
- When `rd_app` reads `tenant` under scope `user` for A, then under `operator` and `system`
- Then it sees only A's row, then both rows
- Verify: `TenantPolicyIT`

### AC-3: Schema test
- Given the design's lists (global tables, SECURITY DEFINER allow-list `auth_lookup`, `grant_lookup`)
- When `SchemaTest` runs against the migrated database
- Then it fails on any table outside the global list lacking `tenant_id uuid not null`, RLS or exactly one policy, and on any SECURITY DEFINER function outside the allow-list
- Verify: `SchemaTest` green, and its negative cases (a table without policy, an extra SECURITY DEFINER function, created in a throwaway schema) fail as expected

### AC-4: Endpoint-inventory test
- Given the per-feature cross-tenant registry files
- When `EndpointInventoryTest` lists every handler mapping, public and Operator routes included
- Then it fails for a mapping without a registry entry; `/health` has its entry (no tenant data with A and B seeded, T-039)
- Verify: `EndpointInventoryTest` green, with a negative case using a test-only controller

### AC-5: A-017 on staging
- Given the staging database from WI-002
- When `deploy/staging/check-a017.sh` runs
- Then it reports `rolbypassrls = false` for `rd_app`, no table owned by `rd_app`, and the cross-tenant check as `rd_app` (A and B inserted as `rd_owner`; under A only A is visible, an insert for B fails) passing
- Verify: script output attached to the evidence; if any check fails, stop and report it — ADR-0002 must be revised through /ai-lab:change-request before any tenant data path (DoR R2)

## Files / components
- `V005_1__tenant.sql` — `tenant` with every design field, its policy, grants to `rd_app`.
- `TenantContext.java` — request-, job- or script-scoped holder (`tenantId`, `scope`, `actor`, `grantId`).
- `TenantAwareDataSource.java` — `set_config` of the three settings on each checkout.
- `TenantIdentifierResolver.java` — Hibernate `@TenantId` resolver.
- `Tenant.java` — entity.
- `backend/src/test/java/rd/tenancy/` — `TenantContextIT`, `TenantPolicyIT`, `SchemaTest`, `EndpointInventoryTest`, `TwoTenantFixture`, registry discovery.
- `deploy/staging/check-a017.sh` — the A-017 check.

## Out of scope
- `grant_active()` and the client-table clause (WI-019); `auth_lookup` (WI-009); `grant_lookup` (WI-040); the endpoint × role matrix (WI-009).

## Verification
1. `cd backend && ./mvnw verify` — the tests above green.
2. `deploy/staging.sh up`, deploy, `deploy/staging/check-a017.sh` — all checks pass, output in evidence.

## Rollback
Revert and run the `-- DOWN:` block of `V005_1` (drops `tenant`); only staging and test data exist. Under 15 minutes. If A-017 fails, nothing is rolled back: the plan stops at DoR R2.
