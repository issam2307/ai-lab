---
id: WI-034
type: work-item
status: draft
version: 0.1
depends_on: [WI-026, WI-033, brief, nfr, design, ux, ADR-0004]
last_updated: 2026-10-17
profile: saas
epic: EP-08
traces: [R-010, NFR-027, NFR-001]
kind: new
execution: todo
risk_flags: []
files: [backend/src/main/java/rd/reminders/uncertain/, backend/src/main/java/rd/pipeline/atrisk/, backend/src/main/java/rd/book/policy/, frontend/src/app/shared/renewal-status/, frontend/src/app/broker/home/, backend/src/test/java/rd/reminders/uncertain/]
size: S
---

# WI-034: Flag sends still unknown after 24 h as "envoi incertain"

## Goal
An item still `UNKNOWN` 24 h after its send gets `uncertain_since`, its policy is listed at risk with the "Envoi incertain" tag whatever its date or status until an outcome is recorded, and the status dialog warns that no reminder will be proposed again for that renewal.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-010, third kind of policy.
- [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — no event after 24 h: the item stays `UNKNOWN`, counted, and gets `uncertain_since`; the tag follows the item, not the policy status; the status dialog says so.
- [design § Pipeline and at-risk](../../03-design/design.md#pipeline-and-at-risk) — group (c): whatever the date and status, policies whose current-cycle item is `UNKNOWN` with `uncertain_since`, until an outcome is recorded.
- [design § Background jobs](../../03-design/design.md#background-jobs) — `unknown-resolver` hourly.
- [ux.md Flow 6](../../03-design/ux.md#flow-6--pipeline-and-at-risk-list) — tag "Envoi incertain — vérifiez auprès du client"; [Flow 4](../../03-design/ux.md#flow-4--manage-clients-and-policies) step 3 — "Envoi incertain : aucun rappel ne sera reproposé pour cette échéance"; UX-09 (second half) in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [WI-026](WI-026-at-risk-list.md) — at-risk query, rows with `group` and `tags`; [WI-022](WI-022-renewal-status.md) — `shared/renewal-status/` dialog, `renewal_outcome`; [WI-033](WI-033-send-worker.md) — `UNKNOWN`, `sent_at`; [WI-008](WI-008-journal-jobs-storage.md) — `TenantJobRunner`.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Send timestamps (`sent_at` read here), Item states and policy status, Background jobs, Reminder tables, Client-table grant clause, Formats and language, Test registries.
- Planner decisions: the resolver sets `uncertain_since = now` on `UNKNOWN` items with `sent_at <= now − 24 h` and no `uncertain_since`, per tenant. "Current cycle" means `item.cycle_renewal_date = policy.renewal_date` and no `renewal_outcome` for that policy and cycle; an item leaving `UNKNOWN` (WI-035 events, WI-037) leaves the group. A policy appears once: when it matches (c) its row has `group = c` and the tag `ENVOI_INCERTAIN`, whatever else matches. Policy responses gain `uncertainSend` (true when (c) applies), which the dialog reads.

## Acceptance criteria
### AC-1: Resolver
- Given `UNKNOWN` items of tenant A sent 23 h and 25 h ago, a `SENT` item 30 h ago, and a test clock
- When `unknown-resolver` runs twice
- Then only the 25 h item gets `uncertain_since`, the second run changes nothing, and no other tenant is touched
- Verify: `UnknownResolverIT`

### AC-2: At-risk group (c)
- Given uncertain items of A on: a "reminder sent" policy due in 60 days, a policy set back to "to do" by hand, a policy then marked renewed, a policy marked lost; and seeded tenant B with an uncertain item
- When `GET /api/v1/at-risk` is called by a user of A
- Then the first two are listed with group `c` and the "envoi incertain" tag; the renewed and lost ones are not; no row of B appears
- Verify: `AtRiskUncertainIT` (cross-tenant case)

### AC-3: Status dialog notice and tag text
- Given a policy with `uncertainSend` true, and one without
- When the user picks "À faire" in the status dialog for each, and the home row renders
- Then only the first shows "Envoi incertain : aucun rappel ne sera reproposé pour cette échéance" and keeps its row; the row shows "Envoi incertain — vérifiez auprès du client" as text
- Verify: `cd frontend && npm test` — `renewal-status-dialog.spec.ts`, `home.spec.ts`

### AC-4: UX-09 second half on local Compose
- Given local Compose with an item set `UNKNOWN` and `sent_at` 25 h ago through the owner's database account
- When the resolver runs and the user opens "À surveiller", sets the policy to "À faire", then marks it "Renouvelée"
- Then the row shows the tag before and after "À faire" and leaves after "Renouvelée"
- Verify: manual check, screenshots in evidence (the 24 h state cannot be reached through the UI inside an E2E run)

## Files / components
- `rd/reminders/uncertain/` — `UnknownResolver` job.
- `rd/pipeline/atrisk/` — group (c) and its tag.
- `rd/book/policy/` — `uncertainSend` in policy responses.
- `frontend/src/app/shared/renewal-status/` — the dialog notice.
- `frontend/src/app/broker/home/` — tag text.
- `backend/src/test/java/rd/reminders/uncertain/` — tests above.

## Out of scope
- Resolving `UNKNOWN` through provider events (WI-035) or after a restore (WI-037); the NFR-026 load test (WI-047).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `EndpointInventoryTest` green.
2. `cd frontend && npm test` — green; AC-4 evidence attached.

## Rollback
Revert the commit; `uncertain_since` values stay on the items and are read again on redeploy. Under 10 minutes.
