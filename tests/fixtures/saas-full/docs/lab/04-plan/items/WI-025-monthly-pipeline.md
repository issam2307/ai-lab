---
id: WI-025
type: work-item
status: draft
version: 0.1
depends_on: [WI-022, brief, design, ux, ADR-0002]
last_updated: 2026-10-17
profile: saas
epic: EP-06
traces: [R-009, NFR-001, NFR-035]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/java/rd/pipeline/monthly/, frontend/src/app/broker/pipeline/, e2e/tests/flow-06-pipeline.spec.ts, backend/src/test/java/rd/pipeline/monthly/]
size: M
---

# WI-025: Show the monthly renewal pipeline

## Goal
A user sees 15 months of renewals with count and premium total per month, filtered by insurer, policy type and status, and opens any month's policy list.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-009.
- [design § Pipeline and at-risk](../../03-design/design.md#pipeline-and-at-risk) — monthly buckets from 3 months back to 12 ahead; "to do", "reminder sent" and "lost" from `policy` by `renewal_date`; "renewed" from `renewal_outcome` by `cycle_renewal_date`; the indexes (created by WI-021, WI-022); design target p95 ≤ 1 s at 5,000 policies (NFR-026, load test WI-047).
- [design § Resources](../../03-design/design.md#resources) — `GET /pipeline?from&to&insurer&policyType&status`, `GET /pipeline/{yyyy-mm}/policies`; [conventions](../../03-design/design.md#conventions) — money as decimal strings, paging; [roles](../../03-design/design.md#roles-and-permissions) — Admin, Member, Operator with a grant (view only).
- [ux.md Flow 6](../../03-design/ux.md#flow-6--pipeline-and-at-risk-list) step 1 — 15-month bar or table view, filters, a month opens its list; [screen inventory](../../03-design/ux.md#screen-inventory) — Pipeline states; UX-13 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria) (top-5 screen).
- [ux.md § Accessibility and content](../../03-design/ux.md#accessibility-and-content) — no information by colour alone.
- [WI-022](WI-022-renewal-status.md) — statuses and outcomes; [WI-021](WI-021-policies.md) — `GET /policies/values` for the filter options.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Item states and policy status, Client-table grant clause, TenantContext sources, API conventions and errors, Formats and language, SPA routes, E2E sign-in helper, Test registries.
- Planner decisions: the default window is the 3 months before the current month (Europe/Paris), the current month and the 11 after — 15 months. `from` and `to` are `yyyy-mm`, at most 15 months apart, else `400 VALIDATION_FAILED`. `status` takes `todo`, `reminder_sent`, `renewed`, `lost`, several allowed. Totals sum `policy.premium` (renewed: `renewal_outcome.premium`), an empty premium counting 0; months without policies return count 0. The view is HTML/CSS bars with their values as text plus a data table; no chart library. The month list shows client name, insurer, policy type, date, premium and status, sorted by date, paged, each row linking to the client. Empty text: "Aucune police sur cette période."

## Acceptance criteria
### AC-1: Monthly buckets
- Given tenant A with policies in each status across the window, renewed outcomes, and seeded tenant B with policies in the same months
- When `GET /api/v1/pipeline` is called with the default window, then with insurer, policy-type and status filters
- Then 15 months return, each with count and premium total (decimal string) from the right source; a renewed policy counts in its outcome's month; filters apply; nothing of B appears
- Verify: `PipelineIT` (cross-tenant case, registry entries)

### AC-2: Month drill-down and input checks
- Given the same data
- When `GET /pipeline/2027-03/policies` is called with and without filters, and `/pipeline` with a 16-month window or an invalid month
- Then the list matches the month's count, is paged `{items, page, size, total}` and sorted by date; the invalid inputs get `400 VALIDATION_FAILED`
- Verify: `PipelineIT`

### AC-3: Access rules
- Given an Admin, a Member, an Operator without and with a grant, and an anonymous caller
- When each calls both endpoints
- Then Admin, Member and the Operator with a grant get `200`, the Operator without a grant `403`, anonymous `401`
- Verify: `RoleMatrixTest` rows; `EndpointInventoryTest` entries

### AC-4: Pipeline screen and Flow 6 (pipeline)
- Given a user signed in through the helper, with policies created through the API
- When they open the pipeline, filter, switch to the table, open a month and follow a row to its client; and open it for a tenant with no policy
- Then 15 French month labels show count and `1 234,56 €` totals, each bar carries its values as text, skeleton rows show while loading, "Aucune police sur cette période." shows when empty; axe finds no violation and every control works by keyboard (UX-13)
- Verify: `cd frontend && npm test` — `pipeline.spec.ts`; `cd e2e && npx playwright test tests/flow-06-pipeline.spec.ts`

## Files / components
- `rd/pipeline/monthly/` — pipeline queries and controller.
- `frontend/src/app/broker/pipeline/` — pipeline view and month list.
- `e2e/tests/flow-06-pipeline.spec.ts` — Flow 6, pipeline part.
- `backend/src/test/java/rd/pipeline/monthly/` — tests above, registry entries, role rows.

## Out of scope
- The at-risk list (WI-026); the NFR-026 load test (WI-047); the Operator's support-session banner (WI-040).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-06-pipeline.spec.ts` — green.

## Rollback
Revert the commit; read-only queries, no schema or data change. Under 10 minutes.
