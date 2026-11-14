---
id: WI-001-acceptance-1
type: review
subject: WI-001
kind: acceptance
verdict: ACCEPT
reviewer: ai-lab:acceptance-reviewer
basis: []
date: 2026-10-17
---

# acceptance review — WI-001

## Verdict
ACCEPT — AC-1 to AC-5 MET and every applicable DoD line MET on evidence WI-001-1. D16's literal command fails because of a defect in the check, not because of WI-001 (finding 1). The owner decides whether to read D16 by its criterion or by its literal command.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major (process, not this item) | quality.md D16; conventions.md:22; WI-001 Verification step 3 | The approved D16 command `git diff --name-only v0.3.0 HEAD -- '*.pyc'` can never print nothing. The 9 `.pyc` deletions in base commit 5a4ea5d will show up for every item. WI-001 cannot fix this | `/ai-lab:change-request` to replace it with e.g. `git diff --name-only --diff-filter=d v0.3.0 HEAD -- '*.pyc'` or `git ls-files '*.pyc'`. Already logged at deferred.md:17 |
| 2 | minor | evidence WI-001-1, Verification 3 | Verification 3 is "after the commit", but it ran before the commit (HEAD = base) | After committing, re-run `git diff --name-only 5a4ea5d HEAD` (expect only the item's files and `docs/lab/`) and `git ls-files '*.pyc'` (expect empty), and record the output |

Deferred candidate: `load_rates` accepts an empty or non-ISO `currency` cell, e.g. `2026-09,,1.25` (salesbook/rates.py:48-61). ADR-0001 does not list this as a malformed case, so it is not a defect in this item.

## Per criterion
| Criterion | Result (MET / NOT MET / NO EVIDENCE · PASS / FAIL) | Evidence |
|---|---|---|
| AC-1 | MET | `NewShapes.test_sale_defaults` (tests/test_rates.py:17-20), `test_excluded_source_default` (:22-26); 4 existing tests pass; `git diff --stat v0.3.0 -- tests/test_salesbook.py` gives no output; fields are trailing and defaulted (model.py:14-15, 18-25) |
| AC-2 | MET | `ToEurCents.test_half_up` (970/0.80 → 1213), `test_rounds_to_nearest` (612/1.25 → 490); one `ROUND_HALF_UP` (money.py:26) |
| AC-3 | MET | `LoadRates.test_valid_file`, `test_wrong_header` (line 1), `test_bad_month`, `test_zero_rate`, `test_not_a_number` (line 2), `test_duplicate_names_later_line` (line 4); files in `TemporaryDirectory` |
| AC-4 | MET | `Convert.test_converts_one_month` (:109-124): the 2026-08 sale is dropped, `assertIs` holds for the EUR sales, USD 2158/490 and GBP 1995/1213, all converted sales are EUR |
| AC-5 | MET | `Missing.test_raised_once_with_all_currencies` (:139-150) |
| D1 | MET | AC-1 to AC-5 |
| D2 | MET (D16 caveat) | Verification 1: exit 0, 25 tests OK. Verification 2: no output. 3a: no manifest, stdlib only. 3b: see D16 |
| D3 | MET | The code files changed are exactly the item's `files`. The other changes are lab artifacts: the deferred.md row, the item's front-matter and the evidence record |
| D4 | MET | deferred.md:17 |
| D5 | MET | Python 3.14.4 and the test command are recorded; rates files are generated inside the tests |
| D6 | N/A | The summary is not changed |
| D7 | N/A | The CLI output is not changed |
| D8 | MET | No manifest; stdlib imports only |
| D9 | N/A | The CLI output is not changed |
| D10 | MET | `load_rates` only reads (rates.py:36); no code writes a file |
| D11 | N/A | The CLI failure path belongs to WI-004; the new exceptions are tested (AC-3, AC-5) |
| D12 | N/A | No network call |
| D13 | MET | 970/0.80 → 1213 in `test_half_up` and `test_converts_one_month` |
| D14 | MET | Test run OK; `git diff --stat` on tests/test_salesbook.py is empty |
| D15 | N/A | No output path touched; nothing outside the tests calls the new code. The golden test belongs to WI-003 |
| D16 | MET on criterion; literal command fails | The 9 paths are all `D` from base commit 5a4ea5d; `git ls-files '*.pyc'` is empty; no `.pyc` in the change set. The post-commit check is still pending |
| Risk flag `wide-footprint` | MET | Rollback is concrete (no callers). NFR-001: `test_half_up`, `test_converts_one_month`. R-004, R-005 and R-006 are covered by AC-4, AC-3 and AC-5 |

## Owner decision
Accepted, 2026-10-17. Owner's words: "1. Accept — 25 tests green, the cents match, and the .pyc check failing is only because of my cleanup commit."
