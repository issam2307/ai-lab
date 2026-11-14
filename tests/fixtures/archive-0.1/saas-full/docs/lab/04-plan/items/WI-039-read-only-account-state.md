---
id: WI-039
type: work-item
status: draft
version: 0.1
depends_on: [WI-032, WI-033, WI-038, WI-040, brief, nfr, design, ux, ADR-0002, ADR-0004, ADR-0006, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-09
traces: [R-018, R-022, NFR-028, NFR-007, NFR-038, NFR-006, NFR-001]
kind: new
execution: todo
risk_flags: [wide-footprint]
files: [backend/src/main/java/rd/lifecycle/, backend/src/main/java/rd/identity/session/, frontend/src/app/shared/account-state/, frontend/src/app/shared/layout/, frontend/src/app/operator/tenants/, frontend/src/app/broker/audit/action-labels.ts, e2e/tests/flow-10-billing.spec.ts, backend/src/test/java/rd/lifecycle/]
size: M
---

# WI-039: Let the Operator switch an account to read-only or active, and refuse writes in read-only

## Goal
The Operator records a subscription or switches a brokerage to read-only with a reason (audit-logged, visible to Admins); in read-only every write outside the allowed list returns `409 ACCOUNT_READ_ONLY`, no batch is approved or sent, and every page shows the read-only banner.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-018 (switch by the Operator, by hand, audit-logged; no batch sent until an Admin subscribes), R-022 (read-only ≤ 4 days after day 14).
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-028 (integration test: in read-only no batch can be approved or sent).
- [design § Account lifecycle](../../03-design/design.md#account-lifecycle) — the three reasons; a recorded subscription lifts read-only, never for `closed`; each change is a tenant audit event visible to Admins.
- [design § Account states](../../03-design/design.md#account-states) — the state diagram; what users may still do in `READ_ONLY`; preparation and sending stop.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — account-state actions row: scope `operator`, path tenant, no grant, writes only the `tenant` row, event through `OperatorAuditWriter` (T-061).
- [ADR-0006 Consequences](../../decisions/ADR-0006-stripe-billing-per-seat.md#consequences) — the twice-weekly check: what the Operator records, and when.
- [ux.md Flow 10](../../03-design/ux.md#flow-10--subscribe-billing-and-read-only) step 3 — banner texts, Admin link to billing, Member text; [Flow 14](../../03-design/ux.md#flow-14--operator-billing-check-and-account-state) step 2 — "Abonnement constaté", "Passer en lecture seule" with its three reasons, confirmation naming the brokerage, lift refused on a closed account; UX-11 (banner part) and UX-15 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [WI-038](WI-038-pilot-billing-page.md) — Operator tenant detail; [WI-031](WI-031-batch-approval-validity.md) — `approvalBlockedReason` `READ_ONLY`; [WI-029](WI-029-batch-preparation.md), [WI-033](WI-033-send-worker.md) — preparer and worker already skip `READ_ONLY` tenants; [WI-032](WI-032-objection-page.md) — `/o/{token}` (outside `/api`, never filtered); [WI-009](WI-009-sign-in-core-operator-accounts.md) — `/me` in `rd/identity/session/`; [WI-016](WI-016-audit-log-views.md) — `action-labels.ts`; [WI-040](WI-040-support-grants-sessions.md) — grant revocation (allowed in read-only) and the support-session context.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-012, T-031, T-061.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Read-only writes and Account state in the SPA (both defined here), Late audit actions (this item adds the labels of WI-039 – WI-041), `tenant` table, Audit writers, API conventions and errors, Test registries, E2E sign-in helper.
- Planner decisions: `POST /operator/tenants/{id}/access-state` takes `{state: ACTIVE}` or `{state: READ_ONLY, reason}`. Allowed: `FREE_PERIOD → ACTIVE`; `FREE_PERIOD → READ_ONLY` (`free_period_ended`); `ACTIVE → READ_ONLY` (`payment_failed`, `subscription_ended`); `READ_ONLY → ACTIVE` unless the reason is `closed`. Anything else → `400 VALIDATION_FAILED`, field `state`, code `TRANSITION_NOT_ALLOWED`. `READ_ONLY` sets `read_only_reason` and `read_only_since = now`; `ACTIVE` clears both and `deletion_due_at` (a recorded subscription cancels a pending deletion). Events: `SUBSCRIPTION_RECORDED` (meta: previous state), `READ_ONLY_SET` (meta: reason). The filter runs after the `TenantContext` filters and refuses a state-changing `/api/v1/**` request of a `READ_ONLY` context tenant unless the Read-only writes contract allows it; `GET` is never refused. The controller and filter live in `rd/lifecycle/` (design component Account lifecycle).

## Acceptance criteria
### AC-1: Access-state action
- Given tenants A `FREE_PERIOD`, B `ACTIVE`, C `READ_ONLY` (`closed`), D `READ_ONLY` (`payment_failed`, with a deletion date)
- When the Operator records A's subscription, switches B with `subscription_ended`, lifts C and D, sends an unknown reason; an Admin and a Member call the endpoint
- Then A is `ACTIVE`; B is `READ_ONLY` with reason and date; C is refused `TRANSITION_NOT_ALLOWED`; D is `ACTIVE` with reason, date and deletion date cleared; each change writes one event in that tenant's log only; Admin and Member get `403`; in that Operator context a client-table read returns zero rows
- Verify: `AccessStateIT` (T-061 cross-tenant case, audit rows); `RoleMatrixTest` rows; `EndpointInventoryTest` entry

### AC-2: Writes refused in read-only
- Given tenant A `READ_ONLY`, tenant B `ACTIVE`, a user of each and an Operator support session on A
- When every state-changing `/api/v1` mapping is called for A, then each allowed call, a `GET`, an Operator console action and the objection `POST /o/{token}`
- Then each non-allowed mapping gets `409 ACCOUNT_READ_ONLY` and changes nothing; the allowed calls, reads, Operator action and objection succeed; B is never refused
- Verify: `ReadOnlyWriteFilterIT` (iterates the handler mappings, so a later write endpoint is covered by default)

### AC-3: No batch approved or sent in read-only (NFR-028)
- Given tenant A with an open draft and `QUEUED` items, switched to read-only through the endpoint
- When a user approves, the preparer and the send worker run; then the Operator records a subscription and the worker runs again
- Then approval gets `409 ACCOUNT_READ_ONLY`, nothing is prepared or attempted, `GET /batches/current` reports `READ_ONLY`; after the lift the still-valid items are sent once and the others become `REMOVED` by the send-time checks
- Verify: `ReadOnlyBatchIT` with GreenMail; the D16 suite stays green

### AC-4: Account state, banner and `rdWrite`
- Given `/me` for an Admin and a Member of a `READ_ONLY` tenant with and without `deletionDueAt`, and of an `ACTIVE` tenant
- When a page loads, and after a navigation that follows a switch
- Then `/me` carries the `account` fields; the banner reads "Compte en lecture seule depuis le <date>." and, once set, "Vos données seront supprimées le <date>."; Admins get a link to the billing page, Members "Contactez votre administrateur"; no banner when active; `rdWrite` disables its host with `aria-disabled` and the title while read-only
- Verify: `MeAccountIT`; `cd frontend && npm test` — `read-only-banner.spec.ts`, `rd-write.directive.spec.ts`, `account-state.service.spec.ts`

### AC-5: Operator screen, labels and Flow 10 step 3
- Given local Compose, an Operator and an Admin signed in through the helper
- When the Operator switches the tenant to read-only ("période gratuite terminée") after the confirmation naming the brokerage, the Admin reloads and opens the audit log, then the Operator records the subscription and the Admin reloads
- Then the banner appears, then is gone; the log shows "Compte passé en lecture seule — période gratuite terminée" and "Abonnement constaté" with the Operator and time (UX-15); every label of the Late audit actions contract for WI-039 – WI-041 is in `action-labels.ts`
- Verify: `cd frontend && npm test` — `operator-tenants.spec.ts`, `action-labels.spec.ts`; `cd e2e && npx playwright test tests/flow-10-billing.spec.ts`

## Files / components
- `rd/lifecycle/` — access-state controller and service, `ReadOnlyWriteFilter` with the allowed list.
- `rd/identity/session/` — `account` fields on `GET /me`.
- `frontend/src/app/shared/account-state/` — `AccountStateService`, `rdWrite` directive.
- `frontend/src/app/shared/layout/` — read-only banner.
- `frontend/src/app/operator/tenants/` — "Abonnement constaté", "Passer en lecture seule" with reason and confirmation.
- `frontend/src/app/broker/audit/action-labels.ts` — labels of WI-039 – WI-041 actions and the reason texts.
- `e2e/tests/flow-10-billing.spec.ts` — Flow 10 step 3.
- `backend/src/test/java/rd/lifecycle/` — tests above, registry entries, role rows.

## Out of scope
- Disabling the editing controls of each broker screen (WI-049); closure, deletion date and the "date de suppression à fixer" flag (WI-042); the payment link (WI-038); D-7 and D-1 warnings (by hand, ADR-0011).

## Verification
1. `cd backend && ./mvnw verify` — tests above, the NFR-027 suite, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-10-billing.spec.ts` — green.

## Rollback
Revert the commit; no schema change. A tenant switched by mistake is switched back by the Operator (audit-logged). If the filter blocks valid writes in production, redeploy the previous tag through the swap. Under 15 minutes.
