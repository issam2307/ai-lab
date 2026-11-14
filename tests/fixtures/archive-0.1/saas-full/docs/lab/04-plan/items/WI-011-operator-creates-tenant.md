---
id: WI-011
type: work-item
status: draft
version: 0.1
depends_on: [WI-004, WI-007, WI-010, design, ux, ADR-0002, ADR-0003, ADR-0010, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-03
traces: [R-022, R-002, NFR-001, NFR-007, NFR-038]
kind: new
execution: todo
risk_flags: [personal-data, external-party]
files: [backend/src/main/resources/db/migration/V011_1__invitation.sql, backend/src/main/java/rd/tenancy/TenantBoundToken.java, backend/src/main/java/rd/identity/invitation/, backend/src/main/java/rd/operator/tenants/, backend/src/main/resources/templates/mail/invitation.html, backend/src/main/resources/templates/mail/invitation.txt, frontend/src/app/operator/tenants/, backend/src/test/java/rd/operator/]
size: M
---

# WI-011: Let the Operator create a tenant and invite its first Admin

## Goal
The Operator creates a brokerage (optionally with a pre-assigned UUID), sees it in the tenant list, and sends or re-sends a single-use, tenant-bound, 7-day invitation to its first Admin, all audit-logged in that tenant and touching only tenant-admin tables.

## Context
- [design § Operator console](../../03-design/design.md#operator-console) — tenant fields at creation (name, declared book size, optional pre-assigned UUID); list shows state and free-period end.
- [design § Identity and access](../../03-design/design.md#identity-and-access) — invitation single-use, tenant-bound, valid 7 days; emails unique across tenants.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — tenant-bound token format and lookup; tenant-admin action row (scope `operator`, path tenant, no grant, only tenant-admin tables, path tenant/user mismatch → `404`); `tenant` policy allows scope `operator`.
- [ADR-0003 Consequences](../../decisions/ADR-0003-authentication-sessions-mfa.md#consequences) — `EMAIL_ALREADY_USED` for an address in this or another tenant, no tenant name revealed.
- [ADR-0010 Consequences](../../decisions/ADR-0010-concierge-test-mailer.md#consequences) — a concierge pilot is created with its assigned UUID and seeded before the first Admin invitation.
- [design § Account states](../../03-design/design.md#account-states) — a new tenant is `PENDING`.
- [design § Audit](../../03-design/design.md#audit) — tenant creation, invitation and invitation attempts are Operator events in the tenant's log.
- [ux.md Flow 13](../../03-design/ux.md#flow-13--operator-creates-a-brokerage) — "Nouveau cabinet" form, states "En attente de première connexion" / "Période gratuite — fin le <date>", "Renvoyer l'invitation"; invitation subject "Rejoignez <cabinet> sur RenewalDesk" ([Flow 1](../../03-design/ux.md#flow-1--first-sign-in-and-mfa-enrolment)).
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-034, T-041, T-053, T-054.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Tenant-bound token (defined here), `tenant` table, Audit writers, Config keys (`APP_BASE_URL`), Tenant RLS policy, Migration naming, Test registries.
- Planner decisions: inviting creates an `app_user` with status `invited` and the role, plus an `invitation` row; the unique email index maps to `409 EMAIL_ALREADY_USED`. `InvitationService` (create, re-send, find valid token) is reused by WI-012 and WI-014. Re-sending invalidates the tenant's previous pending first-Admin invitation. The Operator's first-Admin invitation is refused with `403 FORBIDDEN` once the tenant has an active Admin. With a pre-assigned UUID the form creates the tenant only and the invitation is sent from the tenant detail after seeding; otherwise it creates and invites in one go.

## Acceptance criteria
### AC-1: Create a tenant
- Given a signed-in Operator (`MFA_VERIFIED`)
- When `POST /api/v1/operator/tenants` is called without and with a pre-assigned `id`
- Then each tenant exists in `PENDING` with `lead_time_days` 90, the given name and declared book size (and that UUID), with a creation event in its own `audit_event` (actor `operator`); an `id` already in use is refused with `400 VALIDATION_FAILED`; Admin, Member and anonymous get the matrix statuses
- Verify: `OperatorTenantIT`; `RoleMatrixTest` rows

### AC-2: Tenant-bound token
- Given an invitation for tenant A
- When its token is looked up as issued, with tenant B's prefix, expired, and after use
- Then only the issued form finds it; only the SHA-256 of the random part is stored
- Verify: `TenantBoundTokenTest`; `InvitationLookupIT` (T-034 swap case)

### AC-3: First-Admin invitation and re-send
- Given tenant A in `PENDING`
- When the Operator invites an email, re-sends it, then invites an address already used in A or in tenant B
- Then one French email per send reaches GreenMail after commit with the `<APP_BASE_URL>/invitation/<token>` link, the earlier token stops working, the used address gets `409 EMAIL_ALREADY_USED` without a tenant name, and each attempt is in A's audit log
- Verify: `AdminInvitationIT` with GreenMail

### AC-4: Tenant-admin context stays in its lane
- Given tenants A and B seeded
- When the Operator acts on A through the path, and calls `admin-invitation` on path B for a user of A
- Then only `tenant`, `app_user`, `invitation` and `audit_event` rows of A change, and the mismatch returns `404`
- Verify: `TenantAdminContextIT` (T-053); `EndpointInventoryTest` entries

### AC-5: Operator screens
- Given the Operator area
- When the tenant list, "Nouveau cabinet" and the tenant detail are used
- Then the list shows name, state label and free-period end; the form follows the planner rule on pre-assigned UUIDs; the detail offers "Renvoyer l'invitation"; "Cette adresse est déjà utilisée" shows on `EMAIL_ALREADY_USED`
- Verify: `cd frontend && npm test` — `operator-tenants.spec.ts`

## Files / components
- `V011_1__invitation.sql` — `invitation` with its policy, grants.
- `rd/tenancy/TenantBoundToken.java` — format, hashing, prefix parsing.
- `rd/identity/invitation/` — `InvitationService`, entity.
- `rd/operator/tenants/` — Operator tenant controller, creation service, tenant-admin context.
- `templates/mail/invitation.html`, `invitation.txt` — invitation email.
- `frontend/src/app/operator/tenants/` — list, new tenant, detail.
- `backend/src/test/java/rd/operator/` — tests above.

## Out of scope
- Accepting the invitation and Flow 13's E2E (WI-012, through the sign-in helper); Admin invitations of users (WI-014); concierge seed (WI-027); grant badge, billing flags, payment link (WI-038, WI-040).

## Verification
1. `cd backend && ./mvnw verify` — the tests above, `RoleMatrixTest`, `EndpointInventoryTest`, `SchemaTest` green.
2. `cd frontend && npm test` — green.

## Rollback
Revert and run the `-- DOWN:` block of `V011_1`; only staging tenants exist. Under 15 minutes.
