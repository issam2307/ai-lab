---
id: WI-018
type: work-item
status: draft
version: 0.1
depends_on: [WI-012, design, ux, nfr, ADR-0002, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-04
traces: [NFR-010, NFR-018, NFR-020, NFR-007, R-022]
kind: new
execution: todo
risk_flags: [intent-gap]
files: [backend/src/main/java/rd/settings/dpa/, frontend/src/app/shared/dpa/, frontend/src/app/public/invitation/, frontend/src/app/public/sign-in/, frontend/src/app/public/legal/, frontend/src/app/shared/layout/, e2e/tests/flow-01-first-sign-in.spec.ts, backend/src/test/java/rd/settings/dpa/]
size: M
---

# WI-018: Add DPA acceptance, the DPA guard and the public legal pages

## Goal
The first Admin accepts the DPA on behalf of the brokerage (recorded and audit-logged), one guard refuses client data entry until then, and the privacy notice with its cookie list, the sub-processor list, the terms of sale and the DPA text are public pages.

## Context
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-010 (DPA before any client data; sub-processor list published), NFR-018 (strictly necessary cookies, listed in the privacy notice), NFR-020 (terms of sale on a durable medium).
- [design § Book](../../03-design/design.md#book) — client and policy creation and import refused with `DPA_REQUIRED` until accepted.
- [design § Entities](../../03-design/design.md#entities) — `tenant.dpa_version`, `dpa_accepted_at`, `dpa_accepted_by`.
- [design § Resources](../../03-design/design.md#resources) — `GET /dpa`, `POST /dpa/acceptance` (Admin only); [public endpoints](../../03-design/design.md#public-endpoints) — legal pages, no session.
- [design § Integrations](../../03-design/design.md#integrations) — sub-processors receiving client data: Scaleway, Brevo, Sentry, OVHcloud.
- [design § Legal review items (C-03)](../../03-design/design.md#legal-review-items-c-03) — the DPA and sub-processor list come from the first legal engagement.
- [ux.md Flow 1](../../03-design/ux.md#flow-1--first-sign-in-and-mfa-enrolment) — step 5 (version, link to the full text, "J'accepte au nom du cabinet"), empty-state text; UX-02 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-039 (legal pages carry no tenant data).
- [backlog § Shared contracts](../backlog.md#shared-contracts) — DPA guard (defined here), `tenant` table, Audit writers, SPA routes, Formats and language, Test registries.
- Planner decisions: the current DPA version is a code constant bumped with its text. `GET /dpa` returns the version, the text link and the acceptance (date, Admin) if any; `shared/dpa/` holds the DPA panel and a status service that clients, import and home (WI-020, WI-023, WI-026) read. An Admin of a tenant without an accepted DPA sees the panel after sign-in too. The legal pages are SPA routes in `public/legal/` whose texts live in that folder; the footer links to them.
- Legal texts: [NEEDS CLARIFICATION: who supplies the signed-off texts of the DPA, privacy notice (with cookie list), sub-processor list and terms of sale, and by when? The executor must not write legal text; design § Legal review items lists only the DPA and sub-processor list in the first engagement.]

## Acceptance criteria
### AC-1: DPA acceptance
- Given tenant A without an accepted DPA and seeded tenant B
- When a Member, then an Admin of A calls `POST /api/v1/dpa/acceptance`, then `GET /dpa`
- Then the Member gets `403`; the Admin's call records version, time and Admin on A only, with an audit event in A; `GET /dpa` returns them
- Verify: `DpaAcceptanceIT` (cross-tenant case, audit row); `RoleMatrixTest` rows

### AC-2: DPA guard
- Given tenant A without a DPA, tenant B with one, and a test-only caller of `DpaGuard`
- When the guard runs under A, then under B
- Then A gets `409 DPA_REQUIRED`, B passes
- Verify: `DpaGuardIT`

### AC-3: DPA step after the codes and after sign-in
- Given a first Admin finishing the invitation flow, and an Admin of a tenant without a DPA signing in
- When the recovery-codes step completes, and sign-in completes
- Then the DPA panel shows the version, the text link and "J'accepte au nom du cabinet"; acceptance leads home; a Member is not shown the panel
- Verify: `cd frontend && npm test` — `dpa-panel.spec.ts`, `invitation.spec.ts`, `sign-in.spec.ts`

### AC-4: Public legal pages
- Given a signed-out browser
- When the privacy, sub-processor, terms-of-sale and DPA pages open from the footer
- Then each loads without a session, sets no cookie besides `XSRF-TOKEN`, makes no third-party request, and the privacy notice lists exactly the cookies the app sets
- Verify: `cd e2e && npx playwright test tests/flow-01-first-sign-in.spec.ts` (legal-pages case, cookie check)

### AC-5: Flow 1 with the DPA step
- Given local Compose
- When a first Admin completes Flow 1
- Then the DPA step follows the codes, acceptance reaches home, and the acceptance appears in the tenant's audit log (UX-02, DPA part)
- Verify: `cd e2e && npx playwright test tests/flow-01-first-sign-in.spec.ts`

## Files / components
- `rd/settings/dpa/` — DPA controller, acceptance service, `DpaGuard`.
- `frontend/src/app/shared/dpa/` — DPA panel and status service.
- `frontend/src/app/public/invitation/`, `frontend/src/app/public/sign-in/` — DPA step.
- `frontend/src/app/public/legal/` — legal pages and texts.
- `frontend/src/app/shared/layout/` — footer links.
- `e2e/tests/flow-01-first-sign-in.spec.ts` — DPA step and legal pages.
- `backend/src/test/java/rd/settings/dpa/` — tests above.

## Out of scope
- Home empty state and disabled controls (WI-020, WI-023, WI-026 use `shared/dpa/`); the processor and controller records (NFR-011, documents); new DPA versions and re-acceptance.

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-01-first-sign-in.spec.ts` — green.

## Rollback
Revert the commit; no schema change (the `tenant` fields exist since WI-005). Recorded acceptances stay valid. Under 10 minutes.
