---
id: WI-003-readiness-2
type: review
subject: WI-003
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0002@1.0, ADR-0003@1.0, brief@2.0, design@2.0, onboarding@1.0, quality@1.0, WI-003#d37e6cbd]
date: 2026-10-17
---

# readiness review — WI-003

## Verdict
CONCERNS — deliverable, and the CR-001 figures check by hand (3856 / 876 / 0 and 3791 / 2240 / −1; TOTAL `13 76.47 -1 31.16` with one empty `kdp` cell), but the AC-4 verify cannot prove its claim and the mixed-month render path has no AC.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | WI-003 AC-4 | `git diff --stat tests/test_salesbook.py` compares to the working tree only; it prints nothing even if a commit changed the file. Use `git diff --stat v0.3.0 -- tests/test_salesbook.py` (D14), as WI-005 does | planner revise (CR-001) |
| 2 | minor | WI-003 Verification 2 | The `.pyc` and `test_salesbook.py` checks use `git diff --cached`, unlike D14/D16, and miss earlier commits | planner revise (CR-001) |
| 3 | minor | WI-003 AC-2/AC-3 | No AC covers a month mixing KDP with Etsy/Shopify, where an Etsy row prints `0` under `refunded units` but an empty royalty cell (design § Summarize and render); add one mixed-row assertion | planner revise (CR-001) |
| 4 | minor | WI-003 Context (`UnknownRows`) | The `UnknownRows` message content is recorded but not its format; if WI-004 asserts the text, one item is reworked | `/ai-lab:change-request` (pre-existing, outside CR-001) |
| 5 | minor | WI-003 Context (brief, design, WI-005) | brief 2.0 and design 2.0 are `draft` and WI-005 must be accepted first: a start condition | CR-001 gate |

Invented decisions: the exact wording of the `UnknownRows` message (content recorded, format not).

## Owner decision
Findings 1–3 sent back to the planner within CR-001; re-review follows as WI-003-readiness-3.
