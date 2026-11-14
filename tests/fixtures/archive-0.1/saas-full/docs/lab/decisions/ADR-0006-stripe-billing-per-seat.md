---
id: ADR-0006
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0006: One Stripe payment link per pilot and the no-code customer portal; seats, read-only and deletion dates handled by the Operator

## Context
CR-001 cut per-seat Checkout, the Customer Portal integration, seat sync, Stripe webhooks and trial automation (24 h + 12 h, Q-078, Q-079) to bring the backlog to 248 h (C-02). Those items are deferred to the self-serve CR (Q-088). The approved 2.0 texts now require the following:
- An Admin of a pilot subscribes through a Stripe payment link the owner sets up and is billed per seat per month. The Admin manages the card, invoices and cancellation in the no-code portal, set to cancel at period end with no quantity changes (R-017, C-09).
- The owner sets the seat quantity by hand on the billing date (C-16).
- There are no webhooks. A twice-weekly Stripe check finds failed payments, cancellations and free periods past day 14 within 4 days (NFR-028, Q-094, Q-096).
- The Operator switches accounts to read-only by hand (R-018, R-022) and sets deletion dates (R-020, NFR-015, Q-097).
- Stripe-dashboard billing changes are emailed to the brokerage's Admins the same day (NFR-038, C-11).
- Invoices show 20% VAT and the L441-9 mentions (NFR-020), and card data stays on Stripe-hosted pages (NFR-022, A-027).

