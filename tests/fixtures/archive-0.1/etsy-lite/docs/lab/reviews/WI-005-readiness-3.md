---
id: WI-005-readiness-3
type: review
subject: WI-005
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-005#1d379feb]
date: 2026-10-17
---

# readiness review — WI-005

## Verdict
CONCERNS — the text is complete. The Q-031 reference, the `write-error` row counting toward the guard, and the new AC-3 case are consistent with the Q-034 Supersedes line and WI-010. The item waits on DoR R5 and on the owner's approval of a `money` item.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | DoR R5 | Q-031: no backup exists yet, and OneDrive sync is only planned. R5 is open until the owner confirms that the backup covers the product folders and `data_dir` | owner confirms, recorded under Q-031; else `/ai-lab:change-request` |
| 2 | minor | risk | The `money` flag needs the owner's explicit approval | owner at GATE-4 |

Invented decisions: none.

## Owner decision
Plan mode — approval at GATE-4.
