---
id: WI-010-readiness-2
type: review
subject: WI-010
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-010#de964954]
date: 2026-10-17
---

# readiness review — WI-010

## Verdict
CONCERNS — pass-1 findings 1–6 are fixed through the WI-014 split, the provider-error row values and the error-path key check. Finding 7 (owner approval) is still open. One money-related owner decision points to a record that does not exist.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5, risk | "A write failure in step 7 leaves no row" means a billed live call goes unlogged, and the €15 guard then undercounts. The item cites "the backlog report's owner decision" for this, but backlog.md § Planning decisions has no such row and the item links nothing for it | /ai-lab:plan (owner question → Q-nnn row, linked) |
| 2 | minor | S5 | WI-006's `FakeClient(fixture_path)` needs a path. Nothing says how `--dry-run` resolves `tests/fixtures/model/draft.json` from a cwd outside the repo, as the WI-013 dry runs on `/mnt/c/` folders will be | /ai-lab:plan |
| 3 | minor | AC-3/AC-4, DoR (D7) | No pipeline-level test covers the step-7 write failure (exit 1 through WI-014's `StoppedError`, no row, no `.part` file) | /ai-lab:plan |
| 4 | minor | S5 | Whether the month-total line prints after a provider error is not stated | /ai-lab:plan |
| 5 | minor | risk | `money`, `external-party`: the owner still needs to approve this item explicitly (pass-1 #7) | owner at GATE-4 |

Invented decisions: how the fake-client fixture path is resolved; whether the month total prints on exit 2.

## Owner decision
Plan mode — approval at GATE-4.
