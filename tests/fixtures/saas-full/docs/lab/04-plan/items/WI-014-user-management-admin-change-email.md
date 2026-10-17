---
id: WI-014
type: work-item
status: draft
version: 0.1
depends_on: [WI-008, WI-012, WI-013, design, ux, ADR-0003, ADR-0011, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-02
traces: [R-002, NFR-005, NFR-006, NFR-007, NFR-030]
kind: new
execution: todo
risk_flags: [personal-data, external-party, intent-gap]
files: [backend/src/main/java/rd/identity/users/, backend/src/main/java/rd/identity/invitation/, backend/src/main/java/rd/notifications/AdminChangeNotifier.java, backend/src/main/resources/templates/mail/admin-change.html, backend/src/main/resources/templates/mail/admin-change.txt, frontend/src/app/broker/users/, e2e/tests/flow-09-users-roles.spec.ts, backend/src/test/java/rd/identity/users/]
size: M
---

# WI-014: Let Admins manage users and roles, and email the support address on Admin changes

## Goal
An Admin invites, re-roles and removes users of their brokerage (never the last Admin), removal cuts access within a minute and is journalled, and every Admin activation, removal, promotion or demotion sends one minimal email to the support address.

## Context
- [design § Identity and access](../../03-design/design.md#identity-and-access) — removal sets `removed` and revokes sessions; last Admin cannot be removed or demoted; Admin-change triggers.
- [design § Notifications](../../03-design/design.md#notifications) — Admin-change email: to `SUPPORT_ADDRESS`, brokerage name, the Admin's name and email, change type only.
- [ADR-0011 Consequences](../../decisions/ADR-0011-support-mailbox.md#consequences) — why the email exists (pilot-Admin list) and its retention.
- [ADR-0003 Consequences](../../decisions/ADR-0003-authentication-sessions-mfa.md#consequences) — `EMAIL_ALREADY_USED` across tenants, 20 invitations per Admin per hour, attempts audit-logged.
- [design § Resources](../../03-design/design.md#resources) — `GET/POST /users`, `PATCH/DELETE /users/{id}`; [error model](../../03-design/design.md#error-model) — `LAST_ADMIN`, `EMAIL_ALREADY_USED`, `RATE_LIMITED`.
- [design § Roles and permissions](../../03-design/design.md#roles-and-permissions) — Admin only, Operator never (with or without a grant).
- [ux.md Flow 9](../../03-design/ux.md#flow-9--users-and-roles) — list (role, status, last sign-in), dialogs and error texts.
- [design § Verification strategy](../../03-design/design.md#verification-strategy) — NFR-030 row: the GreenMail test of the email.
- [WI-011](WI-011-operator-creates-tenant.md) `InvitationService`, [WI-013](WI-013-password-reset-throttling.md) `RateLimits` (invitation limit), WI-012's acceptance in `rd/identity/invitation/` (hook the activation email there).
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-006, T-041, T-063, T-064.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Admin-change email (defined here), Session revocation, Privacy journal (`user_removed`), Audit writers, E2E sign-in helper, Test registries.
- Admin name: [NEEDS CLARIFICATION: the email and Flow 9's removal dialog use the Admin's name, but `app_user` has no name field (design § Entities). Use the email address in its place, or add a name field to `app_user` through a change request?]

## Acceptance criteria
### AC-1: Invite users
- Given an Admin of tenant A (seeded tenant B with a user)
- When the Admin invites a Member, an Admin, an address used in A or B, and a 21st address within the hour
- Then invited users appear with their role and get the invitation email; the used address gets `409 EMAIL_ALREADY_USED` with no tenant name; the 21st gets `429 RATE_LIMITED`; each attempt is in A's audit log
- Verify: `UserInvitationIT` with GreenMail

### AC-2: Change roles and remove users
- Given tenant A with two Admins, a Member and an invited user
- When the Admin promotes the Member, demotes an Admin, removes the invited user and an active user, then tries to demote or remove the last Admin
- Then roles change, removed users get `removed` with every session revoked at once and their pending invitation voided, a `user_removed` journal entry and an audit event commit with each removal, and the last-Admin attempts return `409 LAST_ADMIN`
- Verify: `UserManagementIT` (revocation, journal, audit rows)

### AC-3: Access rules
- Given users of tenants A and B, a Member and an Operator with and without a grant
- When each calls the `/users` endpoints, and an Admin of A targets a user ID of B
- Then only the Admin succeeds, the others get the matrix statuses, and the foreign ID returns `404`
- Verify: `RoleMatrixTest` rows; `UserCrossTenantIT`

### AC-4: Admin-change email
- Given `SUPPORT_ADDRESS` set and tenant A
- When an Admin accepts an invitation, an Admin is removed, a Member is promoted and an Admin demoted; then a Member is invited, accepts and is removed; and one change rolls back
- Then exactly one email per Admin change reaches GreenMail at the support address after commit, holding only the brokerage name, the Admin's identity and email, and the change type; Member changes and the rolled-back change send none
- Verify: `AdminChangeEmailIT` with GreenMail (NFR-030 row, T-063)

### AC-5: Users screen and Flow 9 end to end
- Given an Admin signed in through the helper
- When they invite a Member, change a role, remove a user and try to remove themselves as last Admin
- Then the list, dialogs and errors show the Flow 9 French texts and the removed user's session ends
- Verify: `cd frontend && npm test` — `users.spec.ts`; `cd e2e && npx playwright test tests/flow-09-users-roles.spec.ts`

## Files / components
- `rd/identity/users/` — users controller and service.
- `rd/identity/invitation/` — activation hook for the Admin-change email.
- `rd/notifications/AdminChangeNotifier.java` — after-commit email; `templates/mail/admin-change.html`, `.txt`.
- `frontend/src/app/broker/users/` — users screen.
- `e2e/tests/flow-09-users-roles.spec.ts` — Flow 9.
- `backend/src/test/java/rd/identity/users/` — tests above, role and inventory entries.

## Out of scope
- MFA resets (WI-015); purge of removed users after 30 days (WI-044); read-only refusals (WI-039).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-09-users-roles.spec.ts` — green.

## Rollback
Revert the commit; no schema change. Removed users stay removed (re-invite them if needed). Under 15 minutes.
