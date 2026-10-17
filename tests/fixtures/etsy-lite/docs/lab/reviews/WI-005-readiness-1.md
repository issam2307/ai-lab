---
id: WI-005-readiness-1
type: review
subject: WI-005
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-005

## Verdict
FAIL — this item has the `money` flag, so it gets Full treatment. The guard's behavior on a missing `data_dir`, a malformed `runs.csv`, and float values at the boundary is not recorded, and each could understate the month's spend. DoR R5 is open and not linked.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, risk | A missing `data_dir` is undecided (create or stop). Creating it silently on a typo resets the month total to €0 | /ai-lab:plan |
| 2 | major | S5, risk | A malformed header or a non-number cost in `runs.csv` is undecided. Skipping the row undercounts | /ai-lab:plan |
| 3 | major | S5, AC-1, AC-3 | The number type and CSV precision are not stated. A float sum can give 14.9999… and pass the guard | /ai-lab:plan |
| 4 | major | DoR R5 | R5 (backup, Q-030 "not sure") is open, and the item does not link R5, Q-030 or the Supersedes line | /ai-lab:plan; owner |
| 5 | minor | risk | The Rollback relies on a tag that will not exist yet. Revert the commit instead | /ai-lab:plan |
| 6 | minor | risk | Needs the owner's explicit approval of this item | owner at GATE-4 |

## Owner decision
Plan mode — approval at GATE-4.
