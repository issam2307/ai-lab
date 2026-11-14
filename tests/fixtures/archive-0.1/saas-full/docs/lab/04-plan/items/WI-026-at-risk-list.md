---
id: WI-026
type: work-item
status: draft
version: 0.1
depends_on: [WI-022, brief, design, ux, ADR-0002]
last_updated: 2026-10-17
profile: saas
epic: EP-06
traces: [R-010, NFR-001, NFR-035]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/java/rd/pipeline/atrisk/, frontend/src/app/broker/home/, e2e/tests/flow-06-at-risk.spec.ts, backend/src/test/java/rd/pipeline/atrisk/]
size: M
---

# WI-026: Show the at-risk list on the home screen

## Goal
The home screen ("À surveiller") lists the "to do" policies within the lead time or already passed, tagged when the client cannot be emailed, and the "reminder sent" policies due within 15 days or passed, sorted by renewal date, with "Renouvelée" and "Perdue" on each row.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-010 (first two kinds of policy; the third, "envoi incertain", is WI-034).
- [design § Pipeline and at-risk](../../03-design/design.md#pipeline-and-at-risk) — groups (a) and (b), the "client non joignable" tag (email missing, bounced, complained or objected), passed dates stay until an outcome is recorded (Q-065), sorted by renewal date so the Operator reads M-01 at its top; design target p95 ≤ 1 s at 5,000 policies (load test WI-047).
- [design § Renewal status and outcomes](../../03-design/design.md#renewal-status-and-outcomes) — M-01 definition.
- [design § Entities](../../03-design/design.md#entities) — `client.email_status`, `client.objected_at`, `tenant.lead_time_days`.
- [design § Resources](../../03-design/design.md#resources) — `GET /at-risk`; [roles](../../03-design/design.md#roles-and-permissions) — Admin, Member, Operator with a grant (view only).
- [ux.md Flow 6](../../03-design/ux.md#flow-6--pipeline-and-at-risk-list) step 2 — "À faire dans le délai de relance", "Client non joignable", "Rappel envoyé, échéance proche ou dépassée", row actions, empty and loading states; UX-09 (first half) and UX-13 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria); [Flow 1](../../03-design/ux.md#flow-1--first-sign-in-and-mfa-enrolment) — DPA empty state on home.
- [WI-022](WI-022-renewal-status.md) — status API and the `shared/renewal-status/` dialog; [WI-018](WI-018-dpa-acceptance-legal-pages.md) — `shared/dpa/` status service; [WI-017](WI-017-brokerage-settings.md) — lead time setting.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Email status, Item states and policy status, Client-table grant clause, API conventions and errors, Formats and language, SPA routes, E2E sign-in helper, Test registries.
- Planner decisions: one list sorted by renewal date, oldest first; each row carries its group and tags. "Today" is the Europe/Paris date. `GET /at-risk` is paged (default size 50). Row fields: policy and client IDs, client name, insurer, policy type, renewal date, status, group, tags. Recording an outcome from a row reloads the list. While the tenant's DPA is not accepted, home shows the Flow 1 message instead of the empty state.

## Acceptance criteria
### AC-1: Groups and tags
- Given tenant A with lead time 90 days and policies: "to do" in 10 days (email `ok`), "to do" passed 20 days ago, "to do" in 120 days, four "to do" in 30 days whose clients are missing, bounced, complained and objected, "reminder sent" in 10 days, "reminder sent" passed, "reminder sent" in 40 days, "lost" passed; seeded tenant B with listed policies
- When `GET /api/v1/at-risk` is called
- Then the list holds the two "to do" rows within the lead time and the four tagged "client non joignable" (group a), the two "reminder sent" rows due within 15 days or passed (group b), none of the others, oldest date first, and no row of B
- Verify: `AtRiskIT` (cross-tenant case, registry entries), `AtRiskRulesTest`

### AC-2: Lead time and outcomes
- Given the same tenant
- When the lead time is set to 30 days, then one listed policy is marked renewed (next date beyond the lead time) and another lost
- Then the list follows the new lead time, and both marked policies leave it
- Verify: `AtRiskIT`

### AC-3: Access rules
- Given an Admin, a Member, an Operator without and with a grant, and an anonymous caller
- When each calls `GET /at-risk`
- Then Admin, Member and the Operator with a grant get `200`, the Operator without a grant `403`, anonymous `401`
- Verify: `RoleMatrixTest` rows; `EndpointInventoryTest` entries

### AC-4: Home screen and Flow 6 (at-risk), UX-09 first half
- Given a user signed in through the helper, with policies created through the API
- When home loads with rows, with none, while loading, and for an Admin before DPA acceptance; and a row is marked "Renouvelée", another "Perdue"
- Then group labels and the "Client non joignable" tag show as text with dates `jj/mm/aaaa`; "Rien à surveiller pour le moment." when empty; skeleton rows while loading; the Flow 1 DPA message before acceptance; each outcome removes its row; axe finds no violation and every action works by keyboard (UX-13)
- Verify: `cd frontend && npm test` — `home.spec.ts`; `cd e2e && npx playwright test tests/flow-06-at-risk.spec.ts`

## Files / components
- `rd/pipeline/atrisk/` — at-risk query and controller.
- `frontend/src/app/broker/home/` — "À surveiller" screen.
- `e2e/tests/flow-06-at-risk.spec.ts` — Flow 6, at-risk part.
- `backend/src/test/java/rd/pipeline/atrisk/` — tests above, registry entries, role rows.

## Out of scope
- Group (c) and the "Envoi incertain" tag (WI-034); the NFR-026 load test (WI-047); the Operator's support-session banner (WI-040).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-06-at-risk.spec.ts` — green.

## Rollback
Revert the commit; read-only query, no schema or data change. Under 10 minutes.
