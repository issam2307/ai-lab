---
id: WI-012
type: work-item
status: draft
version: 0.1
depends_on: [WI-011, design, ux, ADR-0002, ADR-0003, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-02
traces: [R-002, R-003, R-022, NFR-001, NFR-002]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/resources/db/migration/V012_1__auth_lookup.sql, backend/src/main/java/rd/identity/invitation/, backend/src/main/java/rd/identity/session/, frontend/src/app/public/sign-in/, frontend/src/app/public/invitation/, e2e/support/session.ts, e2e/tests/flow-01-first-sign-in.spec.ts, backend/src/test/java/rd/identity/invitation/]
size: M
---

# WI-012: Accept invitations, sign broker users in, and start the free period

## Goal
An invited user sets a password, enrols TOTP and keeps recovery codes; broker users sign in through `auth_lookup`; the first Admin's first TOTP code starts the 14-day free period; Flow 1 is covered end to end.

## Context
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — `auth_lookup(email)` row (SECURITY DEFINER owned by `rd_owner`, pinned `search_path`, EXECUTE for `rd_app` only, exact match, returns `(user_id, tenant_id)` only) and the invitation row (prefix swap → `404`).
- [design § Identity and access](../../03-design/design.md#identity-and-access) — acceptance sets the password, enrols TOTP, shows the codes; the free-period trigger.
- [design § Account states](../../03-design/design.md#account-states) — `PENDING → FREE_PERIOD` at the first Admin's sign-in.
- [ux.md Flow 1](../../03-design/ux.md#flow-1--first-sign-in-and-mfa-enrolment) — steps, password rules shown live, error texts; UX-01 and UX-02 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [ux.md Flow 2](../../03-design/ux.md#flow-2--sign-in-recovery-and-password-reset) — sign-in steps, "Utiliser un code de secours", codes-left banner with "Régénérer", "Trop de tentatives. Réessayez dans N minute(s).", "Votre session a expiré" then back to the page.
- [ux.md Flow 13](../../03-design/ux.md#flow-13--operator-creates-a-brokerage) — covered by this item's E2E (WI-011 built the screens).
- [WI-010](WI-010-totp-recovery-codes.md) — reuse `shared/mfa/` components, `POST /session/mfa`, the `MfaEnrolled` event; [WI-011](WI-011-operator-creates-tenant.md) — `InvitationService`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-005, T-033, T-034.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Free-period start and E2E sign-in helper (both defined here), Schema-test lists (`auth_lookup` is already allow-listed), Tenant-bound token, Audit writers, TenantContext sources, SPA routes, Formats and language.
- Planner decisions: `POST /session` checks `operator_user` first, then `auth_lookup`; only `active` users sign in. Accepting sets the user `active`, marks the invitation used and opens a `MFA_ENROLMENT` session. After sign-in, broker users land on `/app`, Operators on `/operator`. The helper creates what it needs through the API: an Operator through `ops/operator-account.sh` (WI-009) in global setup, tenants and users through invitation and acceptance with the token read from GreenMail's API, TOTP codes computed from the enrolment key it keeps.

## Acceptance criteria
### AC-1: `auth_lookup` and broker sign-in
- Given users in tenants A and B
- When `auth_lookup` is called with an exact address and with `%`, `_`, case and whitespace variants, and a user of A signs in
- Then only the exact address returns its `(user_id, tenant_id)`, variants return nothing extra, and the sign-in reads `app_user` under A only; an unknown or `invited` address gets WI-009's identical `401`
- Verify: `AuthLookupIT` (T-033), `BrokerSignInIT`; `SchemaTest` green

### AC-2: Invitation acceptance
- Given a pending invitation of tenant A
- When `GET` then `POST /api/v1/invitations/{token}` with a valid password; and with B's prefix, an expired and a used token
- Then `GET` shows the brokerage name and email; `POST` applies the password policy, activates the user in A only, uses the invitation and opens an enrolment session; the others return `404`
- Verify: `InvitationAcceptanceIT` (swap, expired, reused)

### AC-3: Free-period start
- Given tenant A in `PENDING` with its first Admin enrolling, then a second Admin enrolling, then the first Admin re-enrolling after a reset
- When each `MfaEnrolled` event fires
- Then only the first sets `free_period_started_at`, `free_period_ends_at` +14 days and `FREE_PERIOD`, with one audit event; the others change nothing
- Verify: `FreePeriodStartIT`

### AC-4: Sign-in and invitation screens
- Given the public area
- When sign-in (email and password, code, recovery code), the codes-left banner, a `429`, an expired session, and the invitation steps (password, enrolment, codes) run
- Then each shows the Flow 1 and Flow 2 French texts, and an expired session returns to the page after sign-in
- Verify: `cd frontend && npm test` — `sign-in.spec.ts`, `invitation.spec.ts`

### AC-5: Flow 1 end to end
- Given local Compose with GreenMail
- When the Operator creates a tenant and invites through the UI, the Admin accepts, calls a data endpoint before confirming TOTP, enrols, ticks the codes, signs out and signs in with a code
- Then the early call is refused (UX-01), home is reached, and the Operator list shows "Période gratuite — fin le <date>" (UX-02, free-period part)
- Verify: `cd e2e && npx playwright test tests/flow-01-first-sign-in.spec.ts`

## Files / components
- `V012_1__auth_lookup.sql` — the function, its owner, `search_path`, EXECUTE grant.
- `rd/identity/invitation/` — invitation endpoints, `MfaEnrolled` listener for the free period.
- `rd/identity/session/` — broker-user lookup in `POST /session`.
- `frontend/src/app/public/sign-in/`, `frontend/src/app/public/invitation/` — screens.
- `e2e/support/session.ts` — helper; `e2e/tests/flow-01-first-sign-in.spec.ts` — Flow 1 and 13.
- `backend/src/test/java/rd/identity/invitation/` — tests above, role and inventory entries.

## Out of scope
- DPA step (WI-018); password reset and the password-step throttle (WI-013); Admin-change email on activation (WI-014).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-01-first-sign-in.spec.ts` — green.

## Rollback
Revert and run the `-- DOWN:` block of `V012_1` (drops `auth_lookup`); only staging accounts exist. Under 15 minutes.
