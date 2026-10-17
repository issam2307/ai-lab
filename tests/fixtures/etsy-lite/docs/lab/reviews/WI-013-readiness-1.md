---
id: WI-013-readiness-1
type: review
subject: WI-013
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0003@1.0, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-013

## Verdict
CONCERNS — the pilot can run, but the AC-1 secret check does not cover the files it makes the claim about. NFR-006 can also be signed off on a configuration that is not the final one.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | AC-1 | `git grep` does not cover the drafts under `/mnt/c/` or `runs.csv`. Use `grep -n "sk-ant-"` on those files | /ai-lab:plan |
| 2 | major | AC-3, AC-4 | After a cap raise, the NFR-006 timing must come from the re-run. "Largest" should mean by characters | /ai-lab:plan |
| 3 | minor | AC-4 | The path when the re-run fails (restore 60,000) and which cost per draft counts (the highest) are not stated | /ai-lab:plan |
| 4 | minor | S5, DoR R4 | Q-029 and R4 in the backlog's Planning decisions are not linked | /ai-lab:plan |
| 5 | minor | AC-5 | The characters of PDF text sent are a measured value, not an owner count | /ai-lab:plan |
| 6 | minor | risk | Needs the owner's explicit approval of this item; the owner must be present on their machine | owner at GATE-4 |

## Owner decision
Plan mode — approval at GATE-4.
