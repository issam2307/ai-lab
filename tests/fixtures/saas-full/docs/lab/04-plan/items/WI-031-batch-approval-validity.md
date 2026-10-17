---
id: WI-031
type: work-item
status: draft
version: 0.1
depends_on: [WI-016, WI-030, brief, nfr, design, ux, ADR-0004, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-07
traces: [R-012, R-011, R-008, NFR-027, NFR-023, NFR-028, NFR-007, NFR-001]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/java/rd/reminders/approval/, backend/src/main/java/rd/reminders/review/, frontend/src/app/broker/batch/, frontend/src/app/broker/audit/action-labels.ts, e2e/tests/flow-05-batch.spec.ts, backend/src/test/java/rd/reminders/approval/]
size: M
---

# WI-031: Approve a batch with per-item validity checks, and drop items when a policy changes

## Goal
An Admin or Member approves the open batch in one audited transaction that queues only valid items and removes the rest with their reason; approval is refused while the account is read-only or sending is paused; marking a policy renewed or lost, or moving its date, removes its open items.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-012 (nothing sent without an approved batch), R-011, R-008.
- [design § Reminders](../../03-design/design.md#reminders) — Approval: one transaction, validity checks per item plus tenant pause, account pause and read-only, failing items removed with their reason, `recipient_email` snapshotted, the rest `QUEUED`, batch `APPROVED`, audit event; `SENDING_PAUSED` while paused.
- [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — the validity list (status "to do", `renewal_date = cycle_renewal_date`, date today or later, email `ok`, unchanged since approval, not objected or suppressed) and the removal on renewed, lost or date edit.
- [design § Sending and deliverability](../../03-design/design.md#sending-and-deliverability) — per-tenant pause (`tenant.sending_paused`) and account-wide pause (`sending_state.account_paused`), both set by WI-036.
- [design § Account states](../../03-design/design.md#account-states) — in `READ_ONLY` no batch can be approved; [roles](../../03-design/design.md#roles-and-permissions) — approval: Admin, Member; never an Operator.
- [ux.md Flow 5](../../03-design/ux.md#flow-5--review-and-approve-the-reminder-batch) — step 2 button and confirmation, the error texts, dropped items listed with their reason; UX-07, UX-14 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria).
- [WI-030](WI-030-batch-review-preview.md) — current-batch response, `item-state-labels.ts`; [WI-022](WI-022-renewal-status.md) — `PolicyCycleChanged`; [WI-027](WI-027-suppression-seed.md) — `SuppressionService`; [WI-016](WI-016-audit-log-views.md) — `action-labels.ts`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-004, T-031.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Item validity checks, Item removal and Approval block reason (defined here), Policy cycle change event (listener here), Read-only writes, Item states and policy status, Suppression hash, Audit writers, Reminder tables, Item-state labels, Test registries.
- Planner decisions: `ItemValidity.check(item)` returns the first failing reason in this order: `OBJECTED` (client `objected_at` or suppression match), `POLICY_CHANGED` (status not `TODO` or date ≠ cycle), `RENEWAL_PASSED` (cycle date before today, Paris), `EMAIL_NOT_OK` (email not `ok`, or differs from `recipient_email` once set). Approval locks the batch row; a batch that is not `DRAFT` or has no `PROPOSED` item gets `400 VALIDATION_FAILED` (field `batch`, codes `BATCH_NOT_DRAFT` / `BATCH_EMPTY`); read-only → `409 ACCOUNT_READ_ONLY`; either pause → `409 SENDING_PAUSED`; a refused approval changes nothing. Queued items get `next_attempt_at = now`; a batch with no queued item goes straight to `DONE`. The response is `{queued, removed: [{itemId, reason}]}`. Audit action `BATCH_APPROVED` (meta: batch ID, queued and removed counts), label "Lot de rappels approuvé". `ItemRemoval.forPolicy(policyId, reason)` and `ItemRemoval.forClients(clientIds, reason)` turn `PROPOSED`/`QUEUED` items `REMOVED`; the `PolicyCycleChanged` listener calls `forPolicy(…, POLICY_CHANGED)`. `GET /batches/current` gains `approvalBlockedReason` (`READ_ONLY`, `TENANT_PAUSED`, `ACCOUNT_PAUSED` or null). The confirmation reads "Envoyer N rappels ?".

## Acceptance criteria
### AC-1: Approval queues valid items only
- Given A's draft with items: valid; policy now `REMINDER_SENT`; policy date moved; cycle date yesterday; client email `bounced`; client objected; address suppressed; plus one `REMOVED` (`USER`)
- When an Admin approves it
- Then the valid item is `QUEUED` with `recipient_email` set, each other open item is `REMOVED` with its reason, the batch is `APPROVED` with approver and time, one `BATCH_APPROVED` event holds counts only, and the response lists the removals; the next preparation creates a new draft that may hold the user-removed policy (UX-14, second half)
- Verify: `ItemValidityTest`, `BatchApprovalIT` (audit row)

### AC-2: Refusals change nothing
- Given A's draft, then A `READ_ONLY`, then `tenant.sending_paused`, then `sending_state.account_paused`, then an already approved batch and an empty draft
- When approval is called in each case
- Then each gets its planner-rule error and no item or batch row changes; `GET /batches/current` reports the matching `approvalBlockedReason`
- Verify: `BatchApprovalRefusalIT`

### AC-3: Policy changes remove open items
- Given policies with a `PROPOSED` item, a `QUEUED` item, a `PROPOSED` item, a `SENDING` item; and a client with a `QUEUED` item
- When the first is marked renewed, the second has its date edited, the third is marked lost, the fourth is marked renewed, and `ItemRemoval.forClients` runs for the client with `OBJECTED`
- Then the first three items become `REMOVED` (`POLICY_CHANGED`) in the status transaction, the client's item `REMOVED` (`OBJECTED`); the `SENDING` item is untouched
- Verify: `ItemRemovalIT`

### AC-4: Access and isolation
- Given an Admin, a Member, an Operator without and with a grant, an anonymous caller, and seeded tenant B
- When each calls `POST /api/v1/batches/{id}/approve`, and a user of B calls it on A's batch
- Then Admin and Member succeed, both Operators get `403`, anonymous `401`; B gets `404` and nothing changes
- Verify: `RoleMatrixTest` rows; `BatchApprovalIT` cross-tenant case and registry entry

### AC-5: Approval on screen, Flow 5 step 2
- Given a user signed in through the helper with an open batch
- When they click "Approuver et envoyer N rappels", confirm, then open a batch in read-only, tenant-paused and account-paused states
- Then the confirmation repeats N, the result lists removed items with French reasons; read-only disables approval with a link to the billing page; the pause states show "Envois suspendus : trop d'adresses en erreur" and "Envois temporairement suspendus par RenewalDesk."; the Admin audit log shows "Lot de rappels approuvé"
- Verify: `cd frontend && npm test` — `batch-approval.spec.ts`; `cd e2e && npx playwright test tests/flow-05-batch.spec.ts`

## Files / components
- `rd/reminders/approval/` — approve endpoint, `ItemValidity`, `ItemRemoval`, `PolicyCycleChanged` listener, audit event.
- `rd/reminders/review/` — `approvalBlockedReason` in the current-batch response.
- `frontend/src/app/broker/batch/` — approve button, confirmation, result and blocked states.
- `frontend/src/app/broker/audit/action-labels.ts` — the approval label.
- `e2e/tests/flow-05-batch.spec.ts` — approval cases.
- `backend/src/test/java/rd/reminders/approval/` — tests above, registry entry, role rows.

## Out of scope
- Sending and the send-time re-check (WI-033); setting pauses and the addresses to fix (WI-036); the read-only filter and banner (WI-039); objection handling itself (WI-032).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-05-batch.spec.ts` — green.

## Rollback
Revert the commit; no schema change. Batches approved on staging stay `APPROVED` with `QUEUED` items that nothing sends before WI-033. Under 10 minutes.
