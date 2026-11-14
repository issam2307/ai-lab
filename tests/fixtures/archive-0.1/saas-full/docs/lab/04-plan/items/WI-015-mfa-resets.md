---
id: WI-015
type: work-item
status: draft
version: 0.1
depends_on: [WI-014, design, ux, ADR-0002, ADR-0003, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-02
traces: [R-002, NFR-002, NFR-005, NFR-038, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, external-party]
files: [backend/src/main/java/rd/identity/mfa/, backend/src/main/resources/templates/mail/mfa-reset.html, backend/src/main/resources/templates/mail/mfa-reset.txt, frontend/src/app/broker/users/, frontend/src/app/operator/tenants/, e2e/tests/flow-09-users-roles.spec.ts, backend/src/test/java/rd/identity/mfa/]
size: S
---

# WI-015: Let an Admin reset a Member's MFA and the Operator reset a sole Admin's

## Goal
An Admin resets a Member's second factor, and the Operator resets the second factor of a tenant's only Admin after a call-back; either reset clears the factor and codes, revokes sessions, emails the user and is visible in the tenant's audit log.

## Context
- [ADR-0003 Consequences](../../decisions/ADR-0003-authentication-sessions-mfa.md#consequences) — Admin resets a Member (audit-logged); Operator resets a sole Admin after a call-back to the brokerage phone in settings, logged and visible to Admins (Q-061).
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — tenant-admin action row for `POST /operator/tenants/{id}/users/{userId}/mfa-reset` (scope `operator`, path tenant, no grant, path tenant and user must match → else `404`, only the named sole Admin touched).
- [design § Roles and permissions](../../03-design/design.md#roles-and-permissions) — rows "MFA reset of a Member" (Admin) and "MFA reset of a tenant's only Admin" (Operator, with or without grant).
- [design § Notifications](../../03-design/design.md#notifications) — the "your MFA was reset" system email.
- [design § Resources](../../03-design/design.md#resources) — `POST /users/{id}/mfa-reset` and the Operator route.
- [ux.md Flow 9](../../03-design/ux.md#flow-9--users-and-roles) — "Réinitialiser la double authentification"; [Flow 2](../../03-design/ux.md#flow-2--sign-in-recovery-and-password-reset) — lost phone and codes.
- [WI-011](WI-011-operator-creates-tenant.md) — tenant-admin context to reuse; [WI-010](WI-010-totp-recovery-codes.md) — enrolment the user goes through again; WI-012's rule keeps the free period unchanged on re-enrolment.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-032, T-053, T-054.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Session revocation, Audit writers, E2E sign-in helper, Test registries.
- Planner decisions: one `MfaResetController` in `rd/identity/mfa/` serves both routes. A reset clears `totp_secret_enc`, `totp_last_step`, `mfa_enrolled_at` and the user's recovery codes. An Admin target of the Admin route, or a non-sole-Admin target of the Operator route, gets `403 FORBIDDEN`. The call-back is a procedure: the Operator's confirmation dialog names the brokerage and recalls it; no field records it.

## Acceptance criteria
### AC-1: Admin resets a Member
- Given an enrolled Member of tenant A with an open session, and seeded tenant B
- When an Admin of A resets the Member; a Member of A and an Operator call the same route; the Admin targets another Admin and a user ID of B
- Then the factor and codes are cleared, the session is revoked at once, one French email reaches the Member after commit, and an audit event lands in A; the others get `403`, `403` and `404`
- Verify: `AdminMfaResetIT` with GreenMail; `RoleMatrixTest` rows

### AC-2: Operator resets a sole Admin
- Given tenant A with one active Admin, tenant C with two, and seeded tenant B
- When the Operator resets A's Admin, tries C's Admins, and calls path B with A's user ID
- Then A's Admin is reset (sessions revoked, email sent) with an Operator event in A's `audit_event`; C gets `403`; the mismatch gets `404`; no client or other tenant row is read or changed
- Verify: `OperatorMfaResetIT` (T-053, T-054)

### AC-3: Re-enrolment after a reset
- Given a reset user
- When they sign in with their password
- Then the session holds `MFA_ENROLMENT`, enrolment issues new codes, and the tenant's free-period dates are unchanged
- Verify: `MfaReenrolmentIT`

### AC-4: Screens and end to end
- Given the users screen and the Operator tenant detail
- When the Admin resets a Member and the Operator resets a sole Admin, each through a confirmation dialog
- Then the French texts show, and the reset Member's next sign-in goes to the enrolment screen
- Verify: `cd frontend && npm test` — `users.spec.ts`, `operator-tenants.spec.ts`; `cd e2e && npx playwright test tests/flow-09-users-roles.spec.ts` (reset step added)

## Files / components
- `rd/identity/mfa/` — `MfaResetController`, reset service.
- `templates/mail/mfa-reset.html`, `mfa-reset.txt` — "your MFA was reset" email.
- `frontend/src/app/broker/users/` — reset action; `frontend/src/app/operator/tenants/` — sole-Admin reset on the tenant detail.
- `e2e/tests/flow-09-users-roles.spec.ts` — reset step.
- `backend/src/test/java/rd/identity/mfa/` — tests above, role and inventory entries.

## Out of scope
- Operator account resets (WI-009's ops command); password resets (WI-013).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-09-users-roles.spec.ts` — green.

## Rollback
Revert the commit; no schema change. A user reset in error enrols again at the next sign-in. Under 15 minutes.
