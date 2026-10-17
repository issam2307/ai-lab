---
id: WI-017
type: work-item
status: draft
version: 0.1
depends_on: [WI-012, brief, design, ux, ADR-0005, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-04
traces: [R-016, NFR-007, NFR-006, NFR-019]
kind: new
execution: todo
risk_flags: [personal-data, intent-gap]
files: [backend/src/main/java/rd/settings/brokerage/, frontend/src/app/broker/settings/, e2e/tests/flow-08-settings.spec.ts, backend/src/test/java/rd/settings/brokerage/]
size: S
---

# WI-017: Let an Admin set the brokerage settings

## Goal
An Admin sets the brokerage name, reply-to address, signature fields (postal address, phone, ORIAS number) and reminder lead time, with inline validation, a signature preview and an audit event per change.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-016: these fields only, no free text, one lead time per brokerage, default 90 days.
- [design § Entities](../../03-design/design.md#entities) — `tenant` fields `name`, `reply_to`, postal address, `phone`, `orias_number`, `lead_time_days`.
- [design § Resources](../../03-design/design.md#resources) — `GET/PUT /settings`; [roles](../../03-design/design.md#roles-and-permissions) — Admin only.
- [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — the name becomes the display name "<cabinet> via RenewalDesk" and the reply-to the `Reply-To` header: CR/LF refused.
- [design § Audit](../../03-design/design.md#audit) — settings changes are recorded; meta holds no field values.
- [ux.md Flow 8](../../03-design/ux.md#flow-8--brokerage-settings) — fields, signature preview, ORIAS 8 digits, "Prend effet à la prochaine préparation des rappels".
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-018, T-025 (reply-to not verified, accepted).
- [backlog § Shared contracts](../backlog.md#shared-contracts) — `tenant` table, Audit writers, API conventions and errors, Formats and language, E2E sign-in helper, Test registries.
- Planner decisions: the reply-to gets a syntax check here (the MX check and Email status belong to clients, WI-020). Phone accepts digits, spaces, `+` and `.` only (no free text). The audit meta lists the changed field names. The preview shows the signature block from the current form values, not the reminder wording (WI-028).
- Lead time: [NEEDS CLARIFICATION: what range of `lead_time_days` is allowed? The brief and design give only the default of 90 days.]

## Acceptance criteria
### AC-1: Read and save settings
- Given an Admin of tenant A and seeded tenant B
- When `GET /api/v1/settings` then `PUT` with valid values
- Then A's values are returned and saved, B's row is unchanged, and one audit event in A lists the changed field names without values
- Verify: `SettingsIT` (cross-tenant case, audit row)

### AC-2: Validation
- Given `PUT /settings` bodies with a 7-digit ORIAS number, an invalid reply-to, a CR/LF in the name and in the reply-to, letters in the phone, and a lead time outside the allowed range
- When each is sent
- Then each gets `400 VALIDATION_FAILED` with a field error on that field and nothing is saved
- Verify: `SettingsValidationTest`, `SettingsIT`

### AC-3: Access rules
- Given a Member, an Operator without and with a grant, and an anonymous caller
- When each calls `GET` and `PUT /settings`
- Then only the Admin succeeds
- Verify: `RoleMatrixTest` rows; `EndpointInventoryTest` entries

### AC-4: Settings screen and Flow 8 end to end
- Given an Admin signed in through the helper
- When they edit each field, enter an invalid ORIAS number and change the lead time
- Then errors show inline in French, the signature preview follows the inputs, the lead-time notice appears, and the saved values are shown after reload
- Verify: `cd frontend && npm test` — `settings.spec.ts`; `cd e2e && npx playwright test tests/flow-08-settings.spec.ts`

## Files / components
- `rd/settings/brokerage/` — settings controller, service, validation.
- `frontend/src/app/broker/settings/` — settings screen with preview.
- `e2e/tests/flow-08-settings.spec.ts` — Flow 8.
- `backend/src/test/java/rd/settings/brokerage/` — tests above.

## Out of scope
- DPA acceptance (WI-018); the reminder template using these fields (WI-028); read-only refusals (WI-039).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-08-settings.spec.ts` — green.

## Rollback
Revert the commit; no schema change, saved values stay valid. Under 10 minutes.
