---
id: WI-013
type: work-item
status: draft
version: 0.1
depends_on: [WI-012, design, ux, nfr, ADR-0002, ADR-0003, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-02
traces: [R-003, NFR-003, NFR-004, NFR-005, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data, external-party]
files: [backend/src/main/resources/db/migration/V013_1__password_reset.sql, backend/src/main/java/rd/identity/password/, backend/src/main/java/rd/identity/session/, backend/src/main/resources/templates/mail/password-reset.html, backend/src/main/resources/templates/mail/password-reset.txt, frontend/src/app/public/password-reset/, e2e/tests/flow-02-sign-in-reset.spec.ts, backend/src/test/java/rd/identity/password/]
size: M
---

# WI-013: Add password reset and change, the password-step throttle and the request limits

## Goal
A user resets a forgotten password through a single-use 24 h tenant-bound link that revokes their sessions and lifts a lock, a signed-in user changes their password, wrong passwords throttle the account, and the NFR-004 request limits answer `429`.

## Context
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-003 (reset links single-use, ≤ 24 h), NFR-004 (5 failures → ≥ 1 min, ≤ 25 per 24 h; reset ≤ 10 per IP per hour; ≤ 300 API requests per user per minute, then `429`), NFR-005 (revocation on password change).
- [ADR-0003 Consequences](../../decisions/ADR-0003-authentication-sessions-mfa.md#consequences) — a completed reset clears the counter; Bucket4j in memory per instance; identical responses; per-Admin limit of 20 invitations per hour; no public reset for Operators.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — reset request by email through `auth_lookup`; reset row (`password_reset` reached only through its token; swap test).
- [design § Resources](../../03-design/design.md#resources) — `PUT /me/password`, `POST /password-resets`, `POST /password-resets/{token}`.
- [ux.md Flow 2](../../03-design/ux.md#flow-2--sign-in-recovery-and-password-reset) — "Si un compte existe, un e-mail a été envoyé.", link valid 24 h, reset signs out everywhere and lifts the lock; UX-03 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [WI-010](WI-010-totp-recovery-codes.md) — `AccountThrottle` and its counter rule (applied here to the password step).
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-001, T-005, T-035, T-042.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Tenant-bound token, Session revocation, E2E sign-in helper, Config keys (`APP_BASE_URL`), Tenant RLS policy, Migration naming, API conventions and errors.
- Planner decisions: an Operator email gets the same confirmation and no email. `PUT /me/password` needs the current password and revokes all the user's sessions, the current one included. `RateLimits` holds the three Bucket4j limits; WI-014 applies the per-Admin invitation limit at `POST /users`. The password-change API has no screen in the [screen inventory](../../03-design/ux.md#screen-inventory) (open point reported to the owner).

## Acceptance criteria
### AC-1: Reset request
- Given an active user of tenant A, an Operator and an unknown address
- When `POST /api/v1/password-resets` is called for each, then an 11th time from one IP within an hour
- Then all three get the identical response, only the user receives a French email with `<APP_BASE_URL>/password-reset/<token>` valid 24 h, and the 11th call gets `429 RATE_LIMITED` with `Retry-After`
- Verify: `PasswordResetRequestIT` with GreenMail (UX-03)

### AC-2: Reset completion and password change
- Given a valid reset token for a throttled user of A with two open sessions, and seeded tenant B
- When the token is used with a valid password, then reused; one older than 24 h and one with B's prefix are tried; and a signed-in user calls `PUT /me/password`
- Then the first use sets the password, clears `failed_attempts` and `throttled_until`, and revokes both sessions; the reused, expired and swapped tokens return `404` and change nothing in A or B; the change needs the current password and revokes every session of that user
- Verify: `PasswordResetIT` (T-035 swap, expiry, reuse), `PasswordChangeIT`

### AC-3: Password-step throttle
- Given an account with 4 failed passwords (user and Operator)
- When the 5th, 6th and 25th wrong passwords and then a correct one after the wait are sent
- Then the counter is shared with the code steps, attempts inside the wait get `429 RATE_LIMITED` with `Retry-After`, the 25th locks 24 h, success clears it, and an unknown email never reveals a lock
- Verify: `PasswordThrottleIT` (test clock)

### AC-4: Request limits
- Given one signed-in user, then one Admin
- When the user sends 301 API requests in a minute, and `RateLimits` is asked for a 21st invitation by the Admin within an hour
- Then the 301st gets `429 RATE_LIMITED` with `Retry-After` and the 21st invitation is refused
- Verify: `RateLimitsIT`

### AC-5: Reset screens and Flow 2 end to end
- Given local Compose with GreenMail
- When a user signs in with a code, then with a recovery code (banner shows the codes left), triggers the lock, requests a reset, follows the link and sets a new password
- Then each step shows the Flow 2 French text, the other browser session is signed out, and the lock is lifted
- Verify: `cd frontend && npm test` — `password-reset.spec.ts`; `cd e2e && npx playwright test tests/flow-02-sign-in-reset.spec.ts`

## Files / components
- `V013_1__password_reset.sql` — `password_reset` with its policy, grants.
- `rd/identity/password/` — reset request and completion, `PUT /me/password`.
- `rd/identity/session/` — `AccountThrottle` on the password step, `RateLimits` and the per-user API filter.
- `templates/mail/password-reset.html`, `password-reset.txt` — reset email.
- `frontend/src/app/public/password-reset/` — request and new-password screens.
- `e2e/tests/flow-02-sign-in-reset.spec.ts` — Flow 2.
- `backend/src/test/java/rd/identity/password/` — tests above, role and inventory entries.

## Out of scope
- Applying the invitation limit (WI-014); Operator resets (WI-009's ops command); token expiry purge (WI-044).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-02-sign-in-reset.spec.ts` — green.

## Rollback
Revert and run the `-- DOWN:` block of `V013_1`; pending reset links stop working, users can request new ones after redeploy. Under 15 minutes.
