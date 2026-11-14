---
id: WI-001-readiness-1
type: review
subject: WI-001
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0002@1.0, ADR-0003@1.0, brief@1.0, conventions@0.1, design@1.0, onboarding@1.0, quality@0.1, WI-001#51b9ad17]
date: 2026-10-17
---

# readiness review — WI-001

## Verdict
CONCERNS — deliverable, but no artifact records how `rates.csv` errors number their lines, and WI-004 AC-4 depends on that number (a mismatch would reopen WI-001).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | WI-001 AC-3 (S5) | Line numbering of `load_rates` errors is not recorded (physical line with header = 1, as ADR-0003 does for `Excluded`, or data rows from 1), nor which line a duplicate `(month, currency)` names. AC-3 only checks that the error "names its line"; WI-004 AC-4 expects "line 2" for the first data row while `rates.py` is outside WI-004's files. | `/ai-lab:plan`: Planner decision "line = physical line, header = 1; a duplicate names the later line"; AC-3 gives the expected line per malformed case |
| 2 | minor | WI-001 Planner decisions (S5) | Encoding (`utf-8-sig`, as `load`), whitespace stripping of hand-typed cells, and wrapping `decimal.InvalidOperation` into the `ValueError` are not recorded | `/ai-lab:plan`: one Planner decisions line |
| 3 | minor | WI-001 AC-1, Verification 2–3 | `git diff --stat tests/test_salesbook.py` and `git diff --cached --name-only` print nothing after the item is committed, so they prove nothing about C-05 / D16 at acceptance | `/ai-lab:plan`: compare against `v0.3.0` / `HEAD` (`git diff --stat v0.3.0 -- tests/test_salesbook.py`, `git show --stat HEAD`) |

Invented decisions: the line-numbering convention for `rates.csv` errors and which line a duplicate names; the encoding and whitespace handling of `rates.csv`.

## Owner decision
Not accepted as is — revise (2026-10-17). Owner's words: "None selected — revise WI-001 (0.1 h is fine)."
