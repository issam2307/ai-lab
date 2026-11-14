---
id: WI-040
type: work-item
status: draft
version: 0.1
depends_on: [WI-011, WI-016, WI-019, WI-021, nfr, design, ux, ADR-0002, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-03
traces: [NFR-038, NFR-006, NFR-007, NFR-001, R-022]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/resources/db/migration/V040_1__grant_lookup.sql, backend/src/main/java/rd/support/, backend/src/main/java/rd/operator/tenants/, frontend/src/app/broker/support/, frontend/src/app/operator/tenants/, frontend/src/app/shared/layout/, e2e/tests/flow-12-support.spec.ts, backend/src/test/java/rd/support/]
size: M
---

# WI-040: Let Admins grant support access and Operators work under a live grant

## Goal
An Admin grants 1–24 h of support access and can revoke it; the Operator sees the confirmed badge and opens a support session that runs under that tenant and grant; every request in it is in the tenant's audit log; an expired or revoked grant ends support mode on the next request.

## Context
- [design § Operator support access](../../03-design/design.md#operator-support-access) — grant 1–24 h (default 4 h), revocable at any time; the session carries `grantId`, the tenant comes from the grant and is re-checked per request; every request writes an audit event (method, route template, target IDs) visible to Admins; banner with the remaining time.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — support-session row: `grant_lookup(grant_id)` SECURITY DEFINER (allow-listed, pinned `search_path`, EXECUTE for `rd_app` only) returns `(tenant_id, expires_at)` for one non-revoked, unexpired grant only; the badge reads `tenant.active_grant_id`, set and cleared by the Admin's grant actions in the same transaction, and shows only if `grant_lookup` confirms it (T-052).
- [design § Roles and permissions](../../03-design/design.md#roles-and-permissions) — grant or revoke: Admin only; the "Operator (active grant)" column (Q-063: view everything, edit clients, policies and imports; no approval, users, settings, billing, export or closure).
- [design § Resources](../../03-design/design.md#resources) — `GET/POST /support-grants`, `DELETE /support-grants/{id}`, `POST /operator/support-sessions`, `DELETE /operator/support-sessions/current`; [error model](../../03-design/design.md#error-model) — `GRANT_EXPIRED`.
- [ux.md Flow 12](../../03-design/ux.md#flow-12--support-access-admin-and-operator) — "Accès support", duration, "Autoriser", end time, "Révoquer"; badge "Support autorisé jusqu'à <heure>", "Ouvrir", banner "Session support — <cabinet> — expire dans N min", "Accès support expiré"; UX-12 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [WI-019](WI-019-support-grant-clause.md) — `support_grant`, `grant_active()`, session attributes `supportGrantId` / `supportTenantId` mapped to `TenantContext` and `SUPPORT_SESSION`, `SupportSessionFixture`; [WI-011](WI-011-operator-creates-tenant.md) — tenant list; [WI-016](WI-016-audit-log-views.md) — Operator rows flagged in the Admin log; [WI-021](WI-021-policies.md) — policy edit used below.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-010, T-011, T-052, T-055.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Late audit actions (codes written here; French labels added by WI-039), Client-table grant clause, Schema-test lists (`grant_lookup` already allow-listed), Audit writers, `tenant` table, TenantContext sources, Migration naming, Test registries, E2E sign-in helper.
- Planner decisions: one live grant per tenant — a new grant revokes the previous one. `durationHours` outside 1–24 → `400 VALIDATION_FAILED`, field `durationHours`, code `OUT_OF_RANGE`. Admin events through `AuditWriter` (`SUPPORT_GRANT_CREATED`, meta grant ID and expiry; `SUPPORT_GRANT_REVOKED`); Operator events through `OperatorAuditWriter` (`SUPPORT_SESSION_STARTED`, `SUPPORT_SESSION_ENDED`, `SUPPORT_REQUEST`). `SUPPORT_REQUEST`, for every request in support mode, reads included: `target_type` = the matched route template (a code constant, never request data), `target_id` = the first path ID, meta = method and the other path UUIDs. Each request in support mode first calls `grant_lookup`; a dead grant clears the two session attributes and answers `403 GRANT_EXPIRED` without running the handler; the Operator's own session stays. `POST /operator/support-sessions` returns the tenant name and `expiresAt`; the tenant list returns `supportGrant {id, expiresAt}` only when `grant_lookup` confirms `active_grant_id`. In support mode the SPA serves the `/app/**` screens the matrix allows, with the banner; the support-session state and the area check live in `shared/layout/` (if the `/app` guard is declared in `app.routes.ts`, its one-line hook is recorded under D3).

## Acceptance criteria
### AC-1: Admin grants
- Given tenant A with an Admin and a Member, and tenant B
- When the Admin creates a grant without a duration, then one of 24 h, then one of 25 h, revokes the live one; a Member and an Operator call the same endpoints
- Then the first lasts 4 h; the second replaces it (first revoked); the 25 h one gets `OUT_OF_RANGE`; revocation sets `revoked_at`, `revoked_by` and clears `active_grant_id` in the same transaction; each action has one audit row in A; the others get the matrix statuses
- Verify: `SupportGrantApiIT`; `RoleMatrixTest` rows; `EndpointInventoryTest` entries

### AC-2: `grant_lookup`, badge and session start (T-052)
- Given grants of A — live, revoked, expired — and a live grant of B
- When `grant_lookup` is called with each ID and a random UUID, the Operator lists tenants, and starts a session with each ID
- Then only live grants return `(tenant_id, expires_at)` and no other column; only the live grants show a badge; only they start a session (others `404`); a session on A's grant sees no row of B
- Verify: `GrantLookupIT`, `SupportSessionStartIT`; `SchemaTest` (allow-list)

### AC-3: Per-request audit and expiry (UX-12)
- Given an Operator support session on A
- When they list clients and edit a policy, the Admin revokes the grant, the Operator sends one more request; then a new session runs past its `expires_at`
- Then each request has one `SUPPORT_REQUEST` row in A (route template, IDs, no field values); the request after revocation and the first after expiry get `403 GRANT_EXPIRED`, end support mode and change nothing; the Admin log lists every row flagged as Operator
- Verify: `SupportRequestAuditIT`, `SupportExpiryIT`

### AC-4: Scope under a grant (Q-063)
- Given a support session on A
- When the Operator edits a client and a policy, then reads the tenant audit log and creates a grant; and `RoleMatrixTest` runs its "Operator (active grant)" column with a session started through `POST /operator/support-sessions`
- Then the edits succeed; the log and the grant get `403` and change nothing; every row present in that column (batch approval, users and settings included) passes with the real session as it does with the fixture
- Verify: `SupportScopeIT`; `RoleMatrixTest`

### AC-5: Screens and Flow 12 end to end
- Given local Compose, an Admin and an Operator signed in through the helper
- When the Admin grants 1 h, the Operator opens the session from the badge and views the client list, then the Admin revokes
- Then "Accès support" shows the end time and "Révoquer"; the badge and the banner show their texts on every page; after revocation the next action returns the Operator to the console with "Accès support expiré"; the Admin log shows the session's actions
- Verify: `cd frontend && npm test` — `support-access.spec.ts`, `support-banner.spec.ts`, `operator-tenants.spec.ts`; `cd e2e && npx playwright test tests/flow-12-support.spec.ts`

## Files / components
- `V040_1__grant_lookup.sql` — `grant_lookup` owned by `rd_owner`, EXECUTE for `rd_app`, `-- DOWN:` block.
- `rd/support/` — grant controller and service, support-session start and end, per-request check and audit.
- `rd/operator/tenants/` — `supportGrant` in the tenant list.
- `frontend/src/app/broker/support/` — "Accès support"; `frontend/src/app/operator/tenants/` — badge, "Ouvrir"; `frontend/src/app/shared/layout/` — support banner, support-mode area check.
- `e2e/tests/flow-12-support.spec.ts` — Flow 12.
- `backend/src/test/java/rd/support/` — tests above, registry entries, role rows.

## Out of scope
- French labels of these events (WI-039); closing expired grants in the `account-lifecycle` job (WI-042); read-only refusal of new grants (WI-039).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-12-support.spec.ts` — green.

## Rollback
Revert and run the `-- DOWN:` block of `V040_1`; without `grant_lookup` no support session can start, and `grant_active()` keeps client tables closed to Operators. Grant rows stay as history. Under 15 minutes.
