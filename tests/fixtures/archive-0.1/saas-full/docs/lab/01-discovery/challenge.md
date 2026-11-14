---
id: challenge
type: challenge
status: approved
version: 2.0
depends_on: [discovery]
last_updated: 2026-10-17
---

# Challenge — RenewalDesk

<!-- Written by the discover skill from the idea-challenger report. Each finding gets the owner's response. -->

## Bet
- **Who has the problem:** independent French insurance brokerages with a few users each. Evidence so far: 5 contacts, 2 willing pilots; the owner works in insurance IT and is not a broker (Q-004).
- **What it costs today:** not established. Frequency and cost of missed renewals are unknown; brokers use Excel, insurer portals and calendar reminders (Q-005).
- **Why now:** not established. No trigger (regulation, market shift, new capability) is identified.
- **Why this solution:** a single-purpose, simpler and cheaper alternative to full broker-management suites seen as "expensive and complex" (Q-005), with CSV import, broker-approved reminder batches and a monthly pipeline at €29/seat/month (Q-006, Q-009, Q-010).

## Riskiest assumptions
| Assumption | Why it may be false | Cheapest test | Owner response |
|---|---|---|---|
| 1. A-001 — missed renewals cost brokers enough to pay, and the renewal date is still the retention moment. | Insurers must already send an *avis d'échéance* before the cancellation deadline (Code des assurances L113-15-1); a RenewalDesk email with renewal date, insurer and policy type (Q-014) duplicates it. Since loi Hamon (L113-15-2) auto/home clients can cancel any time after year 1; health cover since Dec 2020 and borrower insurance (loi Lemoine) likewise. Share of these lines in brokers' books: unverified. | Lost-clients review: the 5 contacts list clients lost in the last 12 months with month, line, and at renewal vs mid-term. 1 week, no code. | **Test it first** — lost-clients review with the 5 contacts (KC-02), also showing the line mix of their books. (2026-10-16) |
| 2. A-007 — brokers will pay €29/seat/month for renewal tracking and reminders only. | Full suites list at the same entry price (Lya Starter €29/month/user, CourtiGo from €29.90/month). Q-012 tests stated intent, not payment. | Paid pre-order or signed letter of intent at €29/seat from the 2 pilots and 3 other contacts. | **Test it first** with a paid commitment — ≥ 2 paid pre-orders / signed LOIs at €29/seat (KC-01). (2026-10-16) |
| 3. A-004 / A-013 — 50 paying brokerages in year 1 from network, referrals and one association. | 5 contacts today; 50 in 12 months ≈ one new paying brokerage a week, sold on part of the same 15 h/week that covers build and support (Q-008). | Ask the 5 contacts for 20 referrals and request the association meeting now; count demos booked within 3 weeks. | **Test it first**, then set the year-1 target after the pilots — 20 referrals + association meeting (KC-03). (2026-10-16) |
| 4. A-005 — the MVP fits in ≈ 250 hours. | Multi-tenancy with isolation tests, mandatory MFA, roles, Stripe per-seat billing with trial and VAT, CSV import, batch-approval email flow, bounce/unsubscribe handling (Q-020), GDPR export/deletion (Q-021), pipeline view — a lot for 250 h even on the owner's stack (Q-018). | Hour estimate per item against 250 h this week. | **Test it first** — backlog estimate by 2026-10-30 (KC-04); if > 250 h, v1 is cut to the single-tenant pilot version. (2026-10-16) CR-001: the 308.5 h estimate was re-scoped to 248 h within the multi-tenant MVP instead (Q-078, Q-086). (2026-10-17) |
| 5. A-002 — switching is cheap because brokers can import a spreadsheet. | Insurer portals are a main tool (Q-005); renewal dates and client emails may be spread across several extranets, not one spreadsheet. | Each pilot sends an anonymised export of its real book; measure the share of rows with both a renewal date and a client email. | **Test it first** — inferred from the concierge-first choice: pilots hand over their real spreadsheets, share of usable rows measured. Confirmed by owner. (2026-10-16) |

