---
id: WI-016
type: work-item
status: draft
version: 0.1
depends_on: [WI-007, WI-012, design, ux, ADR-0002, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-03
traces: [NFR-007, NFR-038, NFR-006, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/java/rd/audit/view/, frontend/src/app/broker/audit/, frontend/src/app/operator/audit/, backend/src/test/java/rd/audit/view/]
size: S
---

# WI-016: Show the tenant audit log to Admins and the Operator-global log to Operators

## Goal
An Admin reads their brokerage's audit log with Operator actions highlighted, and an Operator reads the Operator-global log, each through its own endpoint that never returns the other's rows.

## Context
- [design § Audit](../../03-design/design.md#audit) — `audit_event` (tenant) vs `operator_audit_event` (Operator-global); meta holds IDs, counts and dates; Admins see their log with Operator events highlighted.
- [design § Entities](../../03-design/design.md#entities) — fields of both tables.
- [design § Resources](../../03-design/design.md#resources) — `GET /audit-events`, `GET /operator/audit-events`; [conventions](../../03-design/design.md#conventions) — paging `{items, page, size, total}`, size ≤ 100.
- [design § Roles and permissions](../../03-design/design.md#roles-and-permissions) — tenant log: Admin only (not Member, not Operator with or without grant).
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — only Operator endpoints read `operator_audit_event`.
- [ux.md Flow 12](../../03-design/ux.md#flow-12--support-access-admin-and-operator) — the log highlights Operator actions; UX-15 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria) (Operator, reason or dates, time); [screen inventory](../../03-design/ux.md#screen-inventory) — "Audit log" states.
- [ux.md § Accessibility and content](../../03-design/ux.md#accessibility-and-content) — no information by colour alone.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-011, T-040, T-054.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Audit writers, API conventions and errors, Formats and language, SPA routes, Test registries.
- Planner decisions: newest first, default page size 50. The actor shows as the user's email, "Opérateur RenewalDesk" plus the Operator's email, "Système" or "Client" by `actor_type`; the IP is not shown. Action codes map to French labels in `action-labels.ts` in the broker audit folder; an unknown code shows as "Action <code>" (later items add their labels when they add actions).

## Acceptance criteria
### AC-1: Tenant log endpoint
- Given tenants A and B with user, Operator and system events, and Operator-global events
- When an Admin of A calls `GET /api/v1/audit-events?page=0&size=50`
- Then only A's events return, newest first, paginated, each with time, actor label, action, target and meta, Operator events flagged; no `operator_audit_event` row appears
- Verify: `AuditViewIT` (cross-tenant and T-040 cases)

### AC-2: Operator-global log endpoint
- Given the same data
- When an Operator calls `GET /api/v1/operator/audit-events`, and an Admin calls it
- Then the Operator gets the global events only; the Admin gets `403`
- Verify: `OperatorAuditViewIT`

### AC-3: Access rules
- Given an Admin, a Member, an Operator without and with a grant, and an anonymous caller
- When each calls both endpoints
- Then only the matrix's allowed roles succeed
- Verify: `RoleMatrixTest` rows; `EndpointInventoryTest` entries

### AC-4: Screens
- Given the Admin "Journal d'audit" and the Operator audit view
- When they load with events, with none, and while loading
- Then rows show `jj/mm/aaaa hh:mm` Paris time, French action labels and the actor; Operator rows carry a text badge "Opérateur" as well as a highlight; the empty ("Aucun événement") and skeleton states show
- Verify: `cd frontend && npm test` — `audit-log.spec.ts`, `operator-audit.spec.ts`

## Files / components
- `rd/audit/view/` — the two read controllers and the actor label lookup.
- `frontend/src/app/broker/audit/` — Admin log screen, `action-labels.ts`.
- `frontend/src/app/operator/audit/` — Operator log screen.
- `backend/src/test/java/rd/audit/view/` — tests above.

## Out of scope
- Flow 12's E2E and the grant screens (WI-040); writing events (each feature); the purge (WI-043).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test` — green.

## Rollback
Revert the commit; read-only views, no data change. Under 10 minutes.
