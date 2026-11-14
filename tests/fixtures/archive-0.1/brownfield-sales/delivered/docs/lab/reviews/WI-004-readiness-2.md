---
id: WI-004-readiness-2
type: review
subject: WI-004
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0002@1.0, ADR-0003@1.0, backlog@2.0, brief@2.0, design@2.0, onboarding@1.0, quality@1.0, WI-004#3ca98095]
date: 2026-10-17
---

# readiness review — WI-004

## Verdict
CONCERNS — just-in-time re-review after CR-001 (backlog, brief, design moved to 2.0). The item can be delivered as written: AC-1's "4 lines of WI-003 AC-3" (now with the `refunded units` column), AC-5's golden literal (`GOLDEN_030` in `tests/test_kdp_summary.py`), `UnknownRows`, `Excluded` (`day`, `row_type`, `line`, `source`), `MissingRates` (`missing rate for GBP in 2026-09 (rates.csv)` with the `missing-gbp` fixture) and `load_rates` (`ValueError` naming the line; `{}` when absent) all resolve against the delivered code. DoR R2 is met (Q-007 = fail). Two minor findings from WI-004-readiness-1 remain open.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | WI-004 AC-5, Verification 4 (quality D14, D16) | `git diff --stat tests/test_salesbook.py` and `git diff --cached --name-only` compare only working tree and index; quality D14 asks for `git diff --stat v0.3.0 -- tests/test_salesbook.py`, and WI-003 uses `git ls-files '*.pyc'` for D16 (deferred.md row on D16). Evidence gathered the item's way may be challenged at acceptance (carried from WI-004-readiness-1 #2) | `/ai-lab:change-request`: use `git diff --stat v0.3.0 -- tests/test_salesbook.py` and `git ls-files '*.pyc'`, as WI-003 does |
| 2 | minor | WI-004 AC-3 | The second case's temporary folder contents and expected stdout are not named; any stdout passes, and a folder built from the sample's USD/GBP rows without `rates.csv` would fail on the missing rate instead (carried from WI-004-readiness-1 #1) | `/ai-lab:change-request`: name the folder (e.g. `unknown-type/` with line 4 re-dated 2026-10-02) and its exact stdout |

Invented decisions: none.

## Owner decision
None needed — the item stays approved (its text did not change); this record clears the stale readiness so it can start.
