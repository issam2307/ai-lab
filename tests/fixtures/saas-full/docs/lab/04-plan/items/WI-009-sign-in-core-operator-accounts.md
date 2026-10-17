---
id: WI-009
type: work-item
status: draft
version: 0.1
depends_on: [WI-003, WI-007, design, ADR-0002, ADR-0003, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-02
traces: [R-003, NFR-003, NFR-005, NFR-006, NFR-002]
kind: new
execution: todo
risk_flags: [personal-data, wide-footprint]
files: [backend/src/main/resources/db/migration/V009_1__identity.sql, backend/src/main/java/rd/identity/SecurityConfig.java, backend/src/main/java/rd/identity/session/, backend/src/main/java/rd/identity/password/, backend/src/main/resources/security/common-passwords.txt, ops/operator-account.sh, backend/src/test/java/rd/identity/, backend/src/test/java/rd/platform/security/]
size: M
---

# WI-009: Build the sign-in core, server sessions and Operator accounts

## Goal
An Operator can pass the password step and hold a JDBC-backed session with the ADR-0003 limits, every request carries a principal-derived `TenantContext`, one service revokes a user's sessions, and an endpoint × role matrix test guards every handler.

## Context
- [ADR-0003 Consequences](../../decisions/ADR-0003-authentication-sessions-mfa.md#consequences) — Argon2id defaults, common-password list, 2 h idle / 12 h absolute, cookie flags, revocation through `FindByIndexNameSessionRepository`, authority `MFA_ENROLMENT` until enrolled and `MFA_VERIFIED` for data, identical sign-in responses, Operators in `operator_user` / `operator_recovery_code`, Operator reset from the `ops` container.
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-003 (12 characters minimum, maximum ≥ 64, paste allowed) and NFR-005 limits.
- [design § Entities](../../03-design/design.md#entities) — `app_user`, `operator_user`, `operator_recovery_code`, `spring_session*` fields (create them all now).
- [design § Tenant context](../../03-design/design.md#tenant-context) — principal → `TenantContext` (user → its tenant, scope `user`; Operator → scope `operator`, no tenant).
- [design § Roles and permissions](../../03-design/design.md#roles-and-permissions) — `@PreAuthorize` on every controller method; the four role columns of the matrix.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — `app_user` is a tenant-admin table (plain policy); `rd_owner` reserved to `ops` and `migrate`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-001, T-003, T-005, T-006.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Session revocation (defined here), Test registries (role rows), Tenant RLS policy, Migration naming, TenantContext sources, API conventions and errors.
- Planner decisions: no session or a wrong email/password → `401` problem, code `FORBIDDEN`, same body for an unknown email; after the password step an enrolled account holds `MFA_PENDING`, a non-enrolled one `MFA_ENROLMENT`; a data endpoint then returns `403 MFA_REQUIRED` or `403 MFA_ENROLMENT_REQUIRED`. Session principal names are `operator:<id>` and `user:<id>`. Emails are stored trimmed and lowercased. Broker-user sign-in through `auth_lookup` is WI-012; this item signs in Operators only.
- Operator accounts: no design text says how the first Operator is created. Planner decision: `ops/operator-account.sh <email>` creates the Operator if absent, otherwise resets it (new random password printed once to the terminal, TOTP and recovery codes cleared, sessions deleted); run as `rd_owner`; the hash is Argon2id in the PHC format Spring's `Argon2PasswordEncoder` reads. WI-043 adds the script to the `ops` image; each run goes in the NFR-039 access log.

## Acceptance criteria
### AC-1: Password policy and hashing
- Given candidate passwords of 11, 12 and 64 characters and one from the common-password list
- When `PasswordPolicy` checks them and the encoder hashes a valid one
- Then 11 characters and the common password are refused, 12 and 64 accepted, and the stored hash is Argon2id with a 16-byte salt
- Verify: `PasswordPolicyTest`, `PasswordHashingTest`

### AC-2: Operator password step and principal context
- Given an Operator account, then an unknown email
- When `POST /api/v1/session` is called with the right password, a wrong one, and the unknown email; then `GET /me` and `DELETE /session`
- Then the right password renews the session ID and grants `MFA_ENROLMENT` or `MFA_PENDING`; both failures return the identical `401`; a test-only data endpoint answers `403 MFA_ENROLMENT_REQUIRED` / `MFA_REQUIRED`; requests run with scope `operator` and no tenant (a test user principal gets its tenant and scope `user`); sign-out ends the session
- Verify: `SessionControllerIT`, `PrincipalContextIT`

### AC-3: Session lifetime, cookie and revocation
- Given two signed-in principals with sessions in the JDBC store
- When 2 h pass idle, 12 h pass with activity (test clock), and `SessionRevocation` revokes the first principal
- Then the expired sessions answer `401`; the cookie is `HttpOnly; Secure; SameSite=Lax`; every session of the first principal is deleted at once and its next request gets `401`, the second principal is untouched
- Verify: `SessionLimitsIT`, `SessionRevocationIT`

### AC-4: Endpoint × role matrix harness
- Given per-feature role-row files for Admin, Member, Operator without grant, Operator with grant and anonymous
- When `RoleMatrixTest` lists every handler mapping
- Then it fails for a mapping without rows or with a mismatching status, and passes for `/session` and `/me`
- Verify: `RoleMatrixTest` green, with a negative case using a test-only controller

### AC-5: Operator account command
- Given the local Compose database
- When `ops/operator-account.sh owner@example.test` runs, then runs again
- Then the first run creates the Operator and prints a password that passes the AC-2 password step; the second prints a new one, the old one fails, TOTP fields and recovery codes are cleared and existing sessions are gone
- Verify: manual check on local Compose, output and `curl` results in evidence

## Files / components
- `V009_1__identity.sql` — `app_user` (policy), `operator_user`, `operator_recovery_code`, Spring Session JDBC tables, grants.
- `rd/identity/SecurityConfig.java` — filter chain, authorities, 401/403 problem responses.
- `rd/identity/session/` — `SessionController` (`/session`, `/me`), absolute-limit filter, `SessionRevocation`, principal → `TenantContext` filter.
- `rd/identity/password/` — `PasswordPolicy`, Argon2id encoder bean; `common-passwords.txt` — bundled list.
- `ops/operator-account.sh` — create or reset an Operator.
- `backend/src/test/java/rd/identity/`, `backend/src/test/java/rd/platform/security/` — tests above, matrix harness.

## Out of scope
- TOTP, recovery codes, `POST /session/mfa` (WI-010); `auth_lookup` and broker sign-in, sign-in screens (WI-012); throttling and rate limits (WI-010, WI-013); `PUT /me/password` (WI-013).

## Verification
1. `cd backend && ./mvnw verify` — the tests above, `SchemaTest`, `EndpointInventoryTest` green.
2. Local Compose: AC-5 steps, output in evidence.

## Rollback
Revert and run the `-- DOWN:` block of `V009_1`; only test and staging accounts exist. Under 15 minutes.
