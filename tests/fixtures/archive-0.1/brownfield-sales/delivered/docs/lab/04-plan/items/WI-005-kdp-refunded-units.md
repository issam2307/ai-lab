---
id: WI-005
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, WI-002, design, brief, CR-001]
last_updated: 2026-10-17
profile: processing-pipeline
epic: none
traces: [R-002]
kind: modify
execution: accepted
risk_flags: [wide-footprint]
files: [salesbook/model.py, salesbook/importers/kdp.py, tests/test_kdp.py]
size: S
base_commit: 80e6163
---

# WI-005: Carry KDP refunded units on `Sale` (CR-001)

## Goal
`Sale` gains `refunded: int = 0`. The KDP importer reads `Units Refunded` and sets `refunded = -int(Units Refunded)` per known row. Units, revenue and royalty stay exactly as WI-002 delivered them. `convert` carries `refunded` through unchanged. This is the CR-001 rework of WI-002, which stays accepted; WI-003 renders the column.

## Context
- [CR-001 § Change](../../changes/CR-001-kdp-refunds-negative-units.md#change) — owner answers Q-019 (separate negative column, units stay net) and Q-020 (revenue stays offer price × net units).
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-002: refunded units are never added into units, revenue or any total other than their own; M-01 expects a refunded total of −1.
- [design § Sale](../../03-design/design.md#sale) — `refunded: int = 0` after `royalty`, ≤ 0, units not money, never converted; KDP `refunded = -int(Units Refunded)`.
- [design § KDP importer](../../03-design/design.md#kdp-importer) — `REQUIRED` gains `Units Refunded` (9 columns); no Etsy or Shopify header holds it.
- [design § Convert](../../03-design/design.md#convert) — `convert` passes `refunded` through unchanged.
- [design § Verification strategy](../../03-design/design.md#verification-strategy) — sample: refunded −1 (`B0FAKE0002`), units 13, revenue 7647, royalty 3116 unchanged.
- [conventions § Rules](../../05-enablement/conventions.md#rules) — new `Sale` fields go last with defaults; read only `REQUIRED`; never edit `tests/test_salesbook.py` or `tests/data/`.
- Planner decisions: `refunded` is the last field, right after `royalty` (`model.py:15`). `rates.py` is not changed: `convert` uses `dataclasses.replace` (`rates.py:85-90`), which copies `refunded`, and EUR sales pass through as the same object. AC-5 locks this with a test in `tests/test_kdp.py`, so `tests/test_rates.py` is not touched. `Excluded` rows do not read `Units Refunded`. Fixture `Units Refunded` per row: 0, 0, 1, 0 (lines 2–5).

## Acceptance criteria
### AC-1: Refunded units per sample row (R-002, M-01)
- Given the 4 rows of `tests/data_kdp/kdp-royalties-2026-09.csv`
- When `kdp.parse(rows)` runs
- Then `[s.refunded for s in sales] == [0, 0, -1, 0]`, their sum is −1, and each is an `int`
- Verify: unit test in `tests/test_kdp.py`

### AC-2: Units, revenue and royalty unchanged (R-002, R-003, Q-020)
- Given the same rows
- When `kdp.parse(rows)` runs
- Then units are 3, 2, 4, 4 (total 13), revenue 2697 USD, 1698 EUR, 1596 GBP, 1796 EUR, royalty 612, 386, 970, 1027, exactly as WI-002 AC-2
- Verify: the existing `ParseSample` and `UnknownTypes` tests in `tests/test_kdp.py` pass with their assertions unchanged

### AC-3: Detection still exclusive (R-001, RISK-005)
- Given the KDP fixture header and the Etsy and Shopify headers in `tests/data/`
- When `kdp.detect`, `etsy.detect` and `shopify.detect` are called on each
- Then `"Units Refunded" in kdp.REQUIRED` and `len(kdp.REQUIRED) == 9`; `kdp.detect` is true only for the KDP header; `etsy.detect` and `shopify.detect` are false for it
- Verify: the existing `Detect` test plus a `REQUIRED` assertion in `tests/test_kdp.py`

### AC-4: Etsy and Shopify sales keep `refunded == 0` (C-01)
- Given `tests/data/etsy-sold-orders.csv` and `tests/data/shopify-orders.csv`
- When `etsy.parse` and `shopify.parse` run on their rows
- Then every sale has `refunded == 0`, and the 4 existing tests pass unchanged
- Verify: unit test in `tests/test_kdp.py`; `git diff --stat v0.3.0 -- tests/test_salesbook.py` prints nothing

### AC-5: `convert` keeps `refunded` (R-002, design § Convert)
- Given the parsed sample sales and rates `{("2026-09","USD"): Decimal("1.25"), ("2026-09","GBP"): Decimal("0.80")}`
- When `convert(sales, "2026-09", rates)` runs
- Then refunded is `[0, 0, -1, 0]`, revenue `[2158, 1698, 1995, 1796]`, royalty `[490, 386, 1213, 1027]`, all with `currency == "EUR"`
- Verify: unit test in `tests/test_kdp.py` (imports `salesbook.rates`)

## Files / components
- `salesbook/model.py` — `Sale` gains `refunded: int = 0` after `royalty`.
- `salesbook/importers/kdp.py` — `Units Refunded` in `REQUIRED`; `parse` sets `refunded`.
- `tests/test_kdp.py` — new tests for AC-1, AC-3, AC-4, AC-5; existing tests kept as they are (AC-2).

## Behavior
- Current: `Sale` has 9 fields ending with `royalty` (`salesbook/model.py:5-15`). The KDP `REQUIRED` holds 8 columns and `Units Refunded` is never read (`salesbook/importers/kdp.py:11-20,47-67`). KDP units are `Net Units Sold` (WI-002, accepted).
- Expected: as in Goal. The summary output does not change yet: `summarize` and `render` read `refunded` only from WI-003.
- Unchanged: KDP units, revenue, royalty, currency, channel, sku and `Excluded` output (AC-2); Etsy and Shopify `Sale` construction and output (C-01, AC-4); `convert` amounts and rounding (AC-5); the 4 existing tests (C-05).

## Run specification
Entry point `python3 -m unittest discover -s tests` from the repo root. Python 3 stdlib only (`csv`, `datetime`, `decimal`); record `python3 --version` in evidence. No seed or config. Input: the committed fixture `tests/data_kdp/kdp-royalties-2026-09.csv` and `tests/data/`. Metric: exact units and cents per row; threshold is equality.

## Out of scope
- `summarize` and `render` (the `refunded units` column), registering `kdp` (WI-003); the CLI (WI-004).
- Refunds for Etsy or Shopify (brief non-goal); a refunded-amount column or any change to revenue (Q-020).
- Any change to `salesbook/rates.py`, `tests/test_rates.py`, `tests/test_salesbook.py` or `tests/data/`.
- Malformed `Units Refunded` cells, such as empty ones (general malformed-row handling, [deferred](../../deferred.md)).

## Verification
1. `python3 -m unittest discover -s tests` — all pass, including the 4 existing tests and the existing `tests/test_kdp.py` tests.
2. `git diff --stat v0.3.0 -- tests/test_salesbook.py` — no output; `git ls-files '*.pyc'` — no output (D16, item-neutral form from [deferred](../../deferred.md)).
3. `grep -n "Author Name" salesbook/importers/kdp.py` — no match.

## Rollback
`git revert <WI-005 commit>` (revert WI-003 first if it has been delivered, since it reads `refunded`), under a minute. The tool is read-only, so there is no data to restore.
