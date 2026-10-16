---
id: brief
type: brief
status: approved
version: 1.0
depends_on: [discovery, challenge]
last_updated: 2026-10-16
---

# Brief — RenewalDesk

## Problem and value
<!-- Two to four sentences: who, problem, why now, what changes for them. -->
Independent French insurance brokerages (a few users each) track renewal dates in Excel, insurer portals and calendars (Q-005), and lose clients when a renewal is missed or handled late: the lost-clients review found 9 clients lost or nearly lost in the last 12 months, mostly on business lines — multirisque pro, RC pro, fleet — where, per the owner, the anytime-cancellation rules do not apply (Q-025, A-016). RenewalDesk leads with brokerages whose books are business lines, while handling every line (Q-027). It gives a brokerage one place for every renewal date, broker-approved reminder emails to clients ahead of renewal, and a month-by-month renewal pipeline, for €29/seat/month (Q-009). Two brokerages have signed letters of intent at that price (Q-025).

## Goals
| ID | Goal (outcome, not feature) | Horizon |
|---|---|---|
| G-01 | No renewal in a brokerage's book passes unnoticed: every renewal is visible and acted on before its date. | 6 months after MVP pilot start |
| G-02 | Clients hear from their broker before renewal, with the broker in control of every email and spending minutes, not hours, on it. | MVP pilot weeks 3–6 |
| G-03 | A brokerage moves its book from spreadsheets into RenewalDesk in one sitting, without help. | MVP pilot onboarding |
| G-04 | RenewalDesk earns recurring revenue from brokerages that subscribe and pay per seat on their own. | 12 months after launch |

## Success metrics
| ID | Metric | Target | Measured how | Goal |
|---|---|---|---|---|
| M-01 | Policies whose renewal date passed more than 15 days ago with no outcome recorded (neither "renewed" nor "lost") | 0 per pilot brokerage per month, from pilot month 2 (Q-038) | Monthly count per tenant from application data | G-01 |
| M-02 | Clients lost or nearly lost to a missed or late renewal at the pilot brokerages | 0 in the first 6 months of the MVP pilot, against the pilot brokerages' own 12-month count from the C-13 split (Q-038) | Lost-clients review repeated with the pilot brokerages at month 6 | G-01 |
| M-03 | Reminder batches approved per pilot brokerage per week (KC-05 made a product metric) | ≥ 1 per week in MVP pilot weeks 3–6 | Batch-approval events per tenant | G-02 |
| M-04 | Time for a broker to review and approve a batch of up to 30 reminders | Median ≤ 10 minutes | Timestamps: batch opened → batch approved | G-02 |
| M-05 | Share of a pilot brokerage's whole book (all its policies) held in RenewalDesk with a renewal date and a client email, 2 weeks after onboarding | ≥ 90%; below 70% in the concierge spreadsheets triggers C-15 (Q-038) | Policy count in RenewalDesk vs the brokerage's declared book size; concierge spreadsheets for the early read (tests A-002) | G-03 |
| M-06 | Letter-of-intent brokerages converted to paid subscriptions | 2 of 2 brokerages (5 seats) paying within 30 days of MVP launch | Stripe subscriptions | G-04 |
| M-09 | Each pilot brokerage's first import finished in one session, unaided | ≤ 60 minutes with zero operator interventions; an operator-assisted import (C-15 fallback) counts as a miss (Q-045) | Owner observation at pilot onboarding, session timestamps | G-03 |
| M-08 | Reminders delivered (sent and not bounced) per batch | ≥ 97% per batch (Q-038) | Provider delivery and bounce events per batch | G-02 |
| M-07 | Paying brokerages 12 months after launch | Set at the KC-03 check (2026-12-11) through /ai-lab:change-request, from measured referral and demo data; the 50 of Q-007 is not a commitment (Q-029) | Stripe subscriptions | G-04 |

