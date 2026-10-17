---
id: design
type: design
status: approved
version: 2.0
depends_on: [brief, onboarding]
last_updated: 2026-10-17
---

# Solution design — salesbook

<!-- Every section answers "what must an executor know that the code will not tell them". Reference R/NFR IDs; structural choices get an ADR. Headings are link targets for work items: keep them stable. -->

## Overview
salesbook 0.4.0 adds a KDP importer to the existing local CLI. KDP sales are carried in their native currency, with the royalty as a second measure. A new `convert` step turns them into EUR with the owner's monthly rates file, after the month filter and before `summarize`. `render` appends a `refunded units` column and a royalty column only when the month has royalty-bearing sales (CR-001). A month with only Etsy and Shopify sales therefore prints byte-identical output to 0.3.0 (C-01, C-02, C-05). No new dependency, network, database or schedule is added (C-04). The design deliberately does not cover refunds outside KDP, a rates fetcher, an XLSX import, skipped-file reporting, or per-marketplace royalty.

```mermaid
flowchart LR
  F[export folder *.csv] --> L[load: skip rates.csv, detect, parse]
  L -->|Sale native| C[convert: month filter + EUR]
  L -->|Excluded| P[Q-007 policy in CLI]
  R[rates.csv] --> C
  C -->|Sale EUR| S[summarize] --> D[render TSV] --> O[stdout]
  C -.missing rate.-> E[stderr, exit 1, no summary]
  P -.fail.-> E
```

## Components
| Component / step | Responsibility | Implements | Owned data |
|---|---|---|---|
| `importers/kdp.py` (new) | `detect`, `parse` → `Sale` (native currency, royalty, refunded units — CR-001) or `Excluded`; Q-006 seams | R-001, R-002, R-003, R-007 | KNOWN_TYPES, REQUIRED |
| `importers/__init__.py` | Register `kdp` last in `IMPORTERS` | R-001 | — |
| `rates.py` (new) | `load_rates(path)`; `convert(sales, month, rates)` | R-005, R-006 | rates map |
| `money.py` | Add the rounding helper (`to_eur_cents`) | NFR-001, C-03 | — |
| `model.py` | `Sale` gains `currency`, `royalty` and `refunded` (CR-001); new `Excluded` | R-002, R-004, R-007 | — |
| `summary.py` | `load` skips `rates.csv` and separates out `Excluded`; `summarize` adds up royalty and refunded units; `render` adds the `refunded units` and royalty columns (CR-001) | R-002, R-004, R-007 | — |
| `__main__.py` | Wires the steps, applies the Q-007 policy, sends errors to stderr with exit 1 | R-006, R-007, C-02 | — |

## Data
### Sale
Seven existing fields unchanged (positional), plus `currency="EUR"`, `royalty: int | None = None` ([ADR-0002](../decisions/ADR-0002-currency-royalty-conversion.md)) and, after `royalty`, `refunded: int = 0` (CR-001): units refunded in the row, as a number ≤ 0 — units, not money, never converted. Etsy and Shopify keep the defaults. For KDP: `units` = `Net Units Sold` (R-002); `refunded` = `-int(Units Refunded)` (R-002, CR-001, Q-019); `revenue` = `to_cents(Avg. Offer Price without tax) × Net Units Sold` in native cents (R-003, Q-020); `royalty` = `to_cents(Royalty)`; `currency` = `Currency`; `order_id` = `""` (none in KDP, unused by the summary). Refunds never change `units`, `revenue` or `royalty` (CR-001, Q-020).

### Excluded
An unknown KDP row: channel, day, raw `Transaction Type`, line, source file ([ADR-0003](../decisions/ADR-0003-unknown-kdp-rows.md)). It never carries amounts into a total.

### Rates file
`<folder>/rates.csv`, header `month,currency,units_per_eur`, one file for all months, `Decimal` rates ([ADR-0001](../decisions/ADR-0001-rates-file.md); location Q-009, direction Q-010). Conversion divides by `units_per_eur`.

