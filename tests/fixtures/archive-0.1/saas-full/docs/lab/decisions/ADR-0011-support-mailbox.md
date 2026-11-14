---
id: ADR-0011
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0011: EU support mailbox on OVHcloud Email Pro, holding the pilot-Admin list and the manual notices

## Context
NFR-030 promises email support with a first response within 1 business day. Brokers will write to support about their clients, so the mailbox receives client personal data. Its host is a sub-processor that needs a recorded DPA and EU location before the first such email (NFR-010, NFR-012, NFR-037). It must fit the €300 cap (NFR-032, C-04). C-08 names Scaleway or OVH for EU hosting.

After CR-001 the mailbox also carries the manual operations the cut features replaced:
- the NFR-030 list of each pilot brokerage's Admins, used for outage notices > 1 h, with one outage-notice test before launch (Q-087);
- the same-day email of Stripe-dashboard billing changes (NFR-038, Q-097);
- the D-7 and D-1 deletion warnings (R-018);
- export deliveries (R-019, ADR-0012);
- the support log of billing checks and deletion-date checks (NFR-015, NFR-028).

The NFR-030 list holds personal data (Admin names and emails, controller data) and is kept 12 months at most (NFR-036, CR-001 design hand-off).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. **OVHcloud Email Pro**, one account `support@<domain>` | Data hosted "on our servers in France, in our own datacenters" ([Email Pro](https://www.ovhcloud.com/fr/emails/email-pro/)). DPA annex published ([OVHcloud contracts](https://www.ovhcloud.com/fr/terms-and-conditions/contracts/)). Provider named in C-08. Webmail works while the app is down. | One more provider account to secure (RISK-011 rule) | €1.59/month excl. VAT (same source). Reversible: MX change. |
| B. Gandi Standard mailbox | Same account as the domain | "Email servers located in Europe", no country named ([Gandi email](https://www.gandi.net/en/domain/email)); DPA not found | €4.99/month excl. VAT. Reversible. |
| C. Free Gandi forward to the owner's personal mailbox | €0 | Host and location unknown; client data in a personal account against NFR-012 and NFR-037 | €0. Fails NFR-012. |

## Decision
**Option A** — OVHcloud Email Pro. Owner decision Q-074, 2026-10-17. The deciding reason: it is the only option with a named EU country and a published DPA, at the lowest price, and it works independently of the app. Admin changes reach the support address by a system email on every Admin addition, removal or role change, keeping NFR-030 as approved: owner decision Q-101, 2026-10-17 (1 h, Q-102).

## Consequences
- **Setup.** The main domain's MX points to OVHcloud; the sending subdomain keeps its own SPF, DKIM and DMARC (NFR-023). Before the address is published, the OVHcloud DPA annex is recorded with date and location, and OVHcloud is added to the sub-processor list (NFR-010, NFR-037, A-025). The account has MFA and a unique password (RISK-011).
- **Client data.** Brokers are asked in the UI and the privacy notice not to email client data; support work on client data uses a support grant (NFR-038). Support threads are deleted 12 months after their last message, at a monthly owner purge (NFR-036, design.md Owner workload).
- **Pilot-Admin list (NFR-030).** One message in a dedicated folder "Liste Admins" holds, per pilot brokerage, its name and its Admins' names and emails, and nothing else.
  - The owner replaces the message on each Admin change and checks it monthly against the users screen during the monthly metrics support session (Q-090).
  - Superseded versions and removed Admins are deleted at the monthly purge; a brokerage's entry goes at its deletion. No version is older than 12 months.
  - Between monthly checks, the app sends a system email to the support address whenever an Admin is added, removed or changes role (Q-101, design.md Notifications), and the owner updates the list on receipt. The email holds only the brokerage name, the Admin's name and email and the change type (controller data). It is kept 12 months like other support threads (NFR-036).
- **Outage procedure (NFR-030, outage > 1 h).** The UptimeRobot alert reaches the owner (NFR-029). After 1 hour of downtime the owner sends a notice from the OVHcloud webmail to every listed Admin, in BCC, and a closing notice when service returns. Neither step needs the app. Before launch, one test notice goes to every listed Admin while the app is stopped (pre-launch alert test).
- **Other manual notices** use the same list and the BCC-only rule, since the Admins of two brokerages must never see each other:
  - same-day billing-change emails (ADR-0006);
  - D-7 and D-1 deletion warnings (R-018);
  - export links (ADR-0012).

  Each is kept as a support thread for 12 months (NFR-036, NFR-038).
- **Support log.** The mailbox is the NFR-030 support log, reviewed monthly. It also holds the twice-weekly billing-check notes (NFR-028) and the deletion-date checks (NFR-015).
- Until the mailbox exists (concierge test), pilots reach the owner by phone; concierge spreadsheets never travel in clear by email (ADR-0010).
- Threats: T-051 (client data in support mail), T-056 (the Admin list), T-063 and T-064 (the Admin-change email).