## Users and actors
- **Brokerage Admin** — subscribes, manages seats, users and brokerage settings, exports or deletes the brokerage's data.
- **Broker user (Member)** — keeps clients and policies up to date, imports spreadsheets, reviews and approves reminder batches, works the pipeline.
- **Broker's client (recipient)** — a business or person insured through the brokerage; receives informational reminders, replies to the broker, can object to further reminders.
- **Operator (owner)** — runs the service, creates and onboards brokerage accounts, handles support and billing issues; sees no tenant's client data unless that brokerage's Admin grants time-limited support access (C-11, Q-039).
- **Pilot brokerages** — the 2 brokerages that signed letters of intent (3 seats and 2 seats); both take part in the November concierge test and the MVP pilot. "Pilot" in KC-05, C-13, C-15 and M-01 to M-09 means these two (Q-035).

## Requirements
<!-- Functional only. Each traces to a goal. Write what, not how. -->
| ID | Requirement | Priority (must/should/could) | Goal |
|---|---|---|---|
| R-001 | A brokerage signs up on its own: creates its account (tenant) and its first Admin user, and starts the 14-day trial without giving a payment card (Q-022). Outside the MVP estimate (C-02): its hours went to R-010, R-023 and R-024 (Q-041); built only through change-request after KC-03 passes (Q-040). Priority lowered from "should" (Q-037) to "could" because Q-041 moved it out of the MVP estimate. | could | G-04 |
| R-022 | The operator creates a brokerage account and sends the invitation for its first Admin; the 14-day trial (C-09) starts at that Admin's first sign-in, and R-018 applies when it ends (Q-049). | must | G-04 |
| R-002 | An Admin invites users by email, assigns the Admin or Member role, changes roles and removes users. | must | G-04 |
| R-003 | A user signs in with email and password plus a second factor set up at first sign-in, signs out, and resets a forgotten password. | must | G-03 |
| R-004 | A user creates, edits and deletes clients (name, email, phone, postal address). | must | G-01 |
| R-005 | A user creates, edits and deletes a client's policies (insurer, policy type, policy number, renewal date, policy term — default 12 months — and premium). | must | G-01 |
| R-006 | A user imports clients and policies from a CSV or Excel file: maps columns, previews the result, and commits. | must | G-03 |
| R-007 | Before commit, the import lists rows that will be rejected or flagged (missing renewal date, invalid email, duplicate), with the reason, and lets the user download them. | must | G-03 |
| R-008 | Each policy has a renewal status — to do, reminder sent, renewed, lost — set automatically on send and changeable by the user. | must | G-01 |
| R-009 | A user sees the renewal pipeline month by month: count of renewals and premium total per month, filterable by insurer, policy type and status. | must | G-01 |
| R-010 | A user sees an "at risk" list: policies whose renewal is within the brokerage's lead time and still "to do", including those whose client cannot be emailed (no address, bounced, objected), and policies in "reminder sent" whose renewal date is within 15 days or already passed with no "renewed" or "lost" outcome (Q-041, definition-audit-2 #4). | must | G-01 |
| R-023 | Each broker user receives a weekly email listing reminder batches ready for approval and the brokerage's at-risk renewals as defined in R-010 (Q-041). | must | G-01 |
| R-024 | When a user marks a policy "renewed", its renewal date moves forward by the policy term and its status returns to "to do" for the next renewal; the user can edit the new date (Q-041). | must | G-01 |
| R-011 | The system prepares a reminder batch with every policy whose renewal falls within the brokerage's lead time, that has not been reminded for this renewal, and whose client can be emailed; each renewal gets at most one reminder (Q-028). | must | G-02 |
| R-012 | A user reviews a batch, removes items, previews each email, and approves it; nothing is sent to a client without an approved batch. | must | G-02 |
| R-013 | A reminder email is informational only: renewal date, insurer, policy type and an invitation to contact the broker; it shows the brokerage's name as sender and routes replies to the brokerage. | must | G-02 |
| R-014 | A client can object to further reminders through a link in every email; the client is then excluded from all future batches of that brokerage. | must | G-02 |
| R-015 | Bounced and complained-about addresses are recorded on the client, shown to the user, and excluded from future batches until the address is corrected. | must | G-02 |
| R-016 | An Admin sets the brokerage's name, reply-to address, signature fields — postal address, phone, ORIAS number only, no free text (Q-044) — and reminder lead time (one value per brokerage, default 90 days before renewal — Q-028). | must | G-02 |
| R-017 | An Admin subscribes through Stripe-hosted checkout, is billed per active user per month, updates the payment method, sees invoices, and cancels, under the billing rules of C-16. | must | G-04 |
| R-018 | An account without an active subscription — 14-day trial ended (R-022, or R-001 when built), or payment still failing after Stripe's 7-day retries (Q-033) — becomes read-only and no batch can be sent until an Admin subscribes; if no subscription follows within 30 more days, the brokerage's data is deleted per NFR-015, with email warnings to Admins 7 days and 1 day before (Q-022). | must | G-04 |
| R-019 | An Admin exports all of the brokerage's clients, policies and reminder history as CSV (also serves GDPR portability, C-03). | must | G-03 |
| R-020 | An Admin closes the brokerage account; its data is deleted per the retention rule in nfr.md (also serves GDPR erasure, C-03). | must | G-04 |
| R-021 | Each policy can be assigned to a user, and a user can filter the pipeline and batches to "my renewals". Dropped from the MVP to keep the estimate under 250 h (Q-048). | could | G-01 |