Facts checked 2026-10-17:
- Payment Links support subscriptions, Smart Retries, Stripe Tax and adjustable quantities ([Payment Links](https://docs.stripe.com/payment-links)).
- A link carries `client_reference_id` (alphanumeric, `-`, `_`, ≤ 200 characters) and can be limited to a number of completed payments ([URL parameters](https://docs.stripe.com/payment-links/url-parameters), [customize](https://docs.stripe.com/payment-links/customize)).
- The Payment Link API has no manual tax-rate parameter; taxes are collected through Stripe Tax ([API](https://docs.stripe.com/api/payment-link/create)). Stripe Tax Basic costs 0.5% per transaction on no-code integrations ([Stripe Tax pricing](https://stripe.com/fr/tax/pricing)).
- The portal's quantity changes and plan switching are off by default ([portal settings](https://docs.stripe.com/customer-management/configure-portal)).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. One payment link per pilot plus the no-code portal; the Operator handles seats, failed payments, read-only and deletion dates; the app only shows the links and records the Operator's actions | No Stripe code, key or webhook in the app. Fits the 3 h CR-001 replacement row. Card data only on Stripe pages. | Billing state lives in Stripe and reaches the app by hand, up to 4 days late (NFR-028). Owner time ≈ 1.5 h/month for billing and failed-payment checks (Q-093). | Stripe fees (nfr.md) plus Stripe Tax Basic (below). Reversible: the self-serve CR replaces it. |
| B. Owner-created subscriptions in the Dashboard, collected by emailed invoice | Manual tax rate possible, no Stripe Tax fee | Not a payment link, so it contradicts R-017 2.0 — needs /ai-lab:change-request (weakens R-017). More owner time per invoice. | Stripe fees. Reversible. |
| C. Checkout and Customer Portal integration with webhooks and seat sync | Automatic, no lag | Deferred by CR-001 (24 h + 12 h, Q-079); over C-02 | 36 h of build. Comes back with the self-serve CR. |

## Decision
**Option A**, as decided in CR-001 (Q-078, Q-079, Q-082, Q-094, Q-096). The deciding reason: it meets R-017, R-018 and C-16 for 2 pilots with no billing code, inside 248 h. VAT through Stripe Tax Basic on the payment links: owner decision Q-099, 2026-10-17. Billing starts at subscription, even inside the free period: owner decision Q-100, 2026-10-17. Pilot billing build estimated at 3 h (Q-102).

## Consequences
- **Price and link.** There is one recurring price at €29 per seat per month excl. VAT. Before creating a pilot's link, the owner checks that the brokerage's postal address is in metropolitan France or Corsica (NFR-020). Each pilot gets its own link with these settings:
  - quantity set to the pilot's seats, customer quantity adjustment off;
  - limited to 1 completed payment, so it cannot open a second subscription;
  - billing address and business name collected, terms of sale consent required (L441-1), automatic tax collection on (VAT, below);
  - `client_reference_id` and link metadata set to the tenant UUID, which is not personal data.

  The Operator stores the URL on the tenant (`PUT /operator/tenants/{id}/payment-link`, `https://buy.stripe.com/` only, audit-logged).
- **VAT (Q-099).** Payment links take no manual tax rate, so the 20% VAT on invoices (NFR-020) comes from Stripe Tax Basic with automatic tax collection on each link. Owner setup step, before the first pilot link is created: Stripe Tax turned on and the France registration added in the Dashboard. Fee: 0.5% per transaction, ≈ €0.87/month for 5 seats. Like the other Stripe fees in nfr.md, it is proportional to revenue and sits outside the €300 cap (NFR-032).
- **Free period (Q-100).** The link carries no trial. The free period is a pilot-agreement term tracked by the owner (C-09, R-022). Billing starts on the day of subscription, even inside the free period. The billing page shows the free-period end and states this next to "S'abonner" (design.md Billing (pilot), ux.md Flow 10).
- **Portal.** Stripe's no-code portal allows payment-method update, invoice history and cancellation at period end; quantity changes and plan switching stay off. The billing page links to the portal's login page (a configuration value, not a secret).
- **Seats (C-16).** On each pilot's billing date the Operator reads the active-user count on the tenant detail and sets the subscription quantity in the Dashboard with prorations disabled (`proration_behavior=none` in the API, [prorations](https://docs.stripe.com/billing/subscriptions/prorations)). That the Dashboard's quantity update offers "no proration" is unverified: assumption A-028 (design.md Assumptions), checked in test mode before the first pilot billing date. Seats added mid-month are billed from the next cycle.
- **Twice-weekly check (NFR-028).** In the Dashboard the owner looks for:
  - new subscriptions: the Operator records them, and the tenant becomes `ACTIVE`;
  - failed payments: Stripe's Smart Retries and failed-payment emails run ([Smart Retries](https://docs.stripe.com/billing/revenue-recovery/smart-retries)); 7 days after the first failure the Operator switches the tenant to read-only (`payment_failed`, R-018);
  - cancellations: switched to read-only at the first check after the period end (`subscription_ended`);
  - free periods past day 14 with no subscription: switched to read-only (`free_period_ended`, ≤ 4 days after day 14).

  A due invoice not issued by Stripe is issued by hand (nfr.md dependencies). Each check is recorded in the support log.
- **Notices (NFR-038, C-11).** Every Dashboard change to a pilot's quantity, link or subscription is emailed the same day from the support mailbox to that brokerage's Admins, in BCC, from the pilot-Admin list (ADR-0011). It is kept 12 months (NFR-036). App-side actions (link, read-only, deletion date) are also in the tenant audit log.
- **Closure and deletion (R-020).** A closed account's subscription is cancelled at period end, by the Admin in the portal or by the Operator at the next check. The deletion date is the later of +30 days and the paid-through date read in Stripe; the app refuses an earlier date (design.md Account lifecycle).
- **Data and PCI.** Stripe receives brokerage billing data and the tenant UUID, never client data (NFR-012). The app holds no Stripe key and exposes no Stripe endpoint. SAQ A eligibility for Payment Links is confirmed with Stripe before the first pilot invoice (A-027, NFR-022).
- **Invoices.** The account-level invoice footer carries the L441-9 mentions. The second legal engagement reviews a sample payment-link invoice (NFR-020, RISK-012). E-invoicing is out (NFR-021, RISK-006).
- Every step above is replaced by the Checkout and Portal integration in the self-serve CR (Q-088).