## Fatal-flaw candidates
| Flaw | Evidence | Owner response |
|---|---|---|
| Core value may duplicate the insurers' legal renewal notice, and Hamon / Lemoine / health-cover rules weaken "renewal date = retention moment" for personal lines. | L113-15-1, L113-15-2 ([selectra](https://selectra.info/assurance/comprendre/loi-chatel), [Groupama](https://www.groupama.fr/assurance/conseils/resiliation-loi-hamon/)); Q-014. Line mix of brokers' books: unverified. | **Test it first** — lost-clients review (KC-02). (2026-10-16) |
| Price parity with full suites: contracts, client records and compliance for about the same entry price. | [Appvizer – Lya](https://www.appvizer.fr/finance/assurance/lya), [Corse Net Infos](https://www.corsenetinfos.corsica/Les-7-meilleurs-logiciels-pour-un-courtier-en-assurance_a78519.html); Q-009. | **Test it first** — paid pre-orders / LOIs (KC-01). (2026-10-16) |
| Owner capacity: 15 h/week must cover build, then ≈ one sale a week, support, Full-tier compliance and operations; no post-launch split planned. | Q-007, Q-008, Q-017. | **Test it first** — KC-03; year-1 target set after the pilots. (2026-10-16) |
| Possible employment conflict: IP-assignment, non-compete or exclusivity clauses in the owner's insurance-IT job. | Q-004; contract terms unverified. | **Disagree** — "I'm an independent consultant with my own company; my client contracts have no IP or non-compete clause covering my own products. Already checked." Condition 1 met. (2026-10-16) |
| Shared sending identity (Brevo): one tenant's stale list hurts deliverability for all; an account suspension stops reminders for every customer. | Q-011, Q-019, A-011; Brevo suspension policy unverified. | **Test it first, then mitigate in design** — bounce/complaint rates measured on concierge batches; design adds per-tenant bounce limits, suppression list and import-time email checks; residual suspension risk → RISK register. (2026-10-16) |
| Legal exposure unsettled: lawful basis, client objection (Q-020), DPA, terms of sale and privacy notice rest on a €1,000 review whose coverage is unverified. | Q-013, Q-020, Q-021, A-010. | **Test it first** — legal review before the first real send, including the concierge test: pilot DPA, reminder wording and objection handling before the first concierge email; terms of sale and privacy notice before paid launch; legal budget raised if €1,000 does not cover it. (2026-10-16) |
| Low revenue ceiling (not fatal): ≈ €2.9k–4.4k MRR excl. VAT at 50 brokerages, before Stripe fees and tax. | A-009, Q-009. | **Accept the risk** — revenue level acceptable for now; price and packaging revisited after the pilots. (2026-10-16) |

## Alternatives considered
<!-- Always includes "don't build" and "buy / use existing". -->
| Alternative | Better when | Owner response |
|---|---|---|
| Don't build | The lost-clients review shows losses are mostly mid-term or unrelated to renewal dates, or the pilots won't pre-pay. | Not chosen now; owner chose concierge-first (see below). Remains the outcome if KC-01 or KC-02 fails. (2026-10-16) |
| Buy / use existing (CourtiGo, Lya, or spreadsheet + mail-merge templates) | Brokers want a full suite at a similar price, or a template plus calendar solves the pain. | Not chosen now; owner chose concierge-first. (2026-10-16) |
| Narrower: 4-week concierge test — the owner sends broker-approved reminder batches by hand from each pilot's spreadsheet with an off-the-shelf mailer | Always before coding: tests A-001, A-006, A-011 for ≈ €0 and < 20 h. | **Chosen** — concierge test first, then build; owner accepts the MVP date moving back ≈ 5 weeks. (2026-10-16) |
| Narrower: single-tenant build for the 2 pilots, billed by Stripe payment link, no self-serve signup or per-seat automation | Concierge holds up but the A-005 estimate exceeds 250 h; defers multi-tenancy, billing and trial until demand is proven. | **Fallback** — adopted as v1 if the KC-04 estimate exceeds 250 h (owner response to A-005). (2026-10-16) CR-001: not adopted. The multi-tenant MVP was re-scoped to 248 h with pilot billing by payment link. This stays the fallback under C-02 (Q-086). (2026-10-17) |

## Competitor scan
| Competitor | Offer & price | Gap we exploit | Source |
|---|---|---|---|
| Lya Courtage (Lya Protect, Lyon) | Brokerage management (contracts, compliance), health/protection focus. Starter €29/month/user; Professionnel €125/month for 2 users; Entreprise €249/month for 3 users. | Renewal reminders not mentioned in the listing (unverified); health focus. | [Appvizer](https://www.appvizer.fr/finance/assurance/lya), [Corse Net Infos](https://www.corsenetinfos.corsica/Les-7-meilleurs-logiciels-pour-un-courtier-en-assurance_a78519.html) |
| CourtiGo | Contracts, commissions, compliance, client records with email/SMS campaigns, AI copilot. €29.90–119.90 TTC/month + €29.90–69.90 TTC per extra account. | Its email campaigns overlap; only simplicity is a possible gap (unverified). | [Corse Net Infos](https://www.corsenetinfos.corsica/Les-7-meilleurs-logiciels-pour-un-courtier-en-assurance_a78519.html), [La Fabrique du Net](https://www.lafabriquedunet.fr/logiciels/productivite/crm/crm-assurance) |
| Assur3D | Broker software, €29.90–79.90 HT/month. | Unverified. | [Corse Net Infos](https://www.corsenetinfos.corsica/Les-7-meilleurs-logiciels-pour-un-courtier-en-assurance_a78519.html) |
| So Soft | Free basic plan; full plan €16.50 TTC/month. | Cheaper than RenewalDesk; gap unverified. | [Corse Net Infos](https://www.corsenetinfos.corsica/Les-7-meilleurs-logiciels-pour-un-courtier-en-assurance_a78519.html) |
| Custy | Full suite (document management, client records, ERP, insurer-extranet connections); 500+ brokers, 90 staff; no public price. | Heavyweight — likely the "expensive and complex" option (Q-005); price unverified. | [Journal des Entreprises](https://www.lejournaldesentreprises.com/breve/custy-procede-lacquisition-de-bel-air-informatique-2134285), [La Fabrique du Net](https://www.lafabriquedunet.fr/logiciels/productivite/crm/crm-assurance) |

Substitutes: Excel, insurer portals and calendars at no extra cost (Q-005); insurers' mandatory renewal notices substitute for the client-facing email. No source showed competitors' renewal features, so the gap is not proven.

## Kill criteria
| ID | Kill criterion (measurable) | Tests assumption | Check by |
|---|---|---|---|
| KC-01 | Fewer than 2 of the 5 contacts, including at least 1 pilot, sign a paid pre-order or letter of intent at €29/seat. | A-007, A-006 | 2026-11-13 |
| KC-02 | In the lost-clients review, the contacts together name fewer than 5 clients lost or nearly lost in the last 12 months because a renewal was missed or late. | A-001 | 2026-11-13 |
| KC-03 | Fewer than 5 of 20 referred brokers book a demo within 3 weeks, and the regional association has not agreed to a meeting. | A-004, A-013 | 2026-12-11 |
| KC-04 | Backlog estimate exceeds 300 hours, or less than 50% is done 2 months after coding starts (coding starts after the concierge test). | A-005 | estimate 2026-10-30; progress: coding start + 2 months |
| KC-05 | From week 3 to the end of the 4-week concierge test (and again in MVP pilot weeks 3–6), a pilot approves fewer than 1 reminder batch per week (owner's Q-012 signal, made measurable). | A-001, A-006 | concierge start + 4 weeks (start November 2026); MVP pilot start + 6 weeks |
| KC-06 | **Dropped by owner (2026-10-16)** — replaced by KC-01. Was: fewer than 3 of 10 interviewed brokers say they would pay €29/seat (stated intent). | A-007, A-008 | — |

Owner kept KC-01 to KC-05 and dropped KC-06 (2026-10-16).

KC-04 record (CR-001, Q-086): fired 2026-10-17 when the design-added work (61.5 h, design.md Q-076) put the estimate at 308.5 h. The owner chose to re-scope, not stop (Q-077). CR-001 cut 60.5 h, giving 248 h before the 2026-10-30 check date. Threshold unchanged.

## Recommendation
<!-- Challenger's verdict (go / go-with-conditions / no-go) and the conditions. The owner decides at the gate. -->
**Challenger verdict: go-with-conditions.** All conditions to be met before MVP coding starts, by 2026-11-13 unless stated:
1. Employment contract cleared (no blocking IP, non-compete or exclusivity clause) — **met** (Q-023).
2. At least 2 paid pre-orders or letters of intent at €29/seat (KC-01).
3. Lost-clients review shows renewal-driven losses at or above KC-02, for the lines the pilots actually handle.
4. Backlog sized at ≤ 250 hours, or cut to the single-tenant pilot version (by 2026-10-30).
5. Legal review covers reminder content, client objection (Q-020), the DPA and the privacy notice before the first real send.

If condition 2 or 3 fails, the verdict becomes **no-go**: insurers' mandatory renewal notices and anytime-cancellation rules already cover the core job, while full suites sell at the same price.
