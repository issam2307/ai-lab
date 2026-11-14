---
id: CR-001
type: change-request
status: approved
version: 1.0
depends_on: [brief, nfr, risks, challenge, design]
last_updated: 2026-10-17
---

# CR-001: Re-scope the MVP back under the C-02 ceiling (≤ 250 h)

## Change
Requested by the owner on 2026-10-17 (Q-077), during design, before GATE-3. The owner estimated the design-added work at 61.5 h (design.md Q-076), which made the backlog 247 + 61.5 = 308.5 h. That broke C-02 (≤ 250 h) and fired KC-04 (> 300 h). The owner chose to re-scope, not stop.

The multi-tenant MVP stays, for the 2 pilots only. Tenant isolation, MFA, audit, GDPR, security and Operator support grants are kept. Convenience features and commercial automation are cut or deferred (Q-078 – Q-085): [Cuts](#cuts-q-078--q-085) remove 60.5 h, so the backlog is **248 h**, 2 h under C-02. Audit responses: Q-086 – Q-097.

The CR also applies the changes the design held back (design.md → Pending changes, Q-072):
- T-025 as RISK-013;
- the RISK-011 provider-account rule;
- R-010, NFR-023 and NFR-027 wording (Q-062, Q-065, Q-068, Q-071);
- NFR-036 support-mail retention;
- NFR-037 and Operating cost for OVHcloud, IPv4, volume and second-region objects (Q-066, Q-074).

Two held changes become moot: the M-04 wording (row 15 cut) and the C-09 48-hour note (row 24 cut).

## Kind
scope · requirement · NFR

## Impact
<!-- From `lab_check.py impact C-02 KC-04 A-005 C-14 RISK-008 R-010 NFR-023 NFR-027 NFR-036 NFR-037 M-04 C-09 RISK-011`, reviewed against Q-078 – Q-097 and CR-001-audit-1/-2. -->
| Artifact / ID | Impact | Action |
|---|---|---|
| brief: C-01, C-02, C-14, A-005 | C-02 and C-14: re-scope through change-request or the single-tenant fallback; estimate history to 248 h (Q-086). C-01: if KC-03 fails, G-04 and M-07 are capped at the 2 pilots (Q-096). | edit (brief 2.0) |
| brief: Scope, R-001 | Pilots only; self-serve CR triggered by KC-03, built after 2027-04-30 against its own budget, carrying 66.5 h + R-001 (Q-088, Q-096) | edit |
| brief: Users and actors | Admin pays by payment link and requests exports; Operator handles pilot billing by hand and runs verified exports | edit |
| brief: R-017, C-09, C-16 | Payment link per pilot; no-code portal set to cancel at period end, no quantity changes; seats set by hand; cancellations detected within 4 days (Q-079, Q-096) | edit |
| brief: R-018, R-022 | Read-only switch by hand 7 days after the first failed payment, or at most 4 days after a free period ends unpaid (start date from the audit log); D-7 and D-1 warnings by hand (Q-082, Q-094, Q-096) | edit |
| brief: R-019, C-11 | Operator export after a call-back, under tenant context, encrypted, audited, within 5 business days. Stripe-dashboard billing changes are emailed to the Admins the same day (Q-090, Q-097). | edit |
| brief: R-020 | Deletion date: the later of +30 days and the Stripe paid-through date; open exports are checked first; recorded in the support log (Q-087, Q-097) | edit |
| brief: R-023 | Deferred: must → could (Q-079) | edit |
| brief: R-010 | Held wording (Q-065, Q-068) | edit |
| brief: M-01, M-03 – M-08 | Read under a support grant (no grant = KC-05 miss for M-03, "not measured" otherwise); M-04 from ≥ 5 observed batches; M-06 and M-07 from payment-link subscriptions (Q-090, Q-096) | edit |
| brief: A-027 (new) | Payment links assumed SAQ A, confirmed with Stripe before the first pilot invoice (Q-091) | edit |
| nfr: NFR-001, NFR-006, NFR-007, NFR-038, NFR-039 | Operator data-return export path; Member and Operator role limits; audit of Operator exports, read-only switches and deletion dates; Stripe-dashboard changes emailed to Admins (Q-090, Q-097) | edit (nfr 2.0) |
| nfr: NFR-015, NFR-016 | Manual deletion date and checks; Operator export script ≤ 2 min (Q-087, Q-097) | edit |
| nfr: NFR-020, NFR-022, PCI compliance row | Overseas-VAT check at tenant creation; payment-link invoices reviewed by legal; card data only on Stripe-hosted pages, SAQ A per A-027 | edit |
| nfr: NFR-028 | Rewritten for the pilot phase: no webhooks; twice-weekly check of failed payments, cancellations and free-period ends (≤ 4 days to detect); webhooks and reconciliation deferred | edit |
| nfr: NFR-030 | Admin list in the support mailbox; outage-notice test before launch (Q-087) | edit |
| nfr: NFR-032, NFR-034 | NFR-032: no standby provider, design costs folded in. NFR-034: deferred to the self-serve CR; NFR-026's load test stays (Q-084, Q-092). | edit |
| nfr: NFR-023, NFR-027, NFR-036, NFR-037 | Held wording (Q-062, Q-065, Q-068, Q-071, Q-074) | edit |
| nfr: Operating cost, dependency table | ≈ €81.03/month (€88.82 at 10×), Scaleway URLs cited; Brevo row without a standby; Stripe row with the twice-weekly check and the manual-invoice trigger | edit |
| risks: RISK-002 | No standby. Switch target ≤ 5 business days, including the DPA and C-12 checks. Larger residual accepted (Q-083, Q-094). | edit (risks 2.0) |
| risks: RISK-006, RISK-008 | 248 h. RISK-008: ≈ 3.3 h/week spare, recurring operations ≈ 8.5 h/month (Q-093) | edit |
| risks: RISK-011, RISK-013, RISK-014 | RISK-011: provider-account rule (Q-067a). RISK-013: T-025, accepted (Q-067b). RISK-014: no digest; trigger M-01 > 0 from pilot month 2; reinstating R-023 cuts ≥ 6 h first (Q-089, Q-096). | edit |
| challenge: A-005, alternatives, KC-04 | KC-04 firing at 308.5 h and the re-scope to 248 h recorded; threshold unchanged (Q-086) | edit (challenge 2.0) |
| discovery: condition 4 | 248 h meets it as written | no change |
| design, ux, threat-model, ADR-0001 – ADR-0011 (draft) | Revised by the solution-architect in /ai-lab:design step 4. Not reopened, because they are drafts of the current phase. Revision list in [Design hand-off](#design-hand-off). | revised in /ai-lab:design |

## Design hand-off
**Remove:**
- design-added rows 4, 9–11, 14, 15 and 24–27;
- the NFR-034 10× load test (NFR-026's stays).

**Add:**
- Operator export script (R-019, NFR-016 ≤ 2 min, NFR-039). The call-back goes to the phone recorded for the brokerage.
- Manual read-only switch, Operator-set deletion date, and the Stripe-dashboard change email to Admins.
- Payment-link billing with the no-code portal settings.
- NFR-030 Admin list in the OVHcloud mailbox: personal data, 12-month retention and a threat row.

**Revise:**
- ADR-0002 (Stripe resolution, `admin_contact`);
- ADR-0005 (no standby; A-019 and A-023 moot);
- ADR-0006 (payment link, portal);
- ADR-0009 (`contacts-copy`; "Admin-contact copies" cost line);
- ADR-0010 (TEM concierge fallback);
- ADR-0011 (outage procedure);
- threat rows T-012, T-020, T-023, T-031, T-038, T-055, T-056;
- owner workload: 4.75 h/month included a TEM test send, now moot. Add CR-001's 3.75 h/month.

**Finally:**
- Mark "Pending changes to approved artifacts" as applied by CR-001.
- The owner re-estimates against 248 h before GATE-3.

## Work in flight
| Item | Execution state | Decision |
|---|---|---|
| — | No work items exist yet (phase 3-design) | — |

## Gates to re-run
- The CR-001 gate re-approves brief, nfr, risks and challenge at 2.0.
- GATE-3 is still pending, after the design revision.

## Cost of change
- **Items:** none (no backlog yet).
- **Effort:** −60.5 h, from 308.5 h to 248 h (2 h margin under C-02).
- **Deferred to the self-serve CR:** 66.5 h, plus R-001, built after 2027-04-30 (brief Scope).
- **Risks:** RISK-013 and RISK-014 added; RISK-002 residual grows (accepted); A-027 to verify.
- **Owner manual work:** +3.75 h/month, plus 2 h/month in pilot weeks 3–6. Total recurring operations ≈ 8.5 h/month.

## Cuts (Q-078 – Q-085)
Hours: design rows use the owner's Q-076 figures; requirement hours come from Q-079 and Q-085, confirmed as baseline hours (Q-092).

| # | Cut / deferral | IDs | h |
|---|---|---|---|
| 1 | TEM standby | row 14; Q-055, Q-057 | 3 |
| 2 | Pilot metrics page, `operator-snapshots` job | row 9; Q-064 | 2 |
| 3 | `admin_contact` table, operator CSV export | row 10 | 1 |
| 4 | M-04 review timing | row 15 | 1 |
| 5 | Late-trial Checkout path; billing-address re-check; failed-payment email to Admins | rows 24–26; Q-073 | 3 |
| 6 | Stripe webhook tenant resolution; `contacts-copy` job; closure date by period end (Q-087) | rows 4, 11, 27 | 3.5 |
| 7 | R-023 weekly digest | R-023 | 8 |
| 8 | R-019 self-service export screen | R-019 | 5 |
| 9 | Per-seat Checkout, Customer Portal, seat sync | R-017 | 24 |
| 10 | R-018 automation and trial logic (NFR-028 webhooks taken as inside rows 9–10; otherwise 248 h is an upper bound) | R-018, C-09 | 12 |
| 11 | 10× scale target and load test | NFR-034 | 4 |
| 12 | Added: payment-link setup, manual read-only switch | Q-082 | −3 |
| 13 | Added: scripted operator export | Q-081 | −3 |
| | **Total removed** | | **60.5** → 308.5 − 60.5 = **248 h** |

## Open questions
| ID | Question | Answer / status | Date |
|---|---|---|---|
| Q-078 | How does the MVP get back to ≤ 250 h (C-02, KC-04)? | Option C combined with option B's commercial cuts. Owner: "keep tenant isolation (RLS), MFA, audit logs, GDPR (objection, erasure, retention/deletion, privacy journal) and security rows untouched; cut or defer convenience first: R-023 weekly digest, TEM standby (row 14), pilot metrics page and operator CSV export (rows 9–10), M-04 review timing (row 15), R-019 self-service export screen (portability handled by the operator on request), then per-seat Checkout/trial/read-only automation (R-017, R-018 automation, rows 24–26) replaced by a Stripe payment link for the pilots — list the IDs with their hours so I can confirm we land ≤ 250 h." | 2026-10-17 |
| Q-079 | Hours of the requirement-level cuts and of the replacements | "R-023: 8; R-019 screen: 5; R-017 Checkout/Portal/seat sync: 24; R-018 automation + trial: 12; added — payment-link setup + manual read-only switch: 3; added — operator export: 3 (my rough figures; net 43 h)." Support grants: "keep them (security)." | 2026-10-17 |
| Q-080 | Pilot metrics without rows 9 and 15 | Pilot Admins report the counts monthly from the app's screens; the owner times M-04 by observing review sessions in weeks 3–6. (Collection method superseded by Q-090.) | 2026-10-17 |
| Q-081 | Portability by the operator vs C-11 and NFR-039 | Scripted per-tenant CSV export through infrastructure access on an Admin's written request; "data-return requests" added as a purpose; logged and reported to the Admins. (Procedure tightened by Q-090.) | 2026-10-17 |
| Q-082 | What replaces R-018 and the C-09 trial for the pilots | 14-day free period kept as a pilot-agreement term tracked by the owner; manual, audit-logged read-only switch by the Operator; manual warnings and deletion under NFR-015. | 2026-10-17 |
| Q-083 | RISK-002 residual without the TEM standby | Accepted: "accept; the standby comes back with the self-serve CR." | 2026-10-17 |
| Q-084 | Which further cut covers the last 2 h? | Defer NFR-034's 10× scale target and load test to the self-serve CR. | 2026-10-17 |
| Q-085 | Hours saved by the Q-084 cut | "NFR-034: 4" | 2026-10-17 |
| Q-086 | CR-001-audit-1 #1: C-02 response clause and KC-04 record | C-02 and C-14 read "re-scope to ≤ 250 h through change-request, or single-tenant fallback"; challenge.md 2.0 records KC-04 fired at 308.5 h on 2026-10-17 and re-scoped to 248 h by CR-001 before the 2026-10-30 check; threshold unchanged. | 2026-10-17 |
| Q-087 | CR-001-audit-1 #3: rows 4, 11, 27 | Cut all three with manual replacements: NFR-030 pilot-Admin list kept in the support mailbox, updated on R-002 changes, one outage-notice test before launch; R-020 / NFR-015 deletion date set by hand; no Stripe webhook endpoint. | 2026-10-17 |
| Q-088 | CR-001-audit-1 #8: self-serve CR trigger, non-pilot payment | Pilots only until the self-serve CR; trigger KC-03 passing (2026-12-11); estimated outside C-02 like R-001, carrying every deferred item with its hours. | 2026-10-17 |
| Q-089 | CR-001-audit-1 #7: G-01 without R-023 | New risk RISK-014 "users don't open the at-risk list"; trigger M-01 > 0 in a pilot month; response reinstate R-023 through change-request. | 2026-10-17 |
| Q-090 | CR-001-audit-1 #5, #9: metrics collection and export authorization | Counts read by the Operator under a short, audit-logged support grant (weekly in pilot weeks 3–6 for M-03, monthly otherwise); M-04 timed on ≥ 5 observed batches per pilot. Exports: call-back to the recorded phone (as Q-061), script under tenant context with a cross-tenant test, encrypted file through export storage with 7-day expiry (NFR-040), tenant audit event, response within 5 business days. | 2026-10-17 |
| Q-091 | CR-001-audit-1 #2, #6, #12 | Fix all three as the auditor recommends. Stripe sources checked 2026-10-17: Payment Links are Stripe-hosted, support subscriptions, adjustable quantities, Smart Retries and Stripe Tax; the no-code portal covers card updates, invoices and cancellation; SAQ A for Payment Links not stated → A-027. | 2026-10-17 |
| Q-092 | CR-001-audit-1 #4: are the cut hours baseline hours; does the 1× NFR-026 load test stay? | "Yes to both: they're my estimates of the baseline hours for those items, and NFR-026's test is budgeted separately." | 2026-10-17 |
| Q-093 | CR-001-audit-1 #10: owner hours per month for the new manual work | "billing and seat counts: 1; failed-payment checks: 0.5; read-only, warnings and deletion: 0.5; exports: 0.5; metric reads: 1; M-04 observation (weeks 3–6 only): 2; Admin list upkeep: 0.25" — 3.75 h/month ongoing (+2 h/month in pilot weeks 3–6); with the design's 4.75 h/month ≈ 8.5 h/month. | 2026-10-17 |
| Q-094 | CR-001-audit-1 #11: numbers | Read-only 7 days after the first failed payment (as Q-033); D-7 and D-1 deletion warnings by hand from the support mailbox; Stripe checked twice a week; RISK-002 target ≤ 5 business days (owner's target, not verified). | 2026-10-17 |
| Q-095 | Apply CR-001 as scoped? | "A — Apply." | 2026-10-17 |
| Q-096 | CR-001-audit-2, all remaining findings F1–F15 | "A — fix all now with that package, F5 as I chose in Q-088." Package: F1 CR aligned; F2 twice-weekly check covers cancellations (≤ 4 days), portal cancel-at-period-end, no quantity changes; F4 self-serve CR after 2027-04-30, R-023 reinstatement cuts ≥ 6 h first; F5 C-01 states G-04 / M-07 capped at the 2 pilots if KC-03 fails; F7–F15 as the auditor recommends (F13: no grant in a pilot week = KC-05 miss). | 2026-10-17 |
| Q-097 | F3 and F6: build or by hand? | "A — handle both by hand, keep 248 h." F3: paid-through date read in Stripe and open R-019 requests checked before setting a deletion date, recorded in the support log; deletion waits for open exports. F6: Stripe-dashboard billing changes emailed the same day to the brokerage's Admins from the support mailbox. | 2026-10-17 |
