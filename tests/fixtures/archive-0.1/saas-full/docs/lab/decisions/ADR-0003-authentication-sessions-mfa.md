---
id: ADR-0003
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0003: Own accounts with server-side sessions, Argon2id passwords and TOTP second factor

## Context
Every broker user and Operator signs in with email, password and a mandatory second factor (R-003, C-11, NFR-002). Passwords follow CNIL 2022-100 (NFR-003), abuse limits apply (NFR-004), and sessions are revoked within 1 minute of a password change, MFA reset or user removal (NFR-005). SSO is excluded (C-11). MFA friction must stay low (RISK-009). The owner chose TOTP with recovery codes (Q-054).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Spring Security form login, server sessions in PostgreSQL (Spring Session JDBC), Argon2id, TOTP + 10 recovery codes | Revocation is a row delete. Same-origin cookie, no token handling in Angular. No per-message cost. | Users need an authenticator app (RISK-009) | €0. Reversible: the factor can be added to later. |
| B. Stateless JWT access and refresh tokens | No session store | Revocation within 1 minute needs a deny-list, which recreates server state. Token storage in the browser. | €0. Weaker on NFR-005. |
| C. External identity provider (Keycloak, Auth0) | Ready-made MFA screens | One more service to run, or a non-EU or paid processor. Out of the spirit of C-11. | Cost and ops time. Hard to reverse. |

## Decision
**Option A** (MFA method: owner, Q-054). The deciding reason: server sessions make the NFR-005 revocation rules trivial and add no service or cost. Sole-Admin recovery by Operator MFA reset after a call-back to the brokerage's recorded phone: owner decision Q-061, 2026-10-17.

## Consequences
- Password hashing uses Argon2id with Spring Security's current defaults (16-byte salt, which meets ≥ 128 bits). A bundled common-password list is checked at set and reset. Length is 12–64 or more, and paste is allowed (NFR-003).
- TOTP follows RFC 6238: 30-second step, 6 digits, ±1 step tolerance, and replay is refused by storing the last accepted step. The secret is encrypted with AES-GCM using an application key from the environment. Ten single-use recovery codes are stored as hashes and can be regenerated after re-authentication (NFR-002).
- Until MFA is enrolled, a session holds only the authority `MFA_ENROLMENT`, and every data endpoint requires `MFA_VERIFIED` (NFR-002 test).
- Sessions: 2 h idle timeout, 12 h absolute limit checked in a filter, cookie `HttpOnly; Secure; SameSite=Lax`. Revocation deletes the user's sessions through `FindByIndexNameSessionRepository` (NFR-005). CSRF uses Spring's cookie token, which Angular's `HttpClient` sends back natively. A strict Content-Security-Policy (`default-src 'self'`, no inline script, `frame-ancestors 'none'`) and Angular's default output escaping limit XSS, which would otherwise act with the session.
- Throttling: failed-attempt counters live on the account row, so they survive restarts and are shared by all instances (5 failures → ≥ 1 min wait, ≤ 25 per 24 h). A completed password reset clears the counter, because it proves control of the mailbox; this keeps an attacker from locking a user out for 24 h (T-042). Per-IP and per-user limits use in-memory Bucket4j (NFR-004): per instance, so during a two-container swap they are at most doubled for about a minute; if a second instance is added (NFR-034, deferred to the self-serve CR) the store moves to Bucket4j's PostgreSQL backend. Sign-in and reset responses are identical whether or not the account exists. The pre-tenant email lookup is ADR-0002's `auth_lookup`.
- Email addresses are unique across tenants. Inviting an address registered in another tenant returns the same `EMAIL_ALREADY_USED` as a duplicate in the same tenant, so an Admin can learn that the address has an account somewhere, nothing more (no tenant name). Residual accepted in this ADR, limited by a per-Admin limit of 20 invitations per hour and audit-logged attempts (NFR-007, T-041).
- Operators are a separate `operator_user` table with no `tenant_id`, with their recovery codes in `operator_recovery_code` (app users' `recovery_code` is tenant-scoped, ADR-0002). They share the same login, MFA and session machinery. Their sessions carry `app.scope=operator` (ADR-0002). There is no public password or MFA reset for Operators: the owner resets an Operator from the `ops` container with a one-off command, logged per NFR-039.
- An Admin resets a Member's MFA (audit-logged, NFR-002). When a tenant's only Admin loses both phone and recovery codes, an Operator resets that Admin's MFA after an out-of-band check (a call-back to the brokerage's phone number recorded in settings). The reset is audit-logged and visible to the tenant's Admins (NFR-038). Owner decision Q-061, 2026-10-17.
- RISK-009 is watched at pilot onboarding. Recovery codes are shown once, with a download, before the first data page.
