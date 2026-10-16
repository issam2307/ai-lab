# Simulated owner — saas-full fixture

Fictional. The simulated owner answers only from these facts. When a question is not covered, the owner says "I don't know", or picks the recommended option if it is harmless; every improvised answer is appended under "Improvised" so reruns stay consistent.

## Opening description (given to /ai-lab:start)
"RenewalDesk: a multi-tenant SaaS for independent insurance brokers in France. Brokers track their clients' policy renewal dates, send renewal reminder emails to clients, and see a renewal pipeline per month. Each brokerage is a tenant with a few users. Paid by subscription per seat with Stripe."

## Facts
- Owner: 15 years in banking/insurance IT (migrations, compliance), solo founder, building several products in parallel; ~15 hours/week for this product.
- Target users: independent brokers (courtiers) registered with ORIAS, 1–10 users per brokerage, 500–5,000 clients per brokerage. Year-1 goal: 50 paying brokerages.
- Price idea: €29 per seat per month, 14-day free trial, monthly billing via Stripe, VAT applies (B2B in France/EU).
- Today brokers use Excel, their insurer portals, and agenda reminders; some use full broker management suites which they find expensive and complex (owner does not remember names).
- Core v1: import clients and policies from CSV/Excel; renewal calendar and monthly pipeline; reminder emails to clients from templates (sent on the broker's behalf); per-user tasks; tenant admin manages users.
- Data: client names, emails, phone, postal address, policy type, insurer, premium amount, renewal date. No health data, no bank details of clients.
- Hosting must be in the EU (owner prefers Scaleway or OVH). Email provider: Brevo (French). Payments: Stripe.
- Compliance owner knows of: GDPR (brokers are controllers, RenewalDesk is processor → DPA needed), DDA/insurance distribution rules (record keeping), ACPR supervises brokers. Owner wants these verified, not assumed.
- Availability: business hours matter most; 99.5% monthly is acceptable at start.
- Security: MFA for broker users required; audit log of exports.
- MVP deadline: 4 months. Budget for infrastructure + tools: ≤ €300/month in year 1.
- Has 5 broker contacts willing to talk; 2 said they would pilot.
- Stop condition: fewer than 3 of 10 interviewed brokers say they would pay €29/seat, or pilots don't use reminders weekly after 1 month.
- Out of scope v1: insurer API integrations, commission tracking, mobile app, SMS.

## Improvised
- Reminder sending (Q-010, discover round 2): broker reviews and approves each batch before sending.
- Sender identity (Q-011): RenewalDesk sending address showing the brokerage name, reply-to the broker.
- Legal budget (Q-013): one-off ~€1,000 for a GDPR/insurance legal review; running costs ≤ €300/month.
- Email content (Q-014, round 3): informational only.
- Sign-in (Q-016): email+password with MANDATORY MFA; roles Admin and Member.
- Channel (Q-017): personal network + pilot referrals, and approach one regional broker association.
- Stack (Q-018): Java/Spring Boot + Angular (daily stack). French-only UI, EU hosting confirmed.
- Challenge responses (discover): A-001 test first (lost-clients review); pricing → paid pre-orders/LOIs; target → test then set; employment: owner is an independent consultant (own company), client contracts have no IP/non-compete clause on own products — already checked; concierge test first, MVP date moves back ~5 weeks (accepted).
- Results reported at the start of /ai-lab:define (fictional): KC-01 met — 2 signed LOIs at €29/seat (one pilot, 3 seats; one other, 2 seats). KC-02 met — lost-clients review found 9 clients lost or nearly lost to missed/late renewals in 12 months, mostly business lines (multirisque pro, RC pro, fleet) where anytime-cancellation laws do not apply. KC-04 — backlog estimate 235 h, multi-tenant scope kept. Legal review booked with a Paris firm (€1,200 quote, before first concierge send). Concierge test starts 2026-11-02, KC-03 and KC-05 still running.
- Define round 1 (improvised): MVP 2027-04-30 with buffer; trial: no card, read-only at day 14, delete unpaid data after 30 days; lead with business lines, accept all lines; one reminder per renewal (default 90 days); metric targets as proposed, M-07 set after KC-03.
- Define round 2: Brevo → accept third-party figures as assumption (b), verify before first paid plan; volume ~100/month; retention 30+30 days; availability 99% acceptable given cost (owner had said 99.5% acceptable, not required); payment failure 7-day retry then read-only.
- Define round 3: re-estimated brief+NFRs = 248 h (under 250, multi-tenant kept); pilots = the 2 LOI brokerages; split the 9 losses + KC-07 (a); self-serve parts become should, built last (a); metrics redefined as proposed (a).
- Define round 4 (audit): operator role w/ time-boxed grant (a); KC-03 fail → drop self-serve, keep MVP (a); G-01 gaps closed, new estimate 249 h (a); verify Brevo before first client email (a); no refunds/proration (a).
- Define round 5: structured signature (a); M-09 added (a); legal: €1,200 covers first-send items + terms of sale + privacy notice, first-send delivered by 2026-10-30; invoice wording, retention, RISK-003 analysis in a second engagement (~€800) before paid launch; accept RISK-007, RISK-001, RISK-002 residual.
- Define round 6: re-estimate vs current docs = 256 h → drop R-021 (-9 h) → 247 h; trial starts at first Admin sign-in (a); bounce rule (a); concierge data under NFRs (a).