## Scope
<!-- In scope for this delivery. -->
- MVP (multi-tenant, operator-onboarded; estimate against the current brief and nfr.md: 247 h ≤ 250 h — Q-048): R-002 to R-020, R-022, R-023, R-024.
- Self-serve signup and trial (R-001): outside the MVP estimate; added through change-request only if KC-03 passes on 2026-12-11 (Q-040).
- Deferred beyond the MVP: R-021 (dropped to stay under 250 h, Q-048).
- Pilot use of the MVP by the 2 pilot brokerages (Q-035), measured by M-01 to M-06, M-08 and M-09.

## Non-goals
- Integrations with insurer extranets, broker-management suites, calendars or accounting tools; data comes from manual entry and CSV/Excel import only (Q-006).
- Sending without broker approval, scheduled auto-send, or marketing / offer content in reminders (Q-010, Q-014).
- SMS, postal or phone reminders.
- Document storage, health data, claims, quotes, commissions, compliance registers — the full broker-suite scope of Lya or CourtiGo (Q-015, challenge.md competitor scan).
- Any language other than French; SSO or social sign-in; native mobile apps (Q-016, Q-019).
- Rejected at discovery: "don't build" and "buy / use existing". The single-tenant pilot version is not built now (estimate ≤ 250 h) but stays the live fallback of C-02.

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | MVP coding starts only after the 4-week concierge test (2026-11-02 → 2026-11-30); KC-05 (concierge end, and MVP pilot weeks 3–6) and C-13 remain stop signals. KC-03 (by 2026-12-11) is a scope signal: if it fails, self-serve (R-001) stays out, the year-1 target (M-07) is set lower, and the MVP continues for the pilot brokerages (Q-040). | Q-024, Q-025, GATE-1, Q-040 |
| C-02 | Backlog stays ≤ 250 h (estimate against the current brief and nfr.md: 256 h, then 247 h after dropping R-021 — 3 h margin, Q-048). Growth above 250 h → single-tenant fallback through /ai-lab:change-request; KC-04 kills above 300 h or below 50% done 2 months after coding starts. | GATE-1 condition 4, Q-025, Q-034, Q-041, Q-048 |
| C-03 | Legal review by a Paris firm. First engagement (€1,200) covers the pilot DPA, reminder wording and objection handling, the L511-1 question, the concierge mailer's terms, terms of sale and privacy notice; first-send items delivered by 2026-10-30, before the first concierge send (2026-11-02) — if they slip, concierge start, coding start (C-01) and MVP date (C-06) move together. Second engagement (≈ €800) before paid launch: invoice wording (L441-9/L441-10 2027 versions), retention periods (NFR-036), RISK-003 line-by-line analysis. | GATE-1 condition 5, Q-025, Q-046 |
| C-04 | Cash: ≤ €300/month for infrastructure and tools before revenue; legal ≈ €2,000 one-off (€1,200 + ≈ €800, raised from ≈ €1,000). | Q-013, Q-025, Q-046 |
| C-05 | Owner time ≈ 15 h/week, shared between build, pilots, sales and support. | Q-008 |
| C-06 | MVP launch by 2027-04-30 (moved from ≈ 2027-03-23 for buffer; ≈ 320 h of owner time from coding start against the backlog of C-02), scope unchanged. | Q-008, Q-024, Q-026 |
| C-07 | Stack: Java / Spring Boot backend, Angular frontend. | Q-018 |
| C-08 | French-only UI and emails; EU hosting (Scaleway or OVH); transactional email through Brevo; payments through Stripe. | intake, Q-019 |
| C-09 | Price €29 per seat per month excl. VAT, monthly billing, 14-day free trial. | Q-009 |
| C-10 | Client and policy data stored is limited to: client name, email, phone, postal address; insurer, policy type, policy number, renewal date, policy term, premium. No documents, no health data. Operational records derived from them: renewal status and outcome, reminder history, delivery, bounce and objection status, suppression hashes (NFR-016), audit log (NFR-007). | Q-015, Q-041 |
| C-11 | Every user signs in with email + password and mandatory MFA. Tenant roles: Admin and Member only. A separate Operator role (RenewalDesk staff) creates tenants and manages billing but has no access to a tenant's client data unless that tenant's Admin grants support access for at most 24 h; every operator action is audit-logged and visible to that tenant's Admins. This applies to the application; infrastructure access (database, backups, restores) is used only for operations and restores, logged, stated in the DPA, and reported to the affected brokerage's Admins when it touches their client data (NFR-039). | Q-016, Q-039, definition-audit-2 #8 |
| C-13 | Stop signal (tests A-001, A-016), check by 2026-11-13: the 9 KC-02 losses are split by brokerage, line and cause; if fewer than 5 were caused by the renewal passing unnoticed or handled late (rather than price, service or mid-term cancellation), or fewer than 3 come from the pilot brokerages → stop or pivot through change-request. | brief-challenge-1, Q-036 |
| C-14 | Stop signal (tests A-005), checked at GATE-2: backlog re-estimated against brief + nfr.md above 250 h → single-tenant fallback (C-02). Result: 248 h, 249 h after the Q-041 swap, 256 h against the final documents, 247 h after dropping R-021 — not triggered. | brief-challenge-1, Q-034, Q-041, Q-048 |
| C-16 | Billing: no refunds and no proration; seats counted on the billing date; seats added mid-month billed from the next cycle; cancellation takes effect at the end of the paid period; stated in the terms of sale (C-03). | Q-043 |
| C-15 | Stop signal (tests A-002), check by 2026-11-30: in the concierge spreadsheets, fewer than 70% of a pilot brokerage's policies carry both a renewal date and a client email → operator-assisted import added through change-request (a declared G-03 miss, M-09), or stop. | brief-challenge-1, Q-038, Q-045 |
| C-12 | Assumption: Brevo costs ≤ €30/month at ≈ 6,000 emails/month, and its suspension thresholds, DPA and data location match third-party sources (nfr.md). The owner verifies them on Brevo's official pages — together with whether Brevo's terms allow one account to send on behalf of many third-party brokerages — before the first client email goes through Brevo on any plan, the concierge test included. | Q-032, Q-042 |

