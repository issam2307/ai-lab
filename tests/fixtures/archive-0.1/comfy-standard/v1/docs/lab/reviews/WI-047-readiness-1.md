---
id: WI-047-readiness-1
type: review
subject: WI-047
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-047#ca8ebe80]
date: 2026-10-17
---

# readiness review — WI-047

## Verdict
FAIL — the clock for the irreversible 90-day reject deletion is undefined, and the "drive alone" restore check needs a log row the drive does not hold.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, risk (irreversible) | 90-day reject deletion has no start date (PNG mtime, record creation, or the reject mark's `review_date`); AC-2 fixtures give ages only for console logs. | `/ai-lab:plan`: name the clock per folder; reject fixtures at 89 and 91 days |
| 2 | blocker | AC-4, S5 | `backup.csv` in `<DATA>/logs` is robocopied before the bundle step and the new row, so the drive copy lacks the latest row that AC-4 compares against "from the drive alone". | `/ai-lab:plan`: decide the log copy step |
| 3 | major | AC-1 | AC-1 checks only "copies without purge"; a backup copying the excluded items (candidate PNGs, checkpoints, `comfy-*`) or missing `env/` or `models/` (NFR-015) passes; checkpoint exclusion rule unrecorded. | `/ai-lab:plan`: include/exclude fixtures and the rule |
| 4 | major | AC-2, risk | No fixture with `keep: null` (unreviewed); a retention deleting unreviewed PNGs passes; unclear whether "older than 90 days" covers `.tmp` and leftovers; `comfy-in/` left out. | `/ai-lab:plan` |
| 5 | minor | S5 | Who writes `restore_test` (command or hand edit) and its value unstated; backup behaviour when robocopy exits ≥ 8 unstated. | `/ai-lab:plan` |
| 6 | minor | S1 | Two commands, two suites, three RUNBOOK sections and the restore test: top of M, still deliverable. | — |

Invented decisions: retention clock for rejects and leftovers; how the drive gets the final log row; checkpoint exclusion rule; treatment of unreviewed candidates; `restore_test` writer and form; robocopy failure threshold.

## Owner decision
—
