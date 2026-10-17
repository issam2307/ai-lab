---
id: CR-001-audit-2
type: review
subject: CR-001
kind: audit
verdict: CONCERNS
reviewer: ai-lab:gap-auditor
date: 2026-10-17
---

# audit review — CR-001 (re-audit, second and last pass)

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

Artifacts audited: CR-001@0.1, brief@2.0, nfr@2.0, risks@2.0, challenge@2.0 (drafts, after Q-086 – Q-095 were applied), CR-001-audit-1. lab_check: 0 errors; warnings: brief 154/150, design 531/220, ux 143/140, CR 105/80, 4 reopened.

## Verdict
CONCERNS — 0 blockers, 6 majors, 9 minors.

First-pass findings:
- Resolved: #1, #3, #5, #6 (A-027 pending), #7, #9, #10, #12.
- Partly resolved: #2 (CR rows), #4 (NFR-028 hours), #11 (two vague items).
- #8 is resolved in the brief but not in the CR.

Arithmetic verified:
- 308.5 − 60.5 = 248 h.
- Self-serve carry-over: 66.5 h (= 60.5 + 6).
- Design rows: 10.5 h.
- Operating cost: €51.03 + €30 Brevo cap = €81.03; 10× column €88.82.
- Margin: (320 − 248) / 21.5 ≈ 3.3 h/week.

## Findings
| # | Severity | Location | Finding | Fix |
|---|---|---|---|---|
| F1 | major | CR-001 Impact, Cost of change | Rows missing for NFR-006, NFR-007, NFR-016, NFR-032, Users and actors, A-027, the PCI row, the RISK-008 figures and the RISK-002 target. The NFR-028 row says "deferred" but NFR-028 was rewritten. Cost of change lists 43 h of deferrals; the brief says 66.5 h. RISK-014 and the 3.75 h/month are missing. Wording flagged as vague in the first pass is still there. | Add rows; align with brief Scope. |
| F2 | major | R-017, C-16, NFR-015, NFR-028 | A cancellation in the Stripe portal is never detected (no webhooks; the check covers failed payments only). Portal options are unstated and could conflict with seats set by hand (C-16). | Twice-weekly check covers cancellations, with a maximum delay; portal set to cancel at period end, no quantity changes. |
| F3 | major | NFR-015, R-020 | The deletion test needs a paid-through date the app does not hold. "30 days" has no reference point. A late R-019 request could be delivered after deletion. | Record the paid-through date; "30 days after closure"; deletion waits for open R-019 requests. |
| F4 | major | Scope, C-02, C-06, KC-04, RISK-008, RISK-014 | The self-serve CR (66.5 h + R-001) can start inside the coding window (≈ 72 h spare). Reinstating R-023 (8 h) under RISK-014 breaks the 2 h margin. | Self-serve CR built after 2027-04-30, or re-baseline C-06 and KC-04; a RISK-014 reinstatement cuts ≥ 6 h elsewhere. |
| F5 | major | Scope, C-01, M-07, G-04 | If KC-03 fails, no brokerage beyond the 2 pilots can ever be billed: G-04 and M-07 are capped at 2. | Owner decides; state it. |
| F6 | major | C-11, NFR-038, NFR-007 | Operator billing changes made in the Stripe dashboard are not audit-logged or visible to Admins. | Manual audit event per change, or a stated exclusion. |
| F7 | minor | NFR-001 | "Only under NFR-038" contradicts the NFR-039 data-return export. | Add "or NFR-039". |
| F8 | minor | RISK-014 | Trigger starts before M-01's target (pilot month 2). | Trigger from pilot month 2. |
| F9 | minor | NFR-028, Scope | NFR-028 placed in R-018's 12 h by inference. | Owner confirms. |
| F10 | minor | R-022, C-09, Stripe dependency row | Free-period tracking: no check frequency, no maximum delay, no source for the first sign-in date. "Manual invoice in an outage" has no trigger. | Add frequency, source and trigger. |
| F11 | minor | RISK-006 | Still says 247 h. | 248 h. |
| F12 | minor | nfr Operating cost rows | Cite draft design.md and A-021. | Cite the Scaleway pricing URLs. |
| F13 | minor | M-01, M-03, M-05, M-08 | No fallback when an Admin gives no grant; M-03 feeds KC-05. | State the fallback. |
| F14 | minor | CR design-revision row | Missing: the NFR-030 Admin list (personal data, retention, threat row), the owner-workload figure (TEM test send now moot), the "Admin-contact copies" cost line, the NFR-016 export target, and the call-back phone source. | Add to the design hand-off. |
| F15 | minor | RISK-002, NFR-037, C-12 | The ≤ 5-day switch must include the DPA and the C-12 checks; no cost line. | State it. |

## Owner decisions proposed by the auditor
1. KC-03 fails (F5): (a) pilots only, G-04 / M-07 capped at 2; (b) operator-onboarded payment-link brokerages up to a cap (auditor's recommendation).
2. Self-serve CR timing (F4): (a) after the 2027-04-30 launch (recommended); (b) before, re-baselining C-06 and KC-04. A RISK-014 reinstatement cuts elsewhere (recommended).
3. Cancellations (F2): (a) twice-weekly check plus portal settings (recommended); (b) cancellation disabled in the portal.
4. Stripe-dashboard actions (F6): (a) manual audit events (recommended); (b) exclusion.
5. Deletion date (F3): (a) record the paid-through date; deletion waits for exports (recommended); (b) manual check.