## Assumptions carried
<!-- A-nnn from discovery still unproven, and what happens if false. -->
| ID | Status after GATE-1 tests | If false |
|---|---|---|
| A-001 | Supported: 9 clients lost or nearly lost to missed/late renewals in 12 months (KC-02 met, Q-025). Pilot use still to prove (KC-05). | Stop or pivot via change-request. |
| A-002 | Untested — measured by M-05 and the concierge spreadsheets. | Add assisted import (operator-run) to onboarding; scope change. |
| A-004, A-013 | Running — KC-03 by 2026-12-11 (scope signal, C-01). | Self-serve stays out, year-1 target lowered (M-07), MVP continues for the pilots; RISK-001 grows. |
| A-005 | Supported: estimate against the current brief and nfr.md 247 h after dropping R-021 (Q-048), 3 h under the C-02 ceiling; schedule buffer from the 2027-04-30 date (C-06). | Single-tenant fallback (C-02). |
| A-007, A-009 | Supported: 2 LOIs at €29/seat, 5 seats → 2.5 seats per brokerage (Q-025). | Price and packaging revisited (RISK-001). |
| A-010, A-011, A-012, A-014, A-015 | Untested — legal review (C-03), concierge deliverability, NFR cost and provider checks, pilot MFA onboarding. | See nfr.md and risks.md. |
| A-016 | New: for business lines (multirisque pro, RC pro, fleet), the insurer's statutory renewal notice and anytime cancellation do not apply, so the broker's own reminder is the retention moment. Verified for today: L113-15-1 and L113-15-2 cover natural persons outside professional activity only. At risk: new L113-15-2-1 (Loi 2026-403) extends anytime cancellation to SMEs' direct-damage cover of business property once its decree is published (RISK-003; sources in nfr.md). | Value proposition weakens to personal lines' position; revisit with change-request. |

