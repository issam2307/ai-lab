---
id: WI-049
type: work-item
status: draft
version: 0.1
depends_on: [WI-014, WI-015, WI-024, WI-034, WI-036, WI-039, WI-040, design, ux]
last_updated: 2026-10-17
profile: saas
epic: EP-09
traces: [R-018, NFR-028]
kind: modify
execution: todo
risk_flags: [wide-footprint]
files: [frontend/src/app/broker/home/, frontend/src/app/broker/clients/, frontend/src/app/broker/import/, frontend/src/app/broker/batch/, frontend/src/app/broker/settings/, frontend/src/app/broker/users/, frontend/src/app/broker/support/, e2e/tests/flow-10-billing.spec.ts]
size: S
---

# WI-049: Disable the editing controls of the broker screens in read-only

## Goal
In a read-only account every editing control on the broker screens is disabled with a stated reason, while reading, search, filters, previews, the billing links, closure and the user's own password and MFA settings keep working (UX-11).

## Context
- [ux.md UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria) — UX-11 (banner visible, every editing control disabled except the billing page links, closure and own password and MFA settings); [Flow 10](../../03-design/ux.md#flow-10--subscribe-billing-and-read-only) step 3; [§ Accessibility and content](../../03-design/ux.md#accessibility-and-content) — no information by colour alone.
- [design § Account states](../../03-design/design.md#account-states) — what users may still do in `READ_ONLY`.
- [WI-039](WI-039-read-only-account-state.md) — `rdWrite` directive and `AccountStateService` in `shared/account-state/`, the server-side refusal and its allowed list; [WI-031](WI-031-batch-approval-validity.md) — batch approval already disabled for `READ_ONLY`, with its billing link.
- Current controls, per item: [WI-026](WI-026-at-risk-list.md) home outcome buttons; [WI-020](WI-020-clients.md), [WI-021](WI-021-policies.md), [WI-022](WI-022-renewal-status.md) client and policy forms, delete, status; [WI-023](WI-023-import-upload-mapping.md), [WI-024](WI-024-import-preview-commit.md) import wizard; [WI-029](WI-029-batch-preparation.md), [WI-030](WI-030-batch-review-preview.md) "Actualiser", "Retirer"; [WI-017](WI-017-brokerage-settings.md) settings form; [WI-014](WI-014-user-management-admin-change-email.md), [WI-015](WI-015-mfa-resets.md) user actions; [WI-040](WI-040-support-grants-sessions.md) "Autoriser", "Révoquer".
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Account state in the SPA, Read-only writes, E2E sign-in helper.
- Planner decisions: `rdWrite` goes on each control that sends a refused write — home "Renouvelée", "Perdue"; clients and policies "Ajouter", "Modifier", "Enregistrer", "Supprimer", "Statut"; import upload and every wizard action; batch "Actualiser", "Retirer"; settings "Enregistrer"; users "Inviter", "Changer le rôle", "Réinitialiser la double authentification", "Retirer"; support "Autoriser". "Révoquer" stays enabled (revocation is allowed in read-only, NFR-038). Search, filters, pagination, "Aperçu", navigation and the batch history stay enabled. A disabled control keeps its label and shows the title "Compte en lecture seule", with `aria-disabled` so it is announced.

## Acceptance criteria
### AC-1: Controls per screen
- Given `AccountStateService` reporting `READ_ONLY`, then `ACTIVE`
- When home, clients (list, detail, forms), import, batch, settings, users and support access render
- Then each planner-listed control is disabled with `aria-disabled` and the title, reading controls and "Révoquer" stay enabled; with `ACTIVE` every control is enabled
- Verify: `cd frontend && npm test` — each folder's spec gains a read-only case

### AC-2: Read-only end to end (UX-11)
- Given local Compose, an Admin and a Member of a tenant the Operator switched to read-only, and a live support grant
- When they open each screen, search clients, open a preview, and the Admin revokes the grant; then the Operator records the subscription and they reload
- Then editing controls are disabled, reading works, the revocation succeeds; after the reload every control is enabled again
- Verify: `cd e2e && npx playwright test tests/flow-10-billing.spec.ts` (read-only case)

### AC-3: No regression in active accounts
- Given an active tenant
- When the full E2E suite runs
- Then every existing flow spec stays green and the axe check on the top 5 screens stays clean (D17)
- Verify: `cd e2e && npx playwright test`

## Files / components
- `frontend/src/app/broker/home/`, `clients/`, `import/`, `batch/`, `settings/`, `users/`, `support/` — `rdWrite` on the listed controls, a read-only case in each spec.
- `e2e/tests/flow-10-billing.spec.ts` — read-only case across the screens.

## Behavior
- Current: in a read-only account the broker screens keep their editing controls enabled; a click sends the request and shows the `ACCOUNT_READ_ONLY` message from WI-039's filter; only batch approval is disabled (WI-031).
- Expected: those controls are disabled with the reason while read-only, and enabled again on the next page load after a lift.
- Unchanged: in an active account every control behaves as before (each flow's E2E stays green); reading, search, filters, pagination, previews and navigation work in read-only; batch approval keeps WI-031's disabled state and billing link; billing and "Données et compte" are not touched.

## Out of scope
- The banner, `rdWrite` and the server refusal (WI-039); closure and the account screen (WI-042); Operator console screens (not read-only scoped).

## Verification
1. `cd frontend && npm test` — green.
2. `cd e2e && npx playwright test` — full suite green, including the read-only case.

## Rollback
Revert the commit; the server still refuses every write in read-only (WI-039), so only the disabled state is lost. Under 10 minutes.
