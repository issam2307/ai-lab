---
id: WI-010-readiness-4
type: review
subject: WI-010
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-010#4fb8eefc]
date: 2026-10-17
---

# readiness review — WI-010

## Verdict
CONCERNS — re-check after GATE-4 "Approve with changes". Readiness-3 #1 (blocks printed on `write-error`) and #2 (Q-036 append failure) are fixed and tested in AC-4, consistent with WI-005's columns, display format and outcome rules. Two gaps remain for runs where two failures happen together.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S5, risk (money) | If the draft write fails and the append then also fails, nothing says whether `render(...)` is still printed. The step order would skip it, losing the paid text: no file, no row and no blocks. Also unstated: which error messages go to stderr when two failures occur in one run | state that `render(...)` is printed whenever a draft was built, before the append; name the stderr lines; add the case to AC-4 |
| 2 | minor | AC-4 | The `appendfail` tests patch only `PermissionError`. The `StoppedError` branch named in the text is untested | add one `appendfail` case raising `StoppedError` |
| 3 | minor | risk | A provider error followed by a failed append exits 1, where design § Components gives exit 2 for a provider error. Q-036 covers it, but this was not written as a Supersedes line | note in Q-036 that the design does not cover this compound case (done in backlog § Planning decisions) |

Invented decisions: whether `render(...)` is printed when a draft write fails and the append then also fails; which error messages go to stderr when two failures occur.

## Owner decision
GATE-4 (2026-10-17): approved individually ("7. a) Approve"), covering this text after the Q-036 change, on condition of a PASS/CONCERNS re-check, which this record meets. Findings #1–#2 are accepted concerns.
