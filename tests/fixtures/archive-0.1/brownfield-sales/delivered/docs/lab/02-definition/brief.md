---
id: brief
type: brief
status: approved
version: 2.0
depends_on: [intake, onboarding]
last_updated: 2026-10-17
---

# Brief — salesbook

<!-- Baseline brief (brownfield): Goals, Requirements and Scope cover the next change only — KDP sales in the monthly summary. The rest of the product is existing behaviour, held by the constraints. -->

## Problem and value
The owner sells digital planners and trackers on Etsy and Shopify and self-publishes coloring books and planners on Amazon KDP. salesbook gives them a monthly overview of revenue and units per product and per channel for their own use, not accounting (Q-001). KDP royalty exports are skipped without a word today ([onboarding](../00-intake/onboarding.md#current-behavior-of-target-areas)), so a whole channel is missing from the overview. Adding it must not make the totals untrustworthy: KDP reports in USD, EUR and GBP and gives royalties as well as prices.

## Goals
| ID | Goal (outcome, not feature) | Horizon |
|---|---|---|
| G-01 | The owner sees KDP sales in the same monthly summary as Etsy and Shopify, per product and per channel, with gross revenue comparable across channels | next release (0.4.0) |
| G-02 | The owner can trust every total: amounts in different currencies or of different measures (gross vs royalty) are never summed silently | next release (0.4.0) |

## Success metrics
| ID | Metric | Target | Measured how | Goal |
|---|---|---|---|---|
| M-01 | KDP rows of `samples/kdp-royalties-2026-09.csv` reflected in the September 2026 summary | all 4 rows; KDP units = 13 (net); KDP refunded units = −1 (CR-001); KDP revenue = hand-computed EUR gross for the test rates | unit test on a KDP fixture | G-01 |
| M-02 | Silent mixing cases | 0: a missing rate fails the run with no summary; royalty never appears in a revenue cell or the revenue TOTAL | unit tests | G-02 |

## Users and actors
- Owner (sole user) — runs the summary each month over a folder of exports and fills in a small rates file for that month.
- Amazon KDP — source of the monthly royalties CSV (single CSV, saved by the owner, Q-005).
- Etsy, Shopify — existing export sources, unchanged.

## Requirements
<!-- Functional only. Each traces to a goal. Write what, not how. -->
| ID | Requirement | Priority (must/should/could) | Goal |
|---|---|---|---|
| R-001 | A KDP royalties CSV in the export folder (header as in `samples/kdp-royalties-2026-09.csv`) is recognised and its rows enter the monthly summary as KDP sales; channel-column and product grouping follow Q-006 | must | G-01 |
| R-002 | KDP units are `Net Units Sold` (Q-004); in addition, `Units Refunded` is shown as negative units in its own clearly labelled column, never added into units, revenue or any TOTAL other than its own (CR-001, Q-019, Q-020) | must | G-01 |
| R-003 | KDP revenue is `Avg. Offer Price without tax` × `Net Units Sold`, converted to EUR (Q-003, Q-004) | must | G-01 |
| R-004 | The KDP royalty is shown in its own clearly labelled column, converted to EUR, and is never added into a revenue cell or the revenue TOTAL (Q-003) | must | G-02 |
| R-005 | Non-EUR KDP amounts are converted with one rate per currency per month, read from a small rates file the owner maintains (Q-002) | must | G-02 |
| R-006 | When a rate needed for the requested month is missing, the run fails with a message naming the currency and month, and prints no summary (Q-002) | must | G-02 |
| R-007 | A KDP row whose transaction type the importer does not know is never silently counted or silently dropped; whether the run fails naming it or reports it outside the totals is Q-007 | must | G-02 |

## Scope
- KDP importer and its inclusion in the summary: R-001, R-002, R-003.
- Royalty column: R-004.
- Monthly rates file and the missing-rate failure: R-005, R-006.
- Unknown KDP row types: R-007.

## Non-goals
- Any change to Etsy or Shopify parsing, revenue meaning or currency (they stay EUR, unconverted).
- Refund handling for Etsy or Shopify.
- Accounting, tax or payout reconciliation figures.
- XLSX or multi-sheet KDP downloads (the owner always saves a single CSV, Q-005).
- The findings in [deferred](../deferred.md): reporting skipped files, the Shopify multi-line date crash, `to_cents` EU thousands, `.gitignore` for `__pycache__`, general malformed-row handling.
- Any other channel or report.

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Existing behaviour: Etsy and Shopify parsing and revenue (price × units, before fees) stay as they are | `salesbook/importers/etsy.py:13-21`, `salesbook/importers/shopify.py:13-21`, `salesbook/model.py:13` |
| C-02 | Existing behaviour: the CLI `python3 -m salesbook summary --month YYYY-MM <dir>` keeps working as invoked today | `salesbook/__main__.py:7-16`, intake known constraints |
| C-03 | Existing behaviour: amounts are integer cents, never float | `salesbook/money.py:1` |
| C-04 | Existing behaviour: stdlib only, no install step | no manifest; imports in `salesbook/*.py` |
| C-05 | Existing behaviour: the 4 existing tests keep passing unchanged | `tests/test_salesbook.py`; verified 2026-10-17 |
| C-06 | Reporting currency is EUR; Etsy and Shopify amounts are already EUR | Q-001 |
| C-07 | Effort budget: a couple of evenings for the whole change, design included; keep the design short | Q-008 |

## Quality bar
<!-- Lite replaces nfr.md with the few NFRs that matter. Each traces to a G or C. -->
| ID | Requirement (measurable) | Traces | Verification |
|---|---|---|---|
| NFR-001 | Converted KDP revenue and royalty totals for the sample match hand-computed EUR cents exactly for the test rates | C-03, G-02 | unit test |
| NFR-002 | `python3 -m unittest discover -s tests` passes, including the 4 existing tests unchanged | C-05 | run the command |
| NFR-003 | No third-party dependency added | C-04 | no manifest or non-stdlib import in the diff |

## Risks
| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| RISK-001 | A KDP fixture placed in `tests/data/` breaks 2 existing tests (channel set and header assertions) | high | low | Mitigate: KDP fixture in its own folder (conventions) |
| RISK-002 | A rates CSV in the export folder is globbed by `load` and skipped or misdetected as an export | medium | medium | Mitigate: design or planning fixes the rates file's location and detection |
| RISK-003 | Real KDP exports contain row types absent from the single sample (KENP page reads, free promotions) | medium | medium | Mitigate: R-007; owner settles handling in Q-007 at planning |
| RISK-004 | Adding currency and royalty to `Sale` and `render` touches the shared model and output for every channel | medium | medium | Mitigate: C-01, C-05 and NFR-002 hold existing behaviour; design or planning bounds the change |
| RISK-005 | The KDP header format changes between months (only one sample exists), so detection misses the file and it is skipped silently | low | high | Mitigate: detection on the minimum column set needed; deferred skipped-file reporting would surface it |

## Assumptions carried
<!-- optional -->
<!-- A-nnn from discovery still unproven, and what happens if false. -->
| ID | Assumption | If false |
|---|---|---|
| A-001 | The September 2026 sample header is representative of every monthly KDP export | KDP files are skipped silently (RISK-005) |

## Open questions
<!-- optional -->
- Q-006 — KDP grouping (one column or per marketplace; product key; paperback vs ebook). Owner, at `/ai-lab:plan`.
- Q-007 — handling of unknown KDP row types (fail or report outside totals). Owner, at `/ai-lab:plan`.
