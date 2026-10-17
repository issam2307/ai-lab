---
id: WI-001
type: work-item
status: approved
version: 1.0
depends_on: [design, ADR-0001, ADR-0002, ADR-0003, onboarding]
last_updated: 2026-10-17
profile: processing-pipeline
epic: none
traces: [R-004, R-005, R-006, NFR-001]
kind: modify
execution: accepted
risk_flags: [wide-footprint]
files: [salesbook/model.py, salesbook/money.py, salesbook/rates.py, tests/test_rates.py]
size: M
base_commit: 5a4ea5d
---

# WI-001: Add currency and royalty to `Sale`, the rates file and EUR conversion

## Goal
`Sale` carries a currency and a royalty, `Excluded` exists, and `load_rates` + `convert` turn one month's sales into EUR cents with one half-up rounding per sale and measure, failing once with every missing currency.

## Context
- [design § Sale](../../03-design/design.md#sale) and [ADR-0002 § Decision](../../decisions/ADR-0002-currency-royalty-conversion.md#decision) — the two trailing defaulted fields and the rule `round_half_up(Decimal(native_cents) / units_per_eur)`.
- [design § Excluded](../../03-design/design.md#excluded) and [ADR-0003 § Decision](../../decisions/ADR-0003-unknown-kdp-rows.md#decision) — the `Excluded` dataclass and its fields (defined here, used from WI-002).
- [design § Rates file](../../03-design/design.md#rates-file) and [ADR-0001 § Decision](../../decisions/ADR-0001-rates-file.md#decision) — exact header, `Decimal` rates, the four malformed cases, file optional.
- [design § Convert](../../03-design/design.md#convert) and [ADR-0002 § Consequences](../../decisions/ADR-0002-currency-royalty-conversion.md#consequences) — month filter, EUR passes through as the same object, collect then raise `MissingRates` once, message text.
- [conventions § Rules](../../05-enablement/conventions.md#rules) — integer cents through `money`, stdlib only.
- Planner decisions: `to_eur_cents(native_cents, units_per_eur) -> int` in `money.py`; `load_rates(path)` returns `{(month, currency): Decimal}` and raises `ValueError` whose message starts `rates.csv line <n>:`; `convert` uses `dataclasses.replace` (revenue, royalty, `currency="EUR"`) and leaves `royalty=None` as `None`; `MissingRates` (in `rates.py`) has `month`, `currencies` (order of first appearance) and `str()` = `missing rate for USD, GBP in 2026-09 (rates.csv)`.
- Planner decisions (rates file): `<n>` is the physical line in the file, header = line 1 (as `Excluded.line` in ADR-0003; WI-004 AC-4 expects "line 2" for the first data row); a duplicate `(month, currency)` names the later line. Read with `encoding="utf-8-sig"`, `newline=""` (as `load` in `summary.py:12`); every cell is whitespace-stripped before checks; `decimal.InvalidOperation` from a bad rate becomes the same `ValueError` (`rates.csv line <n>: …`).

## Acceptance criteria
### AC-1: New shapes, Etsy and Shopify unchanged
- Given the 7-field positional `Sale(...)` call used by the Etsy and Shopify importers
- When a `Sale` is built without the new fields, and an `Excluded(channel, day, row_type, line)` is built
- Then `currency == "EUR"`, `royalty is None`, `Excluded.source == ""`, and the 4 existing tests pass unchanged
- Verify: `python3 -m unittest discover -s tests`; `git diff --stat v0.3.0 -- tests/test_salesbook.py` prints nothing

### AC-2: One half-up rounding per amount (NFR-001)
- Given native cents 970 at GBP 0.80 and 612 at USD 1.25
- When `to_eur_cents` is called on each
- Then it returns 1213 (1212.5 rounded half up) and 490 (489.6)
- Verify: unit test in `tests/test_rates.py`

### AC-3: Rates file read and validated (R-005)
- Given a `rates.csv` with header `month,currency,units_per_eur` and rows `2026-09,USD,1.25`, ` 2026-09 , GBP , 0.80 ` (padded cells)
- When `load_rates` reads it, then one file per malformed case: wrong header; `2026-9,USD,1.25` as line 2; `2026-09,USD,0` as line 2; `2026-09,USD,abc` as line 2; the valid file plus `2026-09,USD,1.30` as line 4
- Then the valid file gives `{("2026-09","USD"): Decimal("1.25"), ("2026-09","GBP"): Decimal("0.80")}`, and the malformed files raise `ValueError` starting `rates.csv line 1:`, `line 2:`, `line 2:`, `line 2:`, `line 4:` respectively
- Verify: unit tests in `tests/test_rates.py`, files written to a `tempfile.TemporaryDirectory`

### AC-4: Convert one month to EUR (R-003, R-004)
- Given 2026-09 sales in EUR, USD and GBP (with royalties), one USD sale dated 2026-08, and rates for 2026-09 only
- When `convert(sales, "2026-09", rates)` runs
- Then the 2026-08 sale is dropped without needing a rate, each EUR sale is the same object, USD revenue 2697 → 2158 and royalty 612 → 490, GBP revenue 1596 → 1995 and royalty 970 → 1213, all with `currency == "EUR"`
- Verify: unit test in `tests/test_rates.py` (`assertIs` for EUR identity)

### AC-5: Missing rates collected, raised once (R-006)
- Given in-month USD then GBP sales and an empty rates map
- When `convert` runs
- Then one `MissingRates` is raised with `month == "2026-09"`, `currencies == ["USD", "GBP"]` and message `missing rate for USD, GBP in 2026-09 (rates.csv)`
- Verify: unit test in `tests/test_rates.py`

## Files / components
- `salesbook/model.py` — `Sale` gains trailing `currency="EUR"`, `royalty: int | None = None`; new `Excluded`.
- `salesbook/money.py` — add `to_eur_cents`; `to_cents` and `fmt` untouched.
- `salesbook/rates.py` (new) — `load_rates`, `convert`, `MissingRates`.
- `tests/test_rates.py` (new) — AC-1 to AC-5.

## Behavior
- Current: `Sale` has 7 fields and no currency; `money.py` has only `to_cents` and `fmt`; there is no rates input ([onboarding](../../00-intake/onboarding.md#current-behavior-of-target-areas); `salesbook/model.py:5-13`, `salesbook/money.py:5-18`).
- Expected: as in Goal; nothing calls the new code yet (WI-003 and WI-004 wire it).
- Unchanged: Etsy and Shopify `Sale` construction and output (C-01); `to_cents`, `fmt`; integer cents (C-03); stdlib only (C-04); the 4 existing tests (C-05) — checked by AC-1.

## Run specification
Entry point `python3 -m unittest discover -s tests` from the repo root. Python 3 stdlib only (`decimal`, `dataclasses`, `csv`); record `python3 --version` in evidence. No seed, model or config file. Inputs: in-test `Sale` objects and temporary rates files. Metric: exact integer cents (NFR-001); threshold is equality.

## Out of scope
- KDP importer (WI-002); `load`, `summarize`, `render` (WI-003); CLI and stderr messages (WI-004).
- A `--rates` flag, fetching rates, the `eur_per_unit` direction (rejected in ADR-0001).
- `to_cents` EU thousands separators ([deferred](../../deferred.md)).

## Verification
1. `python3 -m unittest discover -s tests` — all tests pass, including the 4 existing ones.
2. `git diff --stat v0.3.0 -- tests/test_salesbook.py` — no output (valid before and after the commit).
3. After the commit: `git diff v0.3.0 HEAD -- salesbook tests` adds no non-stdlib import and `git diff --name-only v0.3.0 HEAD` lists no manifest (NFR-003); `git diff --name-only v0.3.0 HEAD -- '*.pyc'` prints nothing (D16 — compare commits, as tracked `.pyc` files are already modified in the working tree).

## Rollback
`git revert <WI-001 commit>`, under a minute. Nothing calls the new code yet and the tool writes no data, so the revert restores 0.3.0 behaviour exactly.
