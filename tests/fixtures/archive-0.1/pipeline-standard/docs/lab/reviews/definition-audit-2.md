---
id: definition-audit-2
type: review
subject: 2-definition
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
basis: []
date: 2026-10-17
---

# audit review — 2-definition

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only.
     Readiness records: set `basis` to the output of `lab_check.py basis <WI>` at review time — the JIT check compares it. -->

Artifacts audited: brief@0.1, nfr@0.1, risks@0.1 after the definition-audit-1 fixes (pass 2 of 2 — no third pass at this gate). lab_check at audit time: 0 errors, 0 warnings.

## Verdict
FAIL: 1 blocker (stale copies of the old 30-min threshold after the KC-01 supersede) and 4 majors. From pass 1, #1, #3–#16 and #18–#24 are resolved; #2 and #17 are partly resolved (findings 1 and 11 below).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | risks RISK-002 trigger; brief G-01, A-001, Problem and value | After the KC-01 supersede (Q-030), RISK-002's trigger and G-01, A-001 and the problem statement still give a fixed 30 min; a reset target would set off RISK-002 falsely, and a reset M-01 could no longer show G-01 is met. | define |
| 2 | major | nfr NFR-004, NFR-031; brief R-004, M-09 | A names-list spelling fix after recognition is a replacement, which NFR-031 forbids. NFR-004's exact-match check can't find misspellings. If corrections land in the raw transcript, M-09 measures the wrong thing. | define |
| 3 | major | brief M-02; nfr NFR-003; KC-02 | Timing the show-notes edit on one held-out episode after every tuning attempt turns it into tuning data, and familiarity cuts the edit time. | define |
| 4 | major | brief A-013, M-07, R-013, R-009; RISK-011; C-17 | Volume 1 re-processing needs about 12 fresh reviews (at least 6 h), which A-013, M-07 and RISK-011 don't count. The manual store setup, the waitlist setup and the BnF deposit have no hours against C-03. | define |
| 5 | major | brief C-17; RISK-015, RISK-022; nfr N/A accessibility | "Legal readings checked" names no checker, method, pass result or cost (C-13). Reading 5 (accessibility exemption) has no cautious default. | define |
| 6 | minor | brief M-09; C-15; RISK-023 | Counting method unspecified (how name/date/number errors are separated from filler and punctuation differences); target set after seeing 2 of the 4 held-out episodes; no action when M-09 is above target. | define |
| 7 | minor | brief M-06; NFR-034; C-13; third-party table | No source that the waitlist consent box and unsubscribe are free on the owner's Shopify plan; waitlist/email tool missing from the third-party table. | define |
| 8 | minor | brief R-018; nfr NFR-005 vs R-008 | R-018 and NFR-005 don't say they drop with the show notes. | define |
| 9 | minor | brief R-003 | Every date and number gets flagged, since none is ever in the names list; state whether intended. | define |
| 10 | minor | risks RISK-020 vs NFR-010 | RISK-020 lists a narrower backup scope than NFR-010. | define |
| 11 | minor | risks intro paragraph 1 | Still says every row is `mitigate` and none is `accept`. | define |
| 12 | minor | brief Non-goals, C-16 vs challenge Alternatives | The change from a pre-sold, hand-laid-out Volume 1 to a free waitlist and a pipeline-built book has no Supersedes line. | define |
| 13 | minor | brief M-10 | Doesn't say whether VAT is excluded. | define |
| 14 | minor | nfr (input rights — trademarks) | No NFR, risk or N/A line for trademarks. | define |

## Per criterion
<!-- optional -->
| Criterion | Result (MET / NOT MET / NO EVIDENCE · PASS / FAIL) | Evidence |
|---|---|---|
| Pass-1 findings resolved | FAIL | #2 and #17 partly resolved (findings 1, 11) |
| Coverage — every universal and profile line | FAIL | Trademarks missing (finding 14); every other line covered or n-a justified |

## Owner decision
2026-10-17 — owner's decision (Q-035): "Fix now - apply all of the above, then open GATE-2. I confirm the Supersedes line for the challenge's Volume 1 (free waitlist, pipeline-built book)." All 14 findings fixed in brief, nfr and risks the same day (Shopify Messaging free allowance verified on its official help page for #7). GATE-2 opened without a third pass, as gate-procedure step 2 allows.