### Personal data
None. The KDP importer reads only the columns listed in [KDP importer](#kdp-importer). It never reads `Author Name`.

## Integrations
| External party | Purpose | Interface | Limits / terms | Failure handling |
|---|---|---|---|---|
| Amazon KDP | Monthly royalties report | Single CSV saved by hand by the owner (Q-005); no API | n/a: the owner's own report, read locally | Header drift → file not detected → skipped (RISK-005); unknown row types → `Excluded` (R-007) |
| Rate source (the owner's choice, e.g. ECB reference rates) | Values for `rates.csv` | Typed in by hand | ECB quotes units of currency per 1 EUR, published "for information only" | Missing or malformed rate → run fails (R-006) |

## Pipeline graph
### KDP importer
- `REQUIRED` = the columns `parse` reads: `Royalty Date` (ISO `YYYY-MM-DD`), `Title`, `ASIN/ISBN`, `Transaction Type`, `Net Units Sold`, `Units Refunded` (CR-001), `Avg. Offer Price without tax`, `Royalty`, `Currency` — 9 columns. Add `Marketplace` only if the Q-006 channel seam reads it. No Etsy or Shopify header holds any of these columns (`Units Refunded` included, CR-001), and no KDP header holds `Sale Date` or `Lineitem name`, so no set is a subset of another export's header (RISK-005, conventions).
- Rows whose `Transaction Type` is outside `KNOWN_TYPES = {"Standard", "Standard - Paperback"}` become `Excluded`.
- **Q-006 seam:** two functions planning fills in, `channel_of(row) -> str` (lowercase, conventions) and `product_key(row) -> str`. Nothing else may assume a grouping. See [Open design questions](#open-design-questions).

### Load
`load(folder, excluded=None)` skips `rates.csv` before detection and still returns `(sales, skipped)` (C-05). `Excluded` records go to the caller's list, with `source` set to the file name. With no list given, `load` raises `UnknownRows` (R-007).

### Convert
`convert(sales, month, rates)` keeps the sales of the month and passes EUR sales through unchanged. It converts revenue and royalty per sale, with one `ROUND_HALF_UP` to whole cents each (NFR-001). It passes `refunded` through unchanged: units, no rate (CR-001). It collects every missing currency, then raises `MissingRates(month, currencies)` once (R-006).

### Summarize and render
- `summarize` adds a `royalty` entry per row: `None` until a sale brings an int. It also adds a `refunded` entry per row: an int that starts at 0 and sums `s.refunded` (CR-001). It raises if a non-EUR sale in the month reaches it (G-02).
- `render`: when any row has a royalty, it appends two columns after the channel columns, in this order: `refunded units` (CR-001), then `royalty (not in revenue)`. `refunded units` cells hold the integer (e.g. `-1`, `0`); royalty cells hold `fmt(royalty)` or stay empty. The TOTAL line then gets empty channel cells, the sum of refunded units (CR-001), and the royalty total. A month without a royalty-bearing sale (Etsy/Shopify only) has neither column and stays byte-identical to 0.3.0 (C-05, CR-001).
- The units, units TOTAL, revenue, revenue TOTAL and channel cells are computed exactly as today and never read `royalty` or `refunded`: units stay net and refunded is never added into units or revenue (R-002, R-004, M-02, CR-001). The sort order is unchanged.

### CLI
`load(folder, excluded=[])` → `load_rates` if `rates.csv` exists → `convert` → Q-007 policy on in-month `Excluded` → `print(render(summarize(...)))`. `MissingRates`, `UnknownRows` and a malformed rates file print one message to stderr, return 1 and print nothing on stdout.

## Models and assets
| Engine / model / library / dataset | Source | Hash / version | Licence |
|---|---|---|---|
| Python stdlib (`csv`, `decimal`, `dataclasses`, `argparse`) | Python 3.14 (inferred, onboarding) | interpreter version | PSF |
| `samples/kdp-royalties-2026-09.csv` | Owner's KDP export | git | Owner's own data |

## Compute budget
n/a: a local run over a few CSV files, with no paid compute or API (C-04).

## Evaluation
n/a beyond [Verification strategy](#verification-strategy). The output goes to stdout and is not stored, so there is no lineage to keep.

## Process flow
Run by hand monthly, no schedule. The owner saves the exports into the folder and adds the month's USD and GBP rows to `rates.csv` if KDP has non-EUR sales. Then the owner runs `python3 -m salesbook summary --month YYYY-MM <folder>` (C-02).

## Idempotency and retries
Read-only: a re-run over the same files prints identical output, because the glob is sorted and there are no side effects. A failed run is fixed by editing the inputs and running again.

## Human approval points
The owner is the only actor. The rates are the only human-entered numbers, and the tool never guesses one (R-006).

## Kill switch and alerting
n/a: manual run, nothing scheduled. Failure means a non-zero exit plus a single message on stderr.

## Security
n/a: no secrets, no network, no buyer data (see [Personal data](#personal-data)).

## Verification strategy
All checks are `unittest` runs with `python3 -m unittest discover -s tests`. Evidence is the test run output.
- **NFR-002 / C-05:** the 4 existing tests stay untouched. A new golden test asserts that `render` over `tests/data` equals the 0.3.0 output (RISK-004).
- **Fixtures (RISK-001):** `tests/data_kdp/` holds a copy of the sample plus a test `rates.csv` with made-up round rates; a second folder holds the unknown-row and missing-rate cases. **M-01 / NFR-001:** KDP units = 13. With the test rates USD 1.25 and GBP 0.80 units per EUR, hand computation gives a revenue of 2158+1698+1995+1796 = **7647** cents and a royalty of 490+386+1213+1027 = **3116** cents. The royalty includes a half-up case: 970/0.80 = 1212.5 → 1213. Refunded units total = **−1** (`B0FAKE0002` −1, `B0FAKE0001` 0); units 13, revenue 7647 and royalty 3116 are unchanged by it (R-002, CR-001). Units per product depend on Q-006.
- **R-004 / M-02:** revenue TOTAL = gross only; the royalty column total = 3116; the `refunded units` column sits before the royalty column and its TOTAL = −1 (CR-001); neither column for `tests/data`.
- **R-006 / M-02:** CLI test with GBP missing: exit 1, stderr names `GBP` and `2026-09`, stdout is empty.
- **R-007:** `load` without a list raises on an unknown type; the CLI test follows the Q-007 answer.
- **RISK-002 / RISK-005:** `rates.csv` is in neither `sales` nor `skipped`; each header is detected only by its own importer.
- **NFR-003:** the diff review finds no non-stdlib import and no manifest.

## Operability
Local release 0.4.0 (bump `__init__.py`, git tag). Rollback is `git checkout v0.3.0`. There is no deployment, backup or monitoring. Do not stage `__pycache__` (conventions).

## Decisions
| ADR | Decision | Status |
|---|---|---|
| [ADR-0001](../decisions/ADR-0001-rates-file.md) | `rates.csv` in the export folder, skipped by `load`; `month,currency,units_per_eur`; optional unless needed | draft — owner decided Q-009, Q-010 |
| [ADR-0002](../decisions/ADR-0002-currency-royalty-conversion.md) | `Sale` carries currency and royalty; `convert` after the month filter; per-sale half-up cents | draft — owner accepted Q-011 |
| [ADR-0003](../decisions/ADR-0003-unknown-kdp-rows.md) | Unknown KDP rows → `Excluded`; Q-007 policy applied in the CLI | draft — owner accepted Q-011 |

## Open design questions
<!-- optional -->
| ID | Question | Answer (2026-10-17) | Status |
|---|---|---|---|
| Q-009 | Where does the rates file live? (`rates.csv` in the export folder / `--rates PATH` flag / both) | "rates.csv in the export folder — I keep one folder per month anyway." | answered → ADR-0001 |
| Q-010 | Which direction is the rate written in? (`units_per_eur` / `eur_per_unit`) | "units_per_eur — I'll copy the ECB number as is." | answered → ADR-0001 |
| Q-011 | Which ADRs not put to the owner individually are accepted as recommended? (ADR-0002, ADR-0003) | "Accept both ADR-0002 and ADR-0003 as recommended." | answered |

Seams left open for planning:
- Q-006 fills in `channel_of` and `product_key`. Options: `"kdp"` or `"kdp-<marketplace>"`; key `ASIN/ISBN`, `Title`, or a mapping to existing SKUs. The mapping is a second owner-maintained file and test, the largest option against C-07. Keying by `Title` can merge a book with an Etsy item that has no SKU and the same name. Whether paperback and ebook split follows from the key chosen; the sample cannot show it, since each title appears in one format only. The royalty column stays one column under every answer.
- Q-007 picks fail or report in the CLI ([ADR-0003](../decisions/ADR-0003-unknown-kdp-rows.md#consequences)).

## Risks accepted in this phase
<!-- optional -->
<!-- New risks found in this phase and accepted by the owner (Q-nnn). The approved risk register is not edited; release-readiness reads these sections too. -->
| ID | Risk | Likelihood | Impact | Response (owner answer) |
|---|---|---|---|---|
