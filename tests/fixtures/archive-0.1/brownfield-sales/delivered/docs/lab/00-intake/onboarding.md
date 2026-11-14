---
id: onboarding
type: onboarding
status: approved
version: 1.0
depends_on: [intake]
last_updated: 2026-10-17
---

# Onboarding — salesbook

<!-- Facts only, each with file evidence. Nothing an executor can derive cheaply by reading the code. No repository tour. -->

## Target areas
<!-- The next intended change, as stated by the owner; onboarding is scoped to these areas. -->
Next change (owner, [intake](intake.md#description)): Amazon KDP sales (coloring books, planners) appear in the same monthly summary as Etsy and Shopify, per product and per channel.

Areas surveyed: `salesbook/importers/` (`__init__.py`, `etsy.py`, `shopify.py`; a new KDP importer goes here), `salesbook/summary.py` (load, summarize, render), `salesbook/model.py` (`Sale`), `salesbook/money.py`, `salesbook/__main__.py` (CLI), `tests/test_salesbook.py` + `tests/data/`, `samples/kdp-royalties-2026-09.csv`.

## Build, test, run
| Action | Command | Verified |
|---|---|---|
| Install | none — no manifest, stdlib only | n/a — nothing to install (no `pyproject.toml`, `setup.py` or `requirements*.txt`) |
| Test | `python3 -m unittest discover -s tests` (from repo root) | yes — 2026-10-17: "Ran 4 tests … OK" |
| Run | `python3 -m salesbook summary --month 2026-09 tests/data` | yes — 2026-10-17: TSV with `etsy`, `shopify` columns, 3 products, `TOTAL 8 3733.00` |
| Run (KDP baseline) | `python3 -m salesbook summary --month 2026-09 samples/` | yes — 2026-10-17: header + `TOTAL 0 0.00`; the KDP file is skipped silently |

CI: none. Side effect: every run rewrites tracked `__pycache__/*.pyc` files (no `.gitignore`).

## Stack
- Python 3.14 — inferred from `__pycache__/*.cpython-314.pyc`; no version declared anywhere.
- Stdlib only: `argparse`, `csv`, `dataclasses`, `decimal`, `datetime`, `pathlib`, `unittest` — `salesbook/*.py` imports.
- Data: CSV exports in one folder, non-recursive glob, read as `utf-8-sig` — `salesbook/summary.py:11-12`. No database.
- Delivery: local CLI, version `0.3.0` — `salesbook/__init__.py:2`, git tag `v0.3.0`.

## Inferred product intent
<!-- What the product does and for whom, inferred from code and docs. Each claim marked confirmed (owner answer Q-nnn) or as needing clarification. -->
- salesbook is the owner's own monthly overview of revenue and units per product and per channel; not accounting, not tax — confirmed (Q-001).
- "Revenue" means gross sales before fees (price × units) — `salesbook/model.py:13`; confirmed (Q-001).
- Reporting currency is EUR; Etsy and Shopify exports are always in EUR — confirmed (Q-001).
- Personal data (intake caveat): no buyer data is stored or printed. Importers read a column whitelist (`importers/etsy.py:17-20`, `importers/shopify.py:17-20`), `Sale` has no buyer fields (`model.py:5-13`), `render` prints only sku, title, units, amounts (`summary.py:40-45`). Shopify `Name` is the order number; KDP `Author Name` is the owner's pen name. The Lite tier stands.

## Owner answers
| ID | Question | Answer (2026-10-17) | Status |
|---|---|---|---|
| Q-001 | Is the inferred intent correct (own overview, gross revenue, EUR, shop channels in EUR)? | "correct as stated; it's for my own overview, not accounting, and the shop channels are in EUR." | answered |
| Q-002 | How should USD/GBP KDP amounts be converted? | "a small rates file I fill in each month (one rate per currency per month) is what I'd like; a missing rate should fail the run." | answered |
| Q-003 | Which KDP figure feeds the revenue column? | "keep the summary comparable: gross in revenue, and the royalty shown in its own clearly labelled column; never mix the two silently." | answered |
| Q-004 | How should KDP refunds count? | "net units should count." (`Net Units Sold` for units and revenue) | answered |
| Q-005 | What does the real monthly KDP export contain? | "I always save it as a single CSV like the sample; I don't know whether KENP or free-promo rows show up in other months." | answered (format); row types unknown → Q-007 |
| Q-006 | KDP grouping: one `kdp` column or one per marketplace; products keyed by ASIN/ISBN or mapped to existing SKUs; paperback and ebook as one product or two? | "I don't know yet — leave it for planning." | open — owner, decide at `/ai-lab:plan` |
| Q-007 | Do KENP page-read or free-promotion rows appear in some months, and how should a row type the importer does not know be handled (fail the run naming it, or report it outside the totals)? | from Q-005: unknown | open — owner, decide at `/ai-lab:plan` |
| Q-008 | Where should this change enter the lifecycle? | "design, then planning; keep the design short, it's my own small tool and I have a couple of evenings." | answered |

## Current behavior of target areas
| Area | Current behavior | Evidence (file#line or test) |
|---|---|---|
| CLI | `summary <folder> --month YYYY-MM` → `load`, ignores `skipped`, prints `render(summarize(...))`, returns 0 | `salesbook/__main__.py:7-16` |
| Load | Sorted `*.csv`, non-recursive; each file goes to the first importer whose `detect(header)` is true, in `IMPORTERS` order; otherwise appended to `skipped` | `salesbook/summary.py:9-20` |
| Etsy importer | Date `MM/DD/YY`; revenue `to_cents(Price) × Quantity`; SKU = `SKU` or `Item Name` | `salesbook/importers/etsy.py:13-21` |
| Shopify importer | Date = first 10 chars of `Created at`; revenue `to_cents(Lineitem price) × qty`; SKU = `Lineitem sku` or name | `salesbook/importers/shopify.py:13-21` |
| Summarize | Keeps sales in the month; groups by `sku`: first non-empty title, summed units, summed revenue, revenue per channel | `salesbook/summary.py:23-35` |
| Render | TSV header `sku,title,units,revenue` + channel columns sorted alphabetically; rows by revenue desc; `TOTAL` sums units and revenue across all channels | `salesbook/summary.py:38-46` |
| Money | Amounts are `int` cents; `to_cents` strips `€ $ £` — the currency is discarded | `salesbook/money.py:1,7` |
| KDP today | No importer; the sample header matches neither Etsy nor Shopify `REQUIRED`, so the file is skipped silently | `samples/kdp-royalties-2026-09.csv:1`, `salesbook/summary.py:15-18`; verified run above |
| KDP sample | Columns `Royalty Date` (ISO), `Title`, `ASIN/ISBN`, `Marketplace`, `Royalty Type`, `Transaction Type` (`Standard`, `Standard - Paperback`), `Units Sold`, `Units Refunded`, `Net Units Sold`, `Avg. List/Offer Price without tax`, `Royalty`, `Currency` (USD/EUR/GBP); 13 net units; royalty ≠ price × units | `samples/kdp-royalties-2026-09.csv:1-5` |

## Risky areas and observed pitfalls
| Area | Pitfall | Evidence |
|---|---|---|
| Existing tests | A KDP fixture dropped into `tests/data/` breaks 2 tests: the channel set is asserted as exactly `{"etsy","shopify"}` and `kdp` sorts between them in the header | `tests/test_salesbook.py:7,20,22-24,33-35`, `summary.py:39` |
| Currency | `Sale` has no currency field and TOTAL adds all cents; mixed USD/EUR/GBP would be summed as one currency | `money.py:7`, `model.py:5-13`, `summary.py:33-34,44` |
| Measures | `Sale.revenue` is gross; there is no field for a royalty — a second measure needs a model and render change | `model.py:13`, `summary.py:26,34` |
| Importer detection | First match wins; a new `REQUIRED` set must not be a subset of another export's header | `summary.py:15`, `importers/*.py:6-10` |
| Rates file location | Any `*.csv` in the export folder is globbed by `load`; a rates CSV placed there would be skipped or misdetected | `summary.py:11-18` |
| Refunds | No refund handling in any channel today | `summary.py:32-34` |
| `Sale.order_id` | Required but unused by the summary; KDP has no order ID | `model.py:8` |
| `to_cents` | EU thousands (`1.234,50`) parse wrong; KDP sample uses dot decimals, safe today | `money.py:10-13` (deferred) |
| Errors | No error handling; one malformed row crashes the run | `importers/etsy.py:17-18` |
| Git hygiene | Tracked `__pycache__`, no `.gitignore`; do not commit `.pyc` with a work item | `git status` |

Out-of-scope findings are logged in [deferred](../deferred.md).

## Existing documentation
<!-- optional -->
<!-- Links only. Never copy. -->
- `README.md` — usage and test command.

## Lifecycle entry point
<!-- Planning (small, clear change; brief approved as baseline) or Definition (new capability). Decided with the owner. -->
**Design, then planning** (Q-008). The baseline brief is approved at GATE-0; discovery (the product exists) and definition (the change is clear, the brief covers it) are skipped. Design is kept, short, because the change touches shared structure: `Sale` gains currency and royalty, `render` gains a royalty column, and the rates file is a new input that collides with the `load` glob (`salesbook/summary.py:11-18`).