## Open questions
<!-- optional -->
| ID | Question | Answer / status | Date |
|---|---|---|---|
| Q-025 | Results of the GATE-1 condition tests? | Owner note: KC-01 met (2 signed LOIs at €29/seat — one pilot with 3 seats, one other brokerage with 2 seats). KC-02 met (9 clients lost or nearly lost to missed/late renewals in 12 months, mostly multirisque pro, RC pro, fleet). KC-04: estimate 235 h, multi-tenant scope stays. Legal review booked with a Paris firm (€1,200), done before the first concierge send. Concierge test starts 2026-11-02; KC-03 and KC-05 still running. | 2026-10-16 |
| Q-026 | MVP date and buffer (C-06)? | Move the MVP to 2027-04-30 (≈ 20% buffer), scope unchanged. | 2026-10-16 |
| Q-022 | Trial end without a subscription (from discovery)? | No card at signup; at day 14 read-only, reminders paused until an Admin subscribes; unpaid data deleted after 30 more days. | 2026-10-16 |
| Q-027 | Primary segment? | Lead with business-line books (multirisque pro, RC pro, fleet); the product handles every line. | 2026-10-16 |
| Q-028 | Reminders per renewal? | One reminder per renewal; lead time set per brokerage, default 90 days. | 2026-10-16 |
| Q-029 | Metric targets M-01 to M-07? | Accepted as proposed; year-1 target (M-07) set at the KC-03 check on 2026-12-11 through change-request. | 2026-10-16 |
| Q-020 | Client objection handling beyond R-014 (wording, legal basis). | Covered by R-014, NFR-014, NFR-019; wording and legal basis confirmed by the legal review (C-03). | 2026-10-16 |
| Q-021 | Data retention after a brokerage cancels? | Read-only, 30-day export window, then deletion; out of backups within 30 more days. | 2026-10-16 |
| Q-030 | Monthly availability target (NFR-024)? | 99% — "99% is fine at this stage given the cost." | 2026-10-16 |
| Q-031 | Reminder volume per brokerage per month? | ≈ 100 (≈ 1,200 policies), replaced by the pilots' real figure in November. | 2026-10-16 |
| Q-032 | Brevo price, thresholds, DPA, data location? | Accept third-party figures as an assumption (C-12); owner verifies Brevo before the first paid plan. | 2026-10-16 |
| Q-034 | Re-estimate the backlog against brief + nfr before GATE-2? (brief-challenge-1 #1) | Re-estimated with the NFRs: 248 h — "Under 250, so multi-tenant stays." | 2026-10-16 |
| Q-035 | Which brokerages are "the pilots"? (#4) | The 2 LOI brokerages; the second joins the November concierge test. | 2026-10-16 |
| Q-036 | Split the 9 losses by brokerage, line and cause; add a stop signal? (#2) | Yes, by 2026-11-13; added as C-13. | 2026-10-16 |
| Q-037 | Self-serve requirements now or after KC-03? (#5) | "Should", built last after the KC-03 result; operator onboards pilots until then (R-022). | 2026-10-16 |
| Q-038 | Redefine M-01, M-02, M-05 and add a delivery metric? (#3) | All four applied as proposed (M-01, M-02, M-05, M-08; C-15). | 2026-10-16 |
| Q-044 | Reminder signature content? (definition-audit-1 #4) | Structured fields only: brokerage name, postal address, phone, reply-to, ORIAS number. | 2026-10-16 |
| Q-045 | Measuring "one sitting, without help"? (#11) | M-09 added (≤ 60 min, no operator intervention); assisted import kept as a declared G-03 miss. | 2026-10-16 |
| Q-046 | Legal review coverage? (brief-challenge-1 #6) | "covers: pilot DPA, reminder wording and objection handling, the L511-1 question, the concierge mailer terms, terms of sale and privacy notice; first-send items delivered by 2026-10-30. Invoice wording, retention periods and the RISK-003 line-by-line analysis go into a second engagement (about €800) before paid launch." | 2026-10-16 |
| Q-047 | Risk acceptances? | "I accept RISK-007, RISK-001 and the RISK-002 residual." | 2026-10-16 |
| Q-048 | Does the estimate cover the current documents? (definition-audit-2 #1) | "Re-estimated against the current documents: 256 h. Drop R-021 (9 h) → 247 h." | 2026-10-16 |
| Q-049 | Trial for operator-created accounts? (#2) | 14-day trial starts at the first Admin sign-in; R-018 applies. | 2026-10-16 |
| Q-050 | Bounce pause rule? (#3) | Rolling 30-day per-brokerage rule (> 2% hard bounces once ≥ 50 sent, or > 0.1% complaints), lifts when bounced addresses are fixed; account-wide guard kept. | 2026-10-16 |
| Q-051 | Concierge client data? (#5) | Processor record, EU storage, mailer DPA and breach handling from 2026-11-02; spreadsheets deleted within 30 days of test end unless imported into the MVP. | 2026-10-16 |
| Q-039 | Operator access to tenant data? (definition-audit-1 #1) | Separate Operator role, mandatory MFA, no tenant data access unless an Admin grants support access ≤ 24 h; all operator actions audit-logged and visible to that Admin. | 2026-10-16 |
| Q-040 | Outcome if KC-03 fails? (#2) | Drop self-serve (R-001), lower M-07, keep the MVP for the pilots; KC-03 becomes a scope signal. | 2026-10-16 |
| Q-041 | Close the G-01 gaps? (#10) | R-010 → must (incl. un-emailable policies), weekly digest R-023, next-renewal rule R-024, paid for with R-001's hours — "New estimate after the swap: 249 hours." | 2026-10-16 |
| Q-042 | When is Brevo verified? (#3, #9) | Before the first client email through Brevo on any plan, concierge included; checklist adds multi-tenant sending. | 2026-10-16 |
| Q-043 | Refunds and seat billing? (#6) | No refunds, no proration; seats at billing date; mid-month seats from next cycle; cancellation at period end; in terms of sale. | 2026-10-16 |
| Q-033 | Failed payment: grace and consequence? | Stripe retries 7 days with Admin warnings; then read-only, trial-end rules (R-018). | 2026-10-16 |
