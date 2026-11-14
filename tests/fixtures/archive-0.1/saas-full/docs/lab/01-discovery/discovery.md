---
id: discovery
type: discovery
status: approved
version: 1.0
depends_on: [intake]
last_updated: 2026-10-16
---

# Discovery — RenewalDesk

## Problem
<!-- Whose problem, how it shows up today, what it costs them. Owner's words where possible. -->
Independent insurance brokers in France need to track their clients' policy renewal dates, remind clients by email before renewal, and see their renewal pipeline month by month (intake). Each brokerage is a small team (a few users). How the problem shows up today, how much it costs brokers (missed renewals, lost clients, time spent), and what they use instead are not yet established — see the Interview log.

## Interview log
<!-- One row per question asked. Rounds follow rules/question-protocol.md. -->
| Q | Round | Question | Answer | Date |
|---|---|---|---|---|
| Q-004 | 1 | How do you know independent brokers have this problem? | A few conversations. Owner works in insurance IT (not a broker); has 5 broker contacts willing to talk, 2 said they would pilot. | 2026-10-16 |
| Q-005 | 1 | What do target brokers mostly use today to track renewals? | Mostly Excel, insurer portals and calendar reminders; some use full broker-management suites they find expensive and complex (names not recalled). | 2026-10-16 |
| Q-006 | 1 | At launch, how do clients and policies get into RenewalDesk? | Manual entry + CSV/Excel import. No integrations in v1. | 2026-10-16 |
| Q-007 | 1 | How many paying brokerages 12 months after launch? | 50 paying brokerages in year 1. | 2026-10-16 |
| Q-008 | 1 | How much time can the owner put into building and running it? | About 15 hours a week; MVP wanted in 4 months (≈ 240–260 hours). | 2026-10-16 |
| Q-009 | 2 | Price per seat per month? | €29 per seat per month, 14-day free trial, monthly billing, VAT on top (B2B). | 2026-10-16 |
| Q-010 | 2 | Are reminder emails sent automatically, or does the broker approve them? | The broker reviews and approves each batch before sending. | 2026-10-16 |
| Q-011 | 2 | Which sender identity do reminder emails use? | A RenewalDesk sending address showing the brokerage name, replies routed to the broker. | 2026-10-16 |
| Q-012 | 2 | Which signal would make the owner stop or pivot? | Two signals: fewer than 3 of 10 interviewed brokers say they would pay €29/seat; or the pilots don't use reminders weekly one month after starting. | 2026-10-16 |
| Q-013 | 2 | Cash budget per month before revenue? | Up to €300/month for infrastructure and tools, plus about €1,000 one-off for a legal review. | 2026-10-16 |
| Q-014 | 3 | What do reminder emails contain? | Informational only: renewal date, insurer, policy type, "contact your broker". No offers. | 2026-10-16 |
| Q-015 | 3 | Which client and policy data is stored? | Client name, email, phone, postal address, insurer, policy type, policy number, renewal date, premium. No documents, no health data. | 2026-10-16 |
| Q-016 | 3 | How do broker users sign in; which roles? | Email + password with MFA mandatory for all broker users; roles Admin and Member. | 2026-10-16 |
| Q-017 | 3 | Which channel brings 50 paying brokerages in year 1? | Personal network + pilot referrals, plus an approach to one regional broker association. | 2026-10-16 |
| Q-018 | 3 | Which tech stack is already chosen? | Java/Spring Boot + Angular (owner's daily stack). | 2026-10-16 |
| Q-019 | 3 | Inferences confirmed: language, hosting, email provider. | French-only UI and emails; EU hosting (Scaleway or OVH preferred); transactional email via Brevo. | 2026-10-16 |
| Q-023 | challenge | Does the owner's employment contract contain IP-assignment, non-compete or exclusivity clauses? | No: owner is an independent consultant with their own company; client contracts have no IP or non-compete clause covering their own products. Already checked. | 2026-10-16 |
| Q-024 | challenge | Validate before building, or build now? | 4-week concierge test with the pilots first, then build; MVP date moves back ≈ 5 weeks (≈ 4 months + 5 weeks from 2026-10-16). Year-1 target set after the pilots. | 2026-10-16 |

## Assumptions
<!-- Things believed true but not proven. Each gets a way to test it. -->
| ID | Assumption | Confidence | How to test | Source |
|---|---|---|---|---|
| A-001 | Missed or late renewals cost independent French brokers enough (lost clients, commission, time) that they will pay for a dedicated tool. | medium | Structured interviews with the 5 contacts on frequency and cost of missed renewals; 2 pilots use the MVP weekly. | Q-004 |
| A-002 | Brokers on Excel / insurer portals / calendars will switch, because CSV import makes switching cheap. | medium | Each pilot imports its real book of business from Excel unaided; time and errors measured. | Q-005, Q-006 |
| A-003 | Brokers who already use full broker-management suites are not the primary target and the product does not need to integrate with those suites in v1. | medium | Ask the 5 contacts which tool they use and whether they would double-enter data. | Q-005 |
| A-004 | 50 paying brokerages are reachable in year 1 with founder-led sales on ~15 h/week. | low | Identify an acquisition channel (networks, associations, referrals) and measure pilot-to-paid conversion. | Q-007, Q-008 |
| A-005 | An MVP (multi-tenant accounts, policy tracking, CSV import, reminder emails, monthly pipeline, Stripe per-seat billing) fits in 4 months at ~15 h/week. | low | Size the backlog at planning against ≈ 240–260 hours. | Q-006, Q-008 |
| A-006 | The 2 contacts who said they would pilot will actually use the MVP with real client data. | medium | Pilot start dates and a signed pilot / data-processing agreement before launch. | Q-004 |
| A-007 | Independent brokers will pay €29/seat/month (+VAT) for renewal tracking and reminders alone. | medium | Owner's own test: at least 3 of 10 interviewed brokers say they would pay €29/seat (Q-012). | Q-009, Q-012 |
| A-008 | The owner can recruit 10 brokers to interview (5 contacts exist today). | medium | 10 interviews booked; contacts asked for referrals. | Q-004, Q-012 |
| A-009 | A brokerage averages 2–3 paid seats, so 50 brokerages ≈ €2.9k–4.4k MRR excl. VAT. | low | Ask interviewees how many people would use the tool; check pilot seat counts. | intake ("a few users"), Q-009 |
| A-010 | Renewal reminders sent by RenewalDesk on the broker's behalf have a lawful GDPR basis (broker = controller, RenewalDesk = processor) and are not treated as commercial prospecting. | medium | Legal review (Q-013 budget) of reminder content, the DPA and the privacy notice before the first real send. | Q-010, Q-011 |
| A-011 | Emails from a shared RenewalDesk sending domain, showing the brokerage name, reach clients' inboxes rather than spam. | medium | Deliverability test on the pilots' first batches (bounce, spam-complaint and open rates). | Q-011 |
| A-012 | Infrastructure and tools stay under €300/month until revenue covers them. | medium | Operating cost estimate at definition (NFR), checked against the free/paid tiers of email and hosting providers. | Q-013 |
| A-013 | Personal network, pilot referrals and one regional broker association produce enough demand to reach 50 paying brokerages. | low | Track leads per channel from launch; association meeting held and outcome recorded within the first 2 months after MVP. | Q-017 |
| A-014 | Brevo (transactional email) and Scaleway/OVH (hosting) cover the needs within budget and act as GDPR processors under EU-hosted DPAs. | high | Check provider DPAs, data location and pricing tiers at definition. | Q-019 |
| A-015 | Mandatory MFA for every broker user will not block adoption by small, non-technical brokerages. | medium | Observe pilot onboarding: MFA setup completion and support requests. | Q-016 |

## Open questions
<!-- optional -->
| ID | Question | Blocks | Owner |
|---|---|---|---|
| Q-020 | Can a broker's client object to or unsubscribe from reminder emails, and how is that honoured? | NFR (GDPR) | owner — /ai-lab:define |
| Q-021 | What happens to a brokerage's data when it cancels (retention period, export, deletion)? | NFR (GDPR retention) | owner — /ai-lab:define |
| Q-022 | Does the 14-day trial require a card up front, and what happens at trial end? | brief (requirements) | owner — /ai-lab:define |

## Go / no-go
<!-- optional -->
<!-- Filled after the owner answers GATE-1: decision, conditions, date. -->
**Decision: Go with conditions** — GATE-1, 2026-10-16. Owner's words: "Agreed, conditions accepted."

Conditions (constraint candidates for the brief; `C-nn` IDs assigned in /ai-lab:define). All must hold before MVP coding starts:
1. Employment / client contracts do not block the project — met (Q-023).
2. KC-01 passes: ≥ 2 of the 5 contacts, including ≥ 1 pilot, sign a paid pre-order or LOI at €29/seat by 2026-11-13.
3. KC-02 passes: the lost-clients review names ≥ 5 clients lost or nearly lost to a missed or late renewal in the last 12 months, for the lines the pilots handle, by 2026-11-13.
4. Backlog estimated at ≤ 250 h by 2026-10-30, or v1 cut to the single-tenant pilot version (KC-04 kills above 300 h).
5. Legal review before the first real send, concierge test included (pilot DPA, reminder wording, objection handling); terms of sale and privacy notice before paid launch.

Validation order: 4-week concierge test with the pilots (November 2026) before coding; KC-03 and KC-05 apply as stop signals. If KC-01 or KC-02 fails, the project stops or changes through /ai-lab:change-request.
