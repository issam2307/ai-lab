---
id: WI-038
type: work-item
status: draft
version: 0.1
depends_on: [WI-012, WI-016, WI-018, brief, nfr, design, ux, ADR-0002, ADR-0006, threat-model]
last_updated: 2026-10-17
profile: saas
epic: EP-09
traces: [R-017, R-022, NFR-020, NFR-022, NFR-007, NFR-038, NFR-001]
kind: new
execution: todo
risk_flags: [money]
files: [backend/src/main/java/rd/billing/, backend/src/main/java/rd/operator/tenants/, frontend/src/app/broker/billing/, frontend/src/app/operator/tenants/, frontend/src/app/broker/audit/action-labels.ts, e2e/tests/flow-10-billing.spec.ts, backend/src/test/java/rd/billing/]
size: S
---

# WI-038: Show the pilot billing page and let the Operator set the payment link

## Goal
An Admin sees the free-period end or account state, the seat count at €29 HT, the brokerage's Stripe payment link and the portal login link; the Operator stores the payment link (Stripe URLs only, audit-logged), sees which free periods have passed without a subscription, and reads the active-user count for the seat quantity.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-017 (payment link set up by the owner, per-seat billing, portal for card, invoices and cancellation), R-022 (14-day free period).
- [design § Billing (pilot)](../../03-design/design.md#billing-pilot) — `GET /billing` content; "S'abonner" = `payment_link_url` (`https://buy.stripe.com/` only); "Gérer la facturation" = the portal login link from configuration; terms of sale; billing starts on subscription day; no Stripe API, key or webhook.
- [ADR-0006 Consequences](../../decisions/ADR-0006-stripe-billing-per-seat.md#consequences) — €29 per seat per month excl. VAT; `PUT /operator/tenants/{id}/payment-link`, audit-logged; seats read from the tenant detail's active-user count; the owner's link setup (tenant UUID as `client_reference_id`) is outside the app.
- [design § Operator console](../../03-design/design.md#operator-console) — tenant list flags a free period passed without a recorded subscription; tenant detail shows the active-user count; [roles](../../03-design/design.md#roles-and-permissions) — billing page: Admin only; payment link: Operator.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — account-state and billing actions row (scope `operator`, path tenant, no grant, writes only the `tenant` row, count on `app_user`, event through `OperatorAuditWriter`; T-061).
- [design § Web hardening](../../03-design/design.md#web-hardening) — payment links render only for `https://buy.stripe.com/` URLs.
- [ux.md Flow 10](../../03-design/ux.md#flow-10--subscribe-billing-and-read-only) steps 1–2 and the no-link error; [Flow 14](../../03-design/ux.md#flow-14--operator-billing-check-and-account-state) — "Période gratuite terminée — à vérifier", "Lien de paiement", link refused when not on `https://buy.stripe.com/`.
- [WI-012](WI-012-invitation-acceptance-sign-in.md) — `free_period_ends_at`; [WI-018](WI-018-dpa-acceptance-legal-pages.md) — terms-of-sale page in `public/legal/`; [WI-011](WI-011-operator-creates-tenant.md) — Operator tenant controller and screens; [WI-016](WI-016-audit-log-views.md) — `action-labels.ts`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-030, T-038, T-061.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Free-period start (read here), `tenant` table, Audit writers, Config keys (`STRIPE_PORTAL_LOGIN_URL`, `SUPPORT_ADDRESS`), API conventions and errors, Formats and language, SPA routes, E2E sign-in helper, Test registries.
- Planner decisions: `GET /billing` returns `accessState`, `freePeriodEndsAt`, `readOnlySince`, `activeUserCount`, `seatPriceExclVat` ("29.00"), `monthlyTotalExclVat` (count × 29.00), `paymentLinkUrl` (null unless it starts with `https://buy.stripe.com/`) and `portalUrl`. The page shows "Période gratuite jusqu'au <date>" in `FREE_PERIOD`, "Abonnement actif" in `ACTIVE`, "Compte en lecture seule depuis le <date>." in `READ_ONLY`; "S'abonner" opens in a new tab (`rel="noopener noreferrer"`) with "La facturation commence le jour de l'abonnement, même pendant la période gratuite." and, below it, "Votre abonnement sera pris en compte sous 4 jours au plus." (the app has no return from Stripe). The link is stored and rendered unchanged; a URL not starting with `https://buy.stripe.com/` gets `400 VALIDATION_FAILED` with field code `URL_NOT_ALLOWED`. Audit action `PAYMENT_LINK_SET` (no URL in meta), label "Lien de paiement enregistré". The list flag shows when the state is `FREE_PERIOD` and `free_period_ends_at` has passed.

## Acceptance criteria
### AC-1: Billing page data and access
- Given tenant A in `FREE_PERIOD` with 3 active users, 1 invited and 1 removed, and a stored link
- When an Admin, a Member, an Operator without and with a grant, and an anonymous caller call `GET /api/v1/billing`
- Then the Admin gets the free-period end, `activeUserCount` 3, `monthlyTotalExclVat` "87.00", the link and the portal URL; the others get `403` or `401`
- Verify: `BillingIT`; `RoleMatrixTest` rows; `EndpointInventoryTest` entry

### AC-2: Payment link action
- Given tenants A and B
- When the Operator sets A's link to a `https://buy.stripe.com/` URL, then to `https://evil.example/`, and an Admin calls the same endpoint
- Then the first is stored with one `PAYMENT_LINK_SET` event in A's log only; the second gets `400 URL_NOT_ALLOWED` and changes nothing; the Admin gets `403`; in that Operator context a client-table read returns zero rows and B's row is unchanged
- Verify: `PaymentLinkIT` (T-061 cross-tenant case, audit row)

### AC-3: Tenant list flag and seat count
- Given tenants in `FREE_PERIOD` with an end date passed and not passed, and one `ACTIVE` with a passed date
- When the Operator lists tenants and opens a detail
- Then only the first carries the flag, and the detail shows the active-user count
- Verify: `OperatorTenantBillingIT`

### AC-4: Screens and Flow 10 steps 1–2
- Given local Compose: an Operator and an Admin signed in through the helper, a tenant without a link
- When the Admin opens the billing page, the Operator sets a refused then a valid link, and the Admin reloads; a Member looks for the page
- Then the no-link text "Votre lien d'abonnement n'est pas encore disponible ; contactez le support : support@<domaine>." shows, then "S'abonner" with the link and both notices, "29,00 € HT" per seat, "Gérer la facturation" and the terms-of-sale link; the refused link shows the URL rule; the Member has no billing entry; the Admin audit log shows "Lien de paiement enregistré"
- Verify: `cd frontend && npm test` — `billing.spec.ts`, `operator-tenants.spec.ts`; `cd e2e && npx playwright test tests/flow-10-billing.spec.ts`

## Files / components
- `rd/billing/` — `GET /billing`.
- `rd/operator/tenants/` — payment-link action, list flag, active-user count on detail.
- `frontend/src/app/broker/billing/` — billing page; `frontend/src/app/operator/tenants/` — link form, flag, count.
- `frontend/src/app/broker/audit/action-labels.ts` — the payment-link label.
- `e2e/tests/flow-10-billing.spec.ts` — Flow 10 steps 1–2 (WI-039 adds the read-only step).
- `backend/src/test/java/rd/billing/` — tests above, registry entries, role rows.

## Out of scope
- "Abonnement constaté", read-only switches and the banner (WI-039); closure and deletion dates (WI-042); the owner's Stripe setup, Stripe Tax and SAQ A (outside the backlog).

## Verification
1. `cd backend && ./mvnw verify` — tests above, `RoleMatrixTest`, `EndpointInventoryTest` green.
2. `cd frontend && npm test`; `cd e2e && npx playwright test tests/flow-10-billing.spec.ts` — green.

## Rollback
Revert the commit; no schema change (`payment_link_url` exists since WI-005); stored links stay. Under 10 minutes.
