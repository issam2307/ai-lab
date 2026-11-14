---
id: definition-audit-2
type: review
subject: brief
kind: audit
verdict: CONCERNS
reviewer: ai-lab:gap-auditor
date: 2026-10-16
---

# audit review — brief

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

## Verdict
CONCERNS (second and final pass for GATE-2). Both definition-audit-1 blockers are fixed; there are no new blockers, 7 majors and 5 minors. The brief stays out of in-review until Q-017 is resolved. Fixes from audit-1 checked: #1–#5, #7–#13, #15 and #16 fixed; #6 and #14 only partly fixed (see #7 and #8 below).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | R-004 vs C-01, R-003 | The build rests on cause 3 (template reformatting), yet the chat project already had the template and still needed ~7 min of reformatting. R-004 does not say whether the tool or the model lays out the template, and has no verification | /ai-lab:define |
| 2 | major | Test results, C-01, Non-goals; GATE-1 conditions 1, 3, 4 | Test rows have no dates or listing references, so the order GATE-1 requires cannot be checked. Nothing says what happens if Q-017 fails: KC-02 would then say "do not build" | /ai-lab:define |
| 3 | major | G-03 / M-06 | ≥ 50 min/month is exactly 10 × (14 − 9), so it fails in low-volume months even when M-01 passes. No response is defined for a miss | /ai-lab:define |
| 4 | major | R-011 (must) vs R-008 (should) | The €15 guard depends on a log that is only a should; the logged estimate is never reconciled with the provider bill (possibly in another currency) | /ai-lab:define |
| 5 | major | M-03, R-001, R-006 | M-03 relies on undocumented Etsy form behaviour (rejects or truncates? accepts 12 tags? does a comma paste split?). Unclear whether a flagged draft the owner fixed counts as an error | /ai-lab:define |
| 6 | major | RISK-001, C-08, Scope | No rule for when the 16–24 h cap is hit; "R-009 fits" has no estimate; R-011 and R-012 were added | /ai-lab:define |
| 7 | major | NFR-001, R-012 | Misleading claims: nothing stops a draft from stating facts (page count, sizes, format, compatibility) that are absent from notes.txt or the PDF. Etsy Seller Policy on representing items | /ai-lab:define |
| 8 | minor | M-02, M-04 | The measurement window is unstated; no action when M-02 is 7–8; M-04 target rests on a single listing | /ai-lab:define |
| 9 | minor | C-10, Q-012 | No check-by date; one trial listing is compared with a median of two; tags may not be covered; no rule if the feature is unavailable | /ai-lab:define |
| 10 | minor | NFR-007 | Assumes a backup exists; the provider-terms check does not cover output ownership | /ai-lab:design |
| 11 | minor | G-02 | "No per-listing setup" has no metric | /ai-lab:define |
| 12 | minor | NFR-006 | "Typical folder" is not defined | /ai-lab:define |

## Per criterion
<!-- optional -->
| Criterion | Result (MET / NOT MET / NO EVIDENCE · PASS / FAIL) | Evidence |
|---|---|---|
| Universal checklist (13 lines) | PASS | all covered or n-a justified; legal/platform partial (#7), data partial (#10) |
| Automation checklist (7 lines) | PASS | prohibited practices partial (#7) |

## Owner decision
<!-- Filled by the skill after asking: decision, owner's words, date. -->
**Fix now, and open the gate without a third pass**: owner, 2026-10-16, round 3, answer "2. a)". All 12 findings applied to brief.md:
- #1: R-004 (the tool fixes the layout).
- #2: Test results order and the revert line in C-01.
- #3: M-06 (≥ 5 min average, with a two-month response).
- #4: R-008 is now a must; NFR-003 reconciles the log with the bill.
- #5: M-03 and C-09.
- #6: C-08 at-cap rule.
- #7: R-013, NFR-001.
- #8: the window and the 7–8 band.
- #9: C-10.
- #10: NFR-007.
- #11: M-07.
- #12: NFR-006.

Q-017 answered: all tests on 2026-10-16, list first; the "2026-10-17" date was a slip.
