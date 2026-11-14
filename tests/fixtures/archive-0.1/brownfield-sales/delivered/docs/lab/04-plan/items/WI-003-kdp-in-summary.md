---
id: WI-003
type: work-item
status: approved
version: 2.0
depends_on: [WI-001, WI-002, WI-005, design, ADR-0001, ADR-0002, ADR-0003, onboarding, brief]
last_updated: 2026-10-17
profile: processing-pipeline
epic: none
traces: [R-001, R-002, R-003, R-004, R-007, NFR-001, NFR-002]
kind: modify
execution: accepted
risk_flags: [wide-footprint]
files: [salesbook/summary.py, salesbook/importers/__init__.py, tests/test_kdp_summary.py, tests/data_kdp/rates.csv]
size: M
base_commit: 96b7509
---

# WI-003: Bring KDP sales into the summary with a separate royalty column

## Goal
`kdp` is registered. `load` skips `rates.csv` and sets `Excluded` records aside. `summarize` adds up the royalty and the refunded units (CR-001), and rejects non-EUR sales. `render` adds a `refunded units` column (CR-001) and a `royalty (not in revenue)` column. An Etsy/Shopify-only month still prints exactly the 0.3.0 output.

## Context
- [design § Load](../../03-design/design.md#load) — `load(folder, excluded=None)`: skip `rates.csv` by exact name before detection, `source` = file name, raise `UnknownRows` when no list is given, still return `(sales, skipped)`.
- [design § Summarize and render](../../03-design/design.md#summarize-and-render) — royalty entry and `refunded` entry (int from 0, sums `Sale.refunded` from WI-005 — CR-001) per row, non-EUR guard, column order `refunded units` then royalty (CR-001), TOTAL line shape, units and revenue never read royalty or refunded, sort order unchanged.
- [design § Components](../../03-design/design.md#components) — register `kdp` last in `IMPORTERS`.
- [design § Verification strategy](../../03-design/design.md#verification-strategy) — test rates USD 1.25 / GBP 0.80; M-01: 13 units, 7647 revenue cents, 3116 royalty cents, refunded units −1 (CR-001); golden test.
- [ADR-0001 § Consequences](../../decisions/ADR-0001-rates-file.md#consequences) — `rates.csv` never appears in `skipped`.
- [onboarding § Current behavior](../../00-intake/onboarding.md#current-behavior-of-target-areas) — today's `load`, `summarize`, `render` (`salesbook/summary.py:9-46`).
- Planner decisions: `UnknownRows` is defined in `summary.py`, carries the records, and its message gives each type, file and line. The `summarize` guard raises `ValueError` naming the currency. `source` is set with `dataclasses.replace`. Per product with the test rates: `B0FAKE0001` has 5 units, 3856 revenue, 876 royalty, 0 refunded; `B0FAKE0002` has 8 units, 3791 revenue, 2240 royalty, −1 refunded (refunded: CR-001). The golden text is the stdout of `python3 -m salesbook summary --month 2026-09 tests/data` at tag `v0.3.0`, pasted into the test as a literal.

## Acceptance criteria
### AC-1: KDP folder loads cleanly (R-001, RISK-002)
- Given `tests/data_kdp/` holding the sample copy and `rates.csv` (`2026-09,USD,1.25`, `2026-09,GBP,0.80`)
- When `load(folder, excluded=lst)` runs with an empty list
- Then it returns 4 sales with channel `kdp`, `skipped == []` and `lst == []`, and `rates.csv` is in neither
- Verify: unit test in `tests/test_kdp_summary.py`

### AC-2: M-01 totals in EUR, royalty kept apart (R-002, R-003, R-004, NFR-001)
- Given those sales, converted with `convert(sales, "2026-09", load_rates(<folder>/rates.csv))`
- When `summarize` runs
- Then total units = 13, revenue sum = 7647, royalty sum = 3116, refunded sum = −1 (CR-001), the per-product values match the planner decisions (refunded `B0FAKE0001` 0, `B0FAKE0002` −1 — CR-001), and each `by_channel["kdp"]` equals that row's revenue
- Verify: unit test in `tests/test_kdp_summary.py`

### AC-3: Refunded units and royalty columns rendered (R-002, R-004, M-02, CR-001)
- Given the summary from AC-2, and a mixed summary of two in-test 2026-09 EUR `Sale`s: Etsy `PLAN-W` "Weekly Planner" (2 units, 1200 cents) and KDP `B0FAKE0002` (4 units, 1796 cents, royalty 1027, refunded −1) (CR-001)
- When `render` runs on each
- Then the output is exactly these 4 Python string literals joined with `"\n"` (`refunded units` column: CR-001): `"sku\ttitle\tunits\trevenue\tkdp\trefunded units\troyalty (not in revenue)"` / `"B0FAKE0001\tCalm Kids Coloring Book\t5\t38.56\t38.56\t0\t8.76"` / `"B0FAKE0002\tWeekly Planner 2027\t8\t37.91\t37.91\t-1\t22.40"` / `"TOTAL\t\t13\t76.47\t\t-1\t31.16"`; in the mixed output the `PLAN-W` line split on `"\t"` is `["PLAN-W", "Weekly Planner", "2", "12.00", "12.00", "0.00", "0", ""]` (columns `etsy`, `kdp`, `refunded units`, royalty: `0` and an empty royalty cell per design § Summarize and render — CR-001)
- Verify: unit test in `tests/test_kdp_summary.py` comparing the full string, and the split `PLAN-W` line (CR-001)

### AC-4: Etsy/Shopify month byte-identical to 0.3.0 (C-01, C-05, NFR-002)
- Given `tests/data/`
- When `render(summarize(load(DATA)[0], "2026-09"))` runs
- Then the output equals the v0.3.0 golden text exactly, with no royalty column, and the 4 existing tests pass unchanged
- Verify: golden test in `tests/test_kdp_summary.py`; `git diff --stat v0.3.0 -- tests/test_salesbook.py` prints nothing (D14 — CR-001)

### AC-5: No silent drop, no silent mixing (R-007, G-02)
- Given a temporary folder with the sample plus one in-month `KENP Read` row at line 6, and the unconverted sales of `tests/data_kdp/`
- When `load(folder)` runs, then `load(folder, excluded=lst)`, then `summarize(unconverted, "2026-09")`
- Then the first call raises `UnknownRows`; the second returns 4 sales and `lst` holds one `Excluded` with `source == "kdp-royalties-2026-09.csv"` and `line == 6`; `summarize` raises `ValueError` naming a non-EUR currency
- Verify: unit tests in `tests/test_kdp_summary.py` (`tempfile.TemporaryDirectory`)

## Files / components
- `salesbook/summary.py` — `load` (skip, `excluded`, `UnknownRows`), `summarize` (royalty, refunded — CR-001, guard), `render` (`refunded units` — CR-001 — and royalty columns).
- `salesbook/importers/__init__.py` — `IMPORTERS = [etsy, shopify, kdp]`.
- `tests/test_kdp_summary.py` (new) — AC-1 to AC-5.
- `tests/data_kdp/rates.csv` (new) — test rates.

## Behavior
- Current: `load` sends every `*.csv` to the first matching importer or to `skipped`; `summarize` groups by `sku`; `render` prints the channel columns and a TOTAL over all cents; the KDP file is skipped silently ([onboarding](../../00-intake/onboarding.md#current-behavior-of-target-areas)).
- Expected: as in Goal. The CLI does not convert yet, so a USD/GBP month stops with an error until WI-004 lands.
- Unchanged: Etsy/Shopify-only output byte for byte (AC-4); `load(DATA)` still returns `(sales, skipped)` (C-05); sort order; revenue and TOTAL never include royalty; units and the units TOTAL stay net and never include refunded units (CR-001).

## Run specification
Entry point `python3 -m unittest discover -s tests`. Python 3 stdlib; record `python3 --version`. No seed. Inputs: `tests/data/`, `tests/data_kdp/` (committed). Metrics: M-01 exact cents and the golden text; threshold is equality.

## Out of scope
- CLI wiring, stderr messages, the Q-007 policy (WI-004); reporting skipped files ([deferred](../../deferred.md)).
- Any change to Etsy or Shopify importers or to `tests/test_salesbook.py`.
- `Sale.refunded` and the KDP importer (WI-005); refunds for Etsy or Shopify; a refunded-amount column (Q-020) — CR-001.

## Verification
1. `python3 -m unittest discover -s tests` — all pass.
2. `git diff --stat v0.3.0 -- tests/test_salesbook.py` — no output (D14); `git ls-files '*.pyc'` — no output (D16, item-neutral form from [deferred](../../deferred.md)) — CR-001.
3. `python3 -m salesbook summary --month 2026-09 tests/data` — stdout equals the golden text (D7, D15).

## Rollback
`git revert <WI-003 commit>` (revert WI-004 first if it has been delivered), under a minute. The tool is read-only, so there is no data to restore.
