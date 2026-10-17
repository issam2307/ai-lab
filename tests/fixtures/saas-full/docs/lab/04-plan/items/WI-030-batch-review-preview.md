---
id: WI-030
type: work-item
status: draft
version: 0.1
depends_on: [WI-028, WI-029, brief, design, ux, ADR-0004, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-07
traces: [R-012, R-013, NFR-019, NFR-035, NFR-001, NFR-006]
kind: new
execution: todo
risk_flags: [personal-data]
files: [backend/src/main/java/rd/reminders/review/, frontend/src/app/broker/batch/, frontend/src/app/broker/batch-history/, e2e/tests/flow-05-batch.spec.ts, backend/src/test/java/rd/reminders/review/]
size: M
---

# WI-030: Let users review the open batch, remove items and preview each email

## Goal
A user sees the open batch ("Rappels à envoyer"), opens the exact email for any item, removes items that then stay out of that batch, refreshes it, and reads past batches with their per-item states.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-012 (review, remove, preview), R-013 (what the email shows).
- [design § Reminders](../../03-design/design.md#reminders) — Review: removal sets `REMOVED` with reason `USER`; a removed item's policy comes back only in the next draft.
- [design § Resources](../../03-design/design.md#resources) — `GET /batches/current`, `POST /batches/current/refresh` (WI-029), `GET /batches`, `GET /batches/{id}`, `DELETE /batches/{id}/items/{itemId}`, `GET /batches/{id}/items/{itemId}/preview`; [roles](../../03-design/design.md#roles-and-permissions) — Admin, Member; Operator with a grant: view and preview only.
- [design § Web hardening](../../03-design/design.md#web-hardening) — the preview is rendered server-side with escaping in a sandboxed iframe.
- [ADR-0004 Consequences](../../decisions/ADR-0004-background-jobs-at-most-once-sending.md#consequences) — item states and removal reasons.
- [ux.md Flow 5](../../03-design/ux.md#flow-5--review-and-approve-the-reminder-batch) — step 1 columns and buttons, step 3 history, the empty state; UX-07 (one click per removed item) and UX-14 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria); [screen inventory](../../03-design/ux.md#screen-inventory) — batch and batch-history states.
- [WI-028](WI-028-reminder-template.md) — `ReminderComposer.compose(ReminderModel, objectionToken)`; its wording point must be closed before this item's preview evidence is taken. [WI-029](WI-029-batch-preparation.md) — tables, refresh endpoint.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-027 (preview XSS).
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Item-state labels (defined here), Reminder tables, Objection token lifecycle (placeholder link), Client-table grant clause, API conventions and errors, SPA routes, Formats and language, E2E sign-in helper, Test registries.
- Planner decisions: `GET /batches/current` returns the open draft (`null` when none) with its `PROPOSED` items (item ID, client name, policy type, insurer, renewal date, client email) and the tenant's `lead_time_days` for the empty-state text. Removing is allowed only for a `PROPOSED` item of a `DRAFT` batch (otherwise `404`) and is idempotent. The preview returns `{fromDisplay, fromAddress, replyTo, subject, html, text}` composed from the current policy, client and settings with the placeholder token `apercu` (link `<APP_BASE_URL>/o/apercu`, which leads to the invalid-link page); the SPA shows `html` in an `<iframe sandbox srcdoc>` without `allow-scripts` or `allow-same-origin`. `GET /batches` lists batches newest first with counts per state; `GET /batches/{id}` returns every item with state, reason and `sent_at`.

## Acceptance criteria
### AC-1: Open batch and removal
- Given tenant A's draft with three `PROPOSED` items and seeded tenant B with a draft
- When a user of A gets the current batch, removes one item twice, calls "Actualiser", and calls B's batch and item IDs
- Then the draft lists three items, then two; the removed item is `REMOVED` (`USER`) and is not re-added by the refresh (UX-14, first half); B's IDs return `404` and change nothing in B
- Verify: `BatchReviewIT` (cross-tenant cases, registry entries)

### AC-2: Exact preview
- Given an item of A whose policy has insurer, policy type and renewal date, and settings with name and reply-to
- When its preview is requested
- Then the response equals `ReminderComposer` output for that item with the placeholder link: sender "<cabinet> via RenewalDesk", reply-to, subject, HTML and text; a client name holding `<script>` comes back escaped
- Verify: `BatchPreviewIT` (T-027 case)

### AC-3: History and access rules
- Given past batches of A, an Admin, a Member, an Operator without and with a grant, and an anonymous caller
- When each calls the five endpoints of this item
- Then Admin and Member succeed on all; the Operator with a grant succeeds on the `GET`s and gets `403` on `DELETE`; the Operator without a grant gets `403`; anonymous `401`
- Verify: `RoleMatrixTest` rows; `BatchHistoryIT`

### AC-4: Batch screens
- Given the batch screen with items, with none, and while loading; and the history and detail screens
- When a user previews, removes and refreshes, and opens a past batch
- Then the Flow 5 columns, "Aperçu", "Retirer" and "Actualiser" show; the preview shows sender, reply-to, subject and body in a sandboxed frame; the empty state reads "Aucun rappel à envoyer. Les polices dont l'échéance tombe dans les <N> prochains jours apparaîtront ici." with a link to "À surveiller"; item states and reasons show as French text labels; dates `jj/mm/aaaa`; axe finds no violation on the batch screen (UX-13)
- Verify: `cd frontend && npm test` — `batch.spec.ts`, `batch-history.spec.ts`, `item-state-labels.spec.ts`

### AC-5: Flow 5 review part end to end
- Given a user signed in through the helper with an eligible policy created through the API
- When they open "Rappels à envoyer", refresh, open "Aperçu", remove the item and refresh again
- Then the item appears, its email is shown, and after removal it does not come back (UX-14, first half); one click per removal (UX-07)
- Verify: `cd e2e && npx playwright test tests/flow-05-batch.spec.ts`

## Files / components
- `rd/reminders/review/` — batch read controller, item removal, preview service.
- `frontend/src/app/broker/batch/` — "Rappels à envoyer" screen, preview dialog, `item-state-labels.ts`.
- `frontend/src/app/broker/batch-history/` — history and batch detail.
- `e2e/tests/flow-05-batch.spec.ts` — Flow 5 review part (WI-031, WI-033, WI-036 add theirs).
- `backend/src/test/java/rd/reminders/review/` — tests above, registry entries, role rows.

## Out of scope
- Approval, its confirmation and blocked states (WI-031); sending progress (WI-033); pause banners and addresses to fix (WI-036); the NFR-026 preview timing (WI-047).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-05-batch.spec.ts` — green.

## Rollback
Revert the commit; no schema change, removals already made stay `REMOVED` (staging fake data). Under 10 minutes.
