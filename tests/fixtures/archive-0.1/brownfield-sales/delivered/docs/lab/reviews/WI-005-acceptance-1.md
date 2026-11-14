---
id: WI-005-acceptance-1
type: review
subject: WI-005
kind: acceptance
verdict: ACCEPT
reviewer: ai-lab:acceptance-reviewer
basis: []
date: 2026-10-17
---

# acceptance review — WI-005

## Verdict
ACCEPT — AC-1 to AC-5 MET, each by a test in `tests/test_kdp.py` that passed in evidence WI-005-1; every applicable DoD line MET; the change stays inside the item's `files`; no blocker.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | quality.md D16 | Evidence again used a substitute check for D16 because the DoD's literal command can never print nothing. Already logged at deferred.md:17; not this delivery's fault | none for this item; triage the existing deferred row |

No new deferred candidates: the `Sale.channel` comment drift (`salesbook/model.py:7`) is already logged at deferred.md:21.

## Per criterion
| Criterion (AC-n / D-n) | Result | Evidence |
|---|---|---|
| AC-1 | MET | `Refunded.test_refunded_per_sample_row` (`tests/test_kdp.py:136-142`) asserts `[0,0,-1,0]`, sum −1, `type(...) is int`; passed (evidence row AC-1). Fixture `Units Refunded` 0,0,1,0; `kdp.py:68` sets `-int(r["Units Refunded"])` |
| AC-2 | MET | `ParseSample.test_sample_rows` (:61-74) and `UnknownTypes.test_unknown_rows_excluded` (:100-130) assert the WI-002 units, revenue and royalty; passed; test-file diff is additions only |
| AC-3 | MET | `kdp.py:11-21` holds 9 columns incl. `Units Refunded`; `Refunded.test_required_holds_units_refunded` (:144-155) and `Detect.test_detection_matrix` (:47-55) passed |
| AC-4 | MET | `Refunded.test_etsy_and_shopify_keep_default` (:157-163) non-empty, all `refunded == 0`; `tests.test_salesbook` 4 OK; `git diff --stat v0.3.0 -- tests/test_salesbook.py` empty |
| AC-5 | MET | `Refunded.test_convert_keeps_refunded` (:165-176) asserts refunded, revenue `[2158,1698,1995,1796]`, royalty `[490,386,1213,1027]`, all EUR; hand-checked 2697/1.25 → 2158, 970/0.80 → 1213; `convert` uses `dataclasses.replace` (`rates.py:85-90`) |
| D1 | MET | AC-1 to AC-5 |
| D2 | MET | 34 tests OK; Verification 2 and 3 empty output |
| D3 | MET | code/test changes are exactly the 3 `files`; other changes are the deferred row (D4) and CR-001 artifacts written before the item started |
| D4 | MET | `docs/lab/deferred.md:21` (WI-005 row) |
| D5 | MET | `Python 3.14.4`, test command recorded; fixture committed and unchanged |
| D6 | MET | AC-5 test asserts M-01 totals 13 / 7647 / 3116 (:174-176) |
| D7 | N/A | CLI output not changed; `summary.py`, `__main__.py` untouched |
| D8 | MET | only new imports `decimal` and `salesbook.rates`; no manifest |
| D9 | N/A | CLI output not changed |
| D10 | MET | one dataclass field and one keyword argument; no file write |
| D11 | N/A | no failure path added |
| D12 | N/A | no network call |
| D13 | MET | half-up case 970/0.80 → 1213 asserted (:172) |
| D14 | MET | 34 OK; `tests/test_salesbook.py` diff vs v0.3.0 empty |
| D15 | N/A | `kdp` not registered; Etsy/Shopify build `Sale` positionally (`etsy.py:20`, `shopify.py:20`), unaffected by the new default field; golden test assigned to a later item; CLI sanity `TOTAL 8 3733.00` |
| D16 | MET | `git ls-files '*.pyc'` empty; literal command defect already at deferred.md:17 |
| Unchanged lines (Behavior) | MET | KDP fields and `Excluded` covered by ParseSample, Grouping, UnknownTypes; Etsy/Shopify by test_salesbook and AC-4; convert amounts by AC-5 |
| Risk `wide-footprint` | MET | rollback by `git revert` (WI-003 first if delivered) still applies; additions only; traces R-002 only, so no NFR evidence due |
