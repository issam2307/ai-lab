---
id: WI-003-acceptance-1
type: review
subject: WI-003
kind: acceptance
verdict: ACCEPT
reviewer: ai-lab:acceptance-reviewer
basis: []
date: 2026-10-17
---

# acceptance review — WI-003

## Verdict
ACCEPT — AC-1 to AC-5 MET, each by a test in `tests/test_kdp_summary.py` that passed in evidence WI-003-1; every applicable DoD line MET; changed code files equal the item's `files`; no blocker.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | `salesbook/__main__.py:14` (unchanged) | The CLI still calls `load(folder)` with no list, so an unknown KDP row stops with an `UnknownRows` traceback and a non-EUR month with a `ValueError` traceback. Accepted by the item ("stops with an error until WI-004 lands") | none for this item; WI-004 |

No new deferred candidates: the `Sale.channel` comment drift (`salesbook/model.py:7`) is already logged at deferred.md:21.

## Per criterion
| Criterion (AC-n / D-n) | Result | Evidence |
|---|---|---|
| AC-1 | MET | `test_kdp_folder_loads_cleanly` (`tests/test_kdp_summary.py:37-45`): 4 sales, channels `{"kdp"}`, `skipped == []`, `lst == []`, `rates.csv` in neither; `summary.py:27-28` skips by exact name |
| AC-2 | MET | `test_m01_totals_in_eur` (:55-60) 13 / 7647 / 3116 / −1; `test_per_product_values` (:62-73) (5, 3856, 876, 0) and (8, 3791, 2240, −1), `by_channel == {"kdp": revenue}`; recomputed from the fixture |
| AC-3 | MET | `test_refunded_and_royalty_columns` (:87-94) full 4-line string; `test_mixed_month_non_kdp_row_has_zero_refunded_and_empty_royalty` (:96-100) PLAN-W split list; render at `summary.py:74-87` |
| AC-4 | MET | `test_etsy_shopify_month_byte_identical` (:105-109) green, no royalty/refunded text; `git diff --stat v0.3.0 -- tests/test_salesbook.py` empty; 44 tests (34 + 10); golden provenance row and onboarding (`TOTAL 8 3733.00`) agree |
| AC-5 | MET | `test_load_without_list_raises` (UnknownRows, 1 record, type/file/`line 6`); `test_load_with_list_sets_aside_excluded` (4 sales, one `Excluded`, `source == KDP_NAME`, `line == 6`); `test_summarize_rejects_unconverted_sales` (`ValueError` USD\|GBP); `tempfile.TemporaryDirectory` |
| D1 | MET | AC-1 to AC-5 |
| D2 | MET | Verification 1, 2, 3 exit 0 |
| D3 | MET | changed code files = `files:`; other change is lab front-matter in the item |
| D4 | MET | executor "Deferred: none"; the one candidate is already at deferred.md:21 |
| D5 | MET | `Python 3.14.4`, test command recorded; fixtures to be committed with the item |
| D6 | MET | M-01 asserted by `test_m01_totals_in_eur` |
| D7 | MET | `tests/data` stdout pasted in evidence; KDP-folder CLI exits 1 by design until WI-004 |
| D8 | MET | only `dataclasses.replace` (stdlib) and `.model.Excluded` added; no manifest |
| D9 | MET | two runs, same md5 `789cf822…` |
| D10 | MET | `summary.py` only reads files |
| D11 | N/A | CLI failure path belongs to WI-004; library raises tested under AC-5 |
| D12 | N/A | no network call |
| D13 | MET | half-up 970/0.80 → 1213 at `tests/test_rates.py:33`, `tests/test_kdp.py:172`; AC-2 B0FAKE0002 royalty 2240 = 1213 + 1027 |
| D14 | MET | 44 OK; `tests/test_salesbook.py` diff vs v0.3.0 empty |
| D15 | MET | golden test plus Verification 3 stdout |
| D16 | MET | `git ls-files '*.pyc'` empty (item-neutral form); `tests/__pycache__/` ignored |
| Unchanged lines (Behavior) | MET | golden test; `test_load_without_list_returns_pair_when_nothing_excluded` (C-05); sort order via golden and AC-3; royalty/refunded kept out of revenue, TOTAL and units (AC-2, AC-3) |
| Risk `wide-footprint` | MET | rollback by `git revert` of one commit, no data to restore; NFR-001 and NFR-002 evidence in the evidence NFR table |
