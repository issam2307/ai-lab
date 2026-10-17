---
id: WI-004-readiness-1
type: review
subject: WI-004
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-004

## Verdict
FAIL — the executor would have to decide which config keys are required and which values are valid. That decides whether a bad config can silently turn off the cost guard. Also, Python 3.10 has no `tomllib`.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, AC-1 | Which keys are required and which take a default is not listed | /ai-lab:plan |
| 2 | blocker | S5, AC-1 | "Validated" is not defined. An empty or 0 `eur_per_usd` (or `guard_eur` ≤ 0) makes every cost €0 and disables the R-011 guard | /ai-lab:plan |
| 3 | major | S5, S3 | Design says Python ≥ 3.10, but `tomllib` exists only from 3.11. Add `tomli` for 3.10 | /ai-lab:plan |
| 4 | minor | AC-2 | The exit code and message for the temporary "pipeline not wired yet" stop are not stated | /ai-lab:plan |
| 5 | minor | risk | Config validation is the only barrier against a disabled guard. Consider the `money` flag | /ai-lab:plan |

## Owner decision
Plan mode — approval at GATE-4.
