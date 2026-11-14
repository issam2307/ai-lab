---
id: brief-challenge-1
type: review
subject: brief
kind: challenge
verdict: CONCERNS
reviewer: ai-lab:idea-challenger
date: 2026-10-16
---

# challenge review — brief

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

## Verdict
CONCERNS (challenger verdict: go-with-conditions). The bet survives GATE-1, but the brief builds more than the evidence supports and its metrics can go green while the goals fail.

Bet summary: who has the problem — independent brokerages, led by business-line books (Q-027), 2 LOIs (Q-025). Cost today in euros — not established (9 losses, no premium, cause or brokerage split). Why now — not established; the one dated change (L113-15-2-1) cuts against the bet. Unit economics sound (≤ €72/month tools, Stripe ≈ 2.5% of billing).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | A-005, C-02, Q-025 | The 235 h estimate predates nfr.md (35 NFRs: audit log, rate limits, session revocation, 10× load test, fault injection, Stripe test clocks, WCAG CI, breach rehearsal, restore tests, second email provider); e-invoicing is outside it (RISK-006). | Re-estimate brief + nfr before GATE-2; apply C-02 to the result (proposed stop signal: re-estimate > 250 h). |
| 2 | major | A-001, A-016, Q-025; gate-1-discovery-1.md | GATE-1 condition 3 required ≥ 5 losses "for the lines the pilots handle"; the brief reports 9 across all 5 contacts, no split by brokerage, line or cause. KC-01/KC-02 rest on an owner note, no filed record. An informational email may not prevent losses caused by late re-quoting, price or mid-term cancellation. | Split the 9 losses by brokerage, line and cause by 2026-11-13; add a stop signal on the split. |
| 3 | major | M-01, M-02, M-05, G-02 | M-01 counts "reminder sent" as acted on and ignores policies never imported; M-02 compares 9 losses across 5 contacts with 0 at 2 brokerages; M-05's denominator excludes rows lacking a date or email; G-02 has no delivered-rate metric. | Re-baseline M-02 on the LOI brokerages; M-01 = renewal passed with no renewed/lost outcome; M-05 on total policies (with a < 70% stop signal); add a delivery metric. |
| 4 | major | KC-05, M-01–M-06, Q-004, Q-025 | "Pilot" is undefined since the LOIs: one original pilot did not sign, the second LOI brokerage was not a pilot. | Define the pilot set. |
| 5 | major | R-001, R-017, R-018, M-07, C-01 | Self-serve signup, trial and deletion rules serve scaled revenue whose target (M-07) is set only on 2026-12-11, after coding starts; the riskiest assumptions are testable with pilot-facing requirements alone. | Move self-serve to "should", build after KC-03 — or owner accepts the risk explicitly. |
| 6 | major | C-03, Q-025, RISK-003/005/012 | The €1,200 legal review must cover DPA, wording, objection, L511-1, RISK-003 per line, 2027 invoice mentions, concierge mailer terms, terms of sale, privacy notice; coverage unrecorded; first-send items due in 17 days. A slip moves C-01 and C-06. | Record review date and covered items; tie C-01/C-06 to it. |
| 7 | minor | brief.md#non-goals, C-02 | Non-goals call the single-tenant version "rejected" while C-02 keeps it as the live fallback. | Reword the non-goal. |
| 8 | minor | NFR-021, RISK-006 | E-invoicing due 2027-09-01 (4 months after launch) has no hours or cost and competes with selling for the same 15 h/week. | Budget hours/cost in RISK-006. |
| 9 | minor | C-05, RISK-008 | Coding start → 2027-04-30 ≈ 21.5 weeks ≈ 320 h; 235 h build leaves ≈ 4 h/week for demos, pilots, support, legal and holidays; RISK-008 trigger (> 5 h/week sales) already breaks the date. | Log hours by category during the concierge test. |
| 10 | minor | challenge.md competitor scan | Renewal and due-date reminders are described as a standard broker-suite feature ([La Fabrique du Net](https://www.lafabriquedunet.fr/logiciels/productivite/crm/crm-assurance), search snippet, page 403) — the gap narrows to simplicity at the same price. | Note in positioning; no brief change. |

Alternatives raised: don't build (if < 5 of the 9 losses are timing misses at LOI brokerages, or KC-05 fails); buy / use existing; single-tenant pilot version (re-estimate > 250 h or KC-03 fails); multi-tenant MVP without self-serve (operator onboarding until M-07 is set).

Proposed kill criteria (numbered 7–10 by the challenger): (7) cause/brokerage split of the 9 losses, 2026-11-13; (8) re-estimate > 250 h → fallback, GATE-2; (9) < 70% of a pilot's policies with date and email, 2026-11-30; (10) L113-15-2-1 decree published and multirisque pro > half of losses → change-request, monthly check. Because challenge.md is approved, accepted ones are recorded as constraints C-13, C-14, C-15 in the brief; (10) is covered by the RISK-003 trigger.

## Owner decision
<!-- Filled by the skill after asking: decision, owner's words, date. -->
2026-10-16 — findings 1–5 accepted and applied:
- #1: re-estimated with nfr.md at 248 h — "Under 250, so multi-tenant stays." (Q-034, C-02, C-14).
- #4: pilots = the 2 LOI brokerages, second joins the concierge test (Q-035).
- #2: losses split by brokerage, line and cause by 2026-11-13, stop signal C-13 (Q-036).
- #5: self-serve R-001 moved to "should", built after KC-03; operator onboarding R-022 added (Q-037).
- #3: M-01, M-02, M-05 redefined, M-08 added, stop signal C-15 (Q-038).
- #7: fixed — the non-goal now names the single-tenant version as the live C-02 fallback.
- #8: RISK-006 now states the timing and the competition for the same hours; cost and hours are budgeted when the platform is chosen.
- #9: RISK-008 updated (249 h, ≈ 3.3 h/week left).
- #10: no brief change (positioning note).
- #6: legal coverage recorded in C-03: first engagement €1,200, first-send items by 2026-10-30; second engagement ≈ €800 before paid launch; slip moves C-01 and C-06 together (Q-046).
