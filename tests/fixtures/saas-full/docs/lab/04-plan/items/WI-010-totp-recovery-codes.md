---
id: WI-010
type: work-item
status: draft
version: 0.1
depends_on: [WI-008, WI-009, design, ux, ADR-0002, ADR-0003, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-02
traces: [R-003, NFR-002, NFR-004, NFR-007]
kind: new
execution: todo
risk_flags: [personal-data, intent-gap]
files: [backend/src/main/resources/db/migration/V010_1__recovery_code.sql, backend/src/main/java/rd/identity/mfa/, backend/src/main/java/rd/identity/session/, frontend/src/app/shared/mfa/, frontend/package.json, backend/src/test/java/rd/identity/mfa/]
size: M
---

# WI-010: Add the TOTP second factor, recovery codes and the account throttle on code steps

## Goal
Users and Operators enrol a replay-protected TOTP factor with ten single-use recovery codes, complete sign-in with a code, reach no data before `MFA_VERIFIED`, and repeated wrong codes slow the account down.

## Context
- [ADR-0003 Consequences](../../decisions/ADR-0003-authentication-sessions-mfa.md#consequences) — RFC 6238 (30 s, 6 digits, ±1 step, last accepted step stored), AES-GCM secret with an application key, ten hashed single-use codes regenerated after re-authentication, counters on the account row (5 failures → ≥ 1 min wait, ≤ 25 per 24 h).
- [design § Secrets and keys](../../03-design/design.md#secrets-and-keys) — `TOTP_ENCRYPTION_KEY`, key ID stored with the ciphertext; use WI-008's `KeyRing`.
- [design § Entities](../../03-design/design.md#entities) — `app_user` TOTP and counter fields, `recovery_code` (tenant-admin table, plain policy), `operator_recovery_code` (WI-009).
- [design § Resources](../../03-design/design.md#resources) — `POST /session/mfa`, `POST /me/mfa/enrolment`, `POST /me/mfa/enrolment/confirm`, `POST /me/recovery-codes`.
- [design § Audit](../../03-design/design.md#audit) — sign-in and failed MFA are recorded; Operator ones go to `operator_audit_event`.
- [ux.md Flow 1](../../03-design/ux.md#flow-1--first-sign-in-and-mfa-enrolment) — enrolment screen (one-line explanation, QR and manual key, 6-digit field, "Code incorrect. Vérifiez l'heure de votre téléphone.") and recovery-codes screen (10 codes, "Télécharger", "J'ai conservé mes codes"); UX-01 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-001, T-002.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Audit writers, Config keys, Tenant RLS policy, Migration naming, Test registries, Free-period start (WI-012 consumes the event below).
- Planner decisions: confirm publishes `MfaEnrolled(userId, tenantId)` inside its transaction (WI-012 listens to it). Wrong code → `400 VALIDATION_FAILED` with a field error on `code`; throttled → `429 RATE_LIMITED` with `Retry-After`. Counter rule: `failed_attempts` counts failures since the last success or completed reset; from the 5th failure each one sets `throttled_until` to now + 1 min, every 25th to now + 24 h; WI-013 applies the same `AccountThrottle` to the password step. Codes are 10 characters from an unambiguous alphabet, hashed with the password encoder. The QR code is drawn in the browser from the `otpauth` URI by a library added to `frontend/package.json`.
- UX-01 gate: [NEEDS CLARIFICATION: UX-01 says no API returns tenant data until the TOTP code is confirmed and the recovery-codes box is ticked, but the API has no acknowledgement call. Is the SPA guard enough for the tick (confirm grants `MFA_VERIFIED`), or must `confirm` take a second acknowledgement call before `MFA_VERIFIED`?]

## Acceptance criteria
### AC-1: TOTP verification and secret storage
- Given an enrolled secret and the RFC 6238 test vectors
- When codes for the current step, ±1 step, ±2 steps, and the same step twice are checked
- Then current and ±1 pass, ±2 fails, the replayed step fails; the stored secret is AES-GCM ciphertext with its key ID, never logged
- Verify: `TotpServiceTest`, `TotpSecretStorageIT`

### AC-2: Enrolment
- Given a session holding `MFA_ENROLMENT`
- When `POST /me/mfa/enrolment` then `/confirm` with a wrong code, then the right one
- Then enrolment returns the manual key and `otpauth` URI; the wrong code is refused; the right one sets `mfa_enrolled_at`, returns ten codes once (only hashes stored), upgrades the session to `MFA_VERIFIED` and publishes `MfaEnrolled`; before that a data endpoint answered `403 MFA_ENROLMENT_REQUIRED`
- Verify: `MfaEnrolmentIT`

### AC-3: Second step, recovery codes and audit
- Given an enrolled user of tenant A, an enrolled Operator and seeded tenant B
- When `POST /session/mfa` receives a TOTP code, a recovery code, the same recovery code again, and a wrong code; then `POST /me/recovery-codes` with and without the current password
- Then valid codes grant `MFA_VERIFIED`, set `last_sign_in_at` and write a sign-in event (A's `audit_event` / `operator_audit_event`); the reused and wrong codes fail with a failed-MFA event; the response gives the codes left; regeneration needs the password and voids old codes; A's codes are invisible under B
- Verify: `MfaSignInIT`, `RecoveryCodeIT` (cross-tenant case)

### AC-4: Throttle on code steps
- Given an account with 4 failed codes
- When the 5th, 6th and 25th wrong codes are sent, then a right code after the wait
- Then after the 5th each attempt inside the wait gets `429 RATE_LIMITED` with `Retry-After`, the 25th locks for 24 h, and a success clears the counter
- Verify: `AccountThrottleIT` (test clock)

### AC-5: Enrolment and recovery-code components
- Given the shared components
- When rendered with an `otpauth` URI and ten codes
- Then they show the French texts of Flow 1, a canvas QR code and the manual key, a labelled 6-digit field, the codes with "Télécharger" (text file) and continue enabled only once "J'ai conservé mes codes" is ticked
- Verify: `cd frontend && npm test` — `mfa-enrolment.spec.ts`, `recovery-codes.spec.ts`

## Files / components
- `V010_1__recovery_code.sql` — `recovery_code` with its policy, grants.
- `rd/identity/mfa/` — `TotpService`, enrolment controller and service, `RecoveryCodes`.
- `rd/identity/session/` — `POST /session/mfa`, `AccountThrottle`.
- `frontend/src/app/shared/mfa/` — enrolment and recovery-code components (used by WI-012, WI-015); `frontend/package.json` — QR library.
- `backend/src/test/java/rd/identity/mfa/` — tests above, role rows.

## Out of scope
- Sign-in and invitation screens (WI-012); free-period start (WI-012); MFA resets (WI-015); throttle on the password step and reset clearing (WI-013).

## Verification
1. `cd backend && ./mvnw verify` — the tests above, `SchemaTest`, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test` — component tests green.

## Rollback
Revert and run the `-- DOWN:` block of `V010_1`; only test and staging accounts exist (they re-enrol). Under 15 minutes.
