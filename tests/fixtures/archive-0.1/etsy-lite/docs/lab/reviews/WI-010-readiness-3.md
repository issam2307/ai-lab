---
id: WI-010-readiness-3
type: review
subject: WI-010
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-010#404564fe]
date: 2026-10-17
---

# readiness review — WI-010

## Verdict
CONCERNS — pass-2 findings #1–#4 are fixed and consistent with the Q-034 Supersedes line and WI-005 (the `write-error` row and its test, the fixture path independent of the current directory, the month-total line). Two behaviors on the paid path are still unstated.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S5, risk | The `write-error` path does not say whether `render(...)` (the billed draft's three blocks) is printed before the month total. Printing them lets the owner save a paid draft | /ai-lab:plan |
| 2 | minor | S5, risk | Nothing says what happens when the `runs.csv` append itself fails after a billed call or a provider error, for example while the file is open in Excel on `/mnt/c`. Today that gives a traceback, a billed call with no row and an undercounting guard: the same gap Q-034 closed for the draft write | owner question (like Q-034) |
| 3 | minor | DoD D9 | The literal `\|` in D9. **Fixed after this review** in quality.md § D9 searches | done |
| 4 | minor | risk | `money`, `external-party`: the owner must approve this item explicitly | owner at GATE-4 |

Invented decisions: whether the blocks are printed after a failed draft write; what happens when the log append fails after a billed call.

## Owner decision
Plan mode — approval at GATE-4.
