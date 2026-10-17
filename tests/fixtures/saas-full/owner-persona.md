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
- Design round 1 (improvised, all recommended): runtime = one Spring Boot app in Docker Compose on one Scaleway server + managed PostgreSQL (A); code on private GitHub + GitHub Actions/Dependabot (A); MFA = TOTP app + recovery codes (A); Brevo fallback = second EU provider pre-configured, manual switch (A); staging = small, switched on when needed, seeded data only (A).
- Design round 2 (improvised, all recommended): operator support session = read + edit clients/policies/imports, no batch approval/users/settings/billing/export/closure (A); lost-MFA single Admin = operator reset after call-back to brokerage phone on record, logged (A); concierge mailer = Brevo free plan once C-12 check passes by 2026-10-30, Scaleway TEM script fallback (A); Brevo standby = Scaleway TEM (A); quarterly restore test = temporary DB in production project, deleted same day, NFR-039 notice (A).
- Design round 3 (improvised, all recommended): invalid/no-MX email on import → import policy with email empty, row flagged (A); pilot metrics via operator-console page with per-tenant counts only (A); past "to do" renewals stay on at-risk list (A); account-wide guard pauses client reminders only, system emails continue (A); secret scanning = gitleaks in Actions + pre-commit hook (A).
- Design round 4 (improvised, all recommended): unverified third-party facts recorded as assumptions A-017..A-023 with checks — accepted; cost-table gap (IPv4 + disk ≈ €5.55) kept in design.md until next change request (A); T-024 provider-account takeover → operating rule MFA on every provider account (A); T-025 misdirected reply-to → accept as low risk, new RISK (A).
- Design audit (design-audit-1, improvised, all recommended): fix all blocker/major findings in one revision pass (A); unknown-outcome send stays counted as reminded, "envoi incertain" (A); insurer/policy-type text ≤ 60 chars, no URLs/%/€, confirmed by legal (A); policy number optional on import with fallback duplicate key (A); bounce pause lifts when address value changed, complaint-as-objection question added to legal review (A).
- Design revision questions (improvised, all recommended): support mailbox = OVHcloud Email Pro, DPA checked at account opening (A); app emails every Admin on failed payment (A); approve GATE-3 with pending changes held in design, run change-request right after GATE-3 before planning (A).
- Design re-audit (design-audit-2, improvised): fix all findings in one revision pass, no third audit (A); hours added by design → "I don't know" (owner cannot estimate without an item breakdown).
- Design-added work estimate (Q-076, design, improvised): 1: 3, 2: 2, 3: 2, 4: 1.5, 5: 2, 6: 2, 7: 2, 8: 2, 9: 2, 10: 1, 11: 1.5, 12: 1, 13: 1.5, 14: 3, 15: 1, 16: 2, 17: 2, 18: 1, 19: 0.5, 20: 1, 21: 2, 22: 1, 23: 1, 24: 1, 25: 1, 26: 1, 27: 0.5, 28: 1, 29: 1.5, 30: 1.5, 31: 1, 32: 2, 33: 1, 34: 0.5, 35: 3, 36: 1.5, 37: 3, 38: 1, 39: 2, 40: 1 (= 61.5 h).
- KC-04 fired at 308.5 h (Q-077, design, improvised): hold GATE-3, run change-request now to re-scope, not stop (A).
- Re-scope (Q-078, change-request CR-001, improvised): C + B's commercial cuts — keep tenant isolation (RLS), MFA, audit logs, GDPR and security work untouched; cut/defer convenience first: R-023 weekly digest, TEM standby (row 14), pilot metrics page + operator CSV export (rows 9–10), M-04 review timing (row 15), R-019 self-service export screen (portability by operator on request), then per-seat Checkout/trial/read-only automation (R-017, R-018 automation, rows 24–26) → Stripe payment link for pilots; target ≤ 250 h.
- CR-001 round 2 (improvised): hours inside 247 h — R-023: 8; R-019 screen: 5; R-017 Checkout/Portal/seat sync: 24; R-018 automation + trial: 12; added payment-link + manual read-only switch: 3; added operator export: 3 (net 43 h); metrics by pilot Admin monthly counts + M-04 by observation (A); portability = scripted export on Admin's written request (A); 14-day free period as pilot term, manual read-only (A); accept RISK-002 residual without TEM standby (A); keep Operator support grants.
- CR-001 round 3 (improvised): last 2 h → defer NFR-034 10× scale target + load test to the self-serve CR (A); NFR-034 hours: 4 (→ ≈ 248 h).
- CR-001 audit-1 findings round 1 (improvised, all recommended): C-02/C-14 response clause "re-scope ≤ 250 h via CR or single-tenant fallback", KC-04 firing recorded in challenge.md (A); cut rows 4, 11, 27 with manual replacements (A); pilots only until self-serve CR triggered by KC-03 (A); new risk for dropped R-023 digest (A); metrics via audit-logged support access, export with call-back/encrypted/expiring delivery (A).
- CR-001 round 5 (improvised): fix audit #2/#6/#12 as recommended (A); Q-079/Q-085 hours = baseline hours, NFR-026 test separate (A); manual work h/month — billing 1, failed-payment checks 0.5, read-only/warnings/deletion 0.5, exports 0.5, metric reads 1, M-04 observation 2 (weeks 3–6), Admin list 0.25; numbers for manual rules = proposed set (A); Apply CR-001 (A).
- CR-001 audit-2 (improvised): fix all with the package, F5 per Q-088 — capped at 2 pilots if KC-03 fails (A); F3/F6 handled by hand, keep 248 h (A).
- Design resume after CR-001 (Q-098..Q-102, improvised): accept ADR-0002/0004/0007/0012 as recommended; pilot VAT via Stripe Tax Basic on payment links (A); billing starts at subscription even inside free period (A); app emails support on every Admin change (A); hours 41: 3, 42: 3, admin-email: 1.
