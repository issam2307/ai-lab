---
id: backlog
type: backlog
status: approved
version: 2.0
depends_on: [brief, onboarding, design, ADR-0001, ADR-0002, ADR-0003, quality]
last_updated: 2026-10-17
---

# Backlog — salesbook

<!-- Written by ai-lab:backlog-planner. Outline approved by the owner (Q-013); item files written in draft mode with Q-006 and Q-007 answered (Planning decisions). -->

## Delivery order
<!-- Topological order: every item comes in a later wave than each item it depends on. Items in one wave are parallel-safe (no shared files). -->
| Wave | Item | Epic | Depends on | Size | Hours |
|---|---|---|---|---|---|
| 1 | WI-001 `Sale` currency and royalty, rates file and EUR conversion | none | ADR-0001, ADR-0002 | M | 1.5 |
| 2 | WI-002 KDP importer (detect, parse, `Excluded`; Q-006: channel `kdp`, key `ASIN/ISBN`) | none | WI-001, ADR-0003, Q-006 | S | 1.0 |
| 3 | WI-005 KDP refunded units: `Sale.refunded`, importer reads `Units Refunded` (CR-001) | none | WI-001, WI-002 | S | 1.0 |
| 4 | WI-003 KDP in the summary: register importer, `load` skips `rates.csv`, `refunded units` and royalty columns, golden test (CR-001: refunded column) | none | WI-001, WI-002, WI-005 | M | 1.75 |
| 5 | WI-004 CLI wiring: rates, conversion, failures on stderr, Q-007 = fail | none | WI-003, Q-007 | M | 1.0 |

Hours = elapsed time per item: executor session, verification run, and the owner's readiness and acceptance review. The total is 6.25 h with the owner's answers (Q-006 = `kdp` + `ASIN/ISBN`, Q-007 = fail), which are also the cheapest options. CR-001 added 1.25 h over the 5 h of Q-012 (C-07); the owner accepted the overrun (Q-021). The 0.4.0 release (version bump, tag) is not included.

Planned files (profile, count against `max_files`):
- WI-001 (processing-pipeline, modify, 4/4): `salesbook/model.py` (`Sale.currency`, `Sale.royalty`, `Excluded`), `salesbook/money.py` (`to_eur_cents`), `salesbook/rates.py` (new: `load_rates`, `convert`, `MissingRates`), `tests/test_rates.py`.
- WI-002 (processing-pipeline, new, 3/4): `salesbook/importers/kdp.py`, `tests/test_kdp.py`, `tests/data_kdp/kdp-royalties-2026-09.csv` (copy of the sample).
- WI-005 (processing-pipeline, modify, 3/4, CR-001): `salesbook/model.py` (`Sale.refunded`), `salesbook/importers/kdp.py` (`Units Refunded` in `REQUIRED`, `refunded = -int(Units Refunded)`), `tests/test_kdp.py`. WI-002 stays accepted; this is its CR-001 rework.
- WI-003 (processing-pipeline, modify, 4/4): `salesbook/summary.py`, `salesbook/importers/__init__.py`, `tests/test_kdp_summary.py` (M-01 and the 0.3.0 golden test), `tests/data_kdp/rates.csv` (USD 1.25, GBP 0.80).
- WI-004 (automation, modify, 5/6): `salesbook/__main__.py`, `tests/test_cli.py`, `tests/data_kdp_cases/missing-gbp/` (sample copy + `rates.csv` with no GBP rate), `tests/data_kdp_cases/unknown-type/kdp-royalties-2026-09.csv` (EUR rows + one in-month `KENP Read` row). The two failure cases sit in separate folders so each failure can be tested on its own.

How the owner's answers apply:
- Q-006 (answered): `channel_of(row) = "kdp"` and `product_key(row) = ASIN/ISBN` in WI-002 ([design](../03-design/design.md#kdp-importer)); paperback and ebook are separate products. `REQUIRED` does not include `Marketplace`. The per-product and per-channel expectations in WI-003's test follow from this (`B0FAKE0001`: 5 units; `B0FAKE0002`: 8 units). The M-01 totals (13 units, 7647, 3116) do not depend on it.
- Q-007 (answered): fail. In WI-004, an in-month `Excluded` record prints each type with file and line on stderr, exits 1 and prints nothing on stdout ([ADR-0003](../decisions/ADR-0003-unknown-kdp-rows.md#consequences)).
- DoR R1 and R2 ([quality](quality.md#definition-of-ready)) are met for WI-002 and WI-004. WI-001 and WI-003 do not depend on either answer.

Safe after every wave: the `kdp` importer is registered in WI-003, in the same item as the `summarize` guard against non-EUR sales, so a run from the working tree is never silently wrong between waves. After WI-002, the output is still 0.3.0. After WI-003, a USD/GBP or unknown-row month stops with an error until WI-004 lands.

## Coverage
<!-- One row per requirement R-nnn in the brief: the items that deliver it, or "deferred — <reason, owner answer Q-nnn or Supersedes line>". lab_check refuses uncovered requirements at the gate. -->
| Requirement | Work items |
|---|---|
| R-001 | WI-002 (detect, parse, grouping per Q-006), WI-003 (registered, enters the summary), WI-004 (CLI end to end) |
| R-002 | WI-002 (`Net Units Sold`), WI-005 (`Sale.refunded` from `Units Refunded`, CR-001), WI-003 (13 units and the `refunded units` column with −1 in the summary, M-01, CR-001) |
| R-003 | WI-002 (native gross cents), WI-001 (EUR conversion), WI-003 (revenue in EUR in the summary, NFR-001) |
| R-004 | WI-001 (`Sale.royalty`, royalty converted), WI-003 (`royalty (not in revenue)` column, never in revenue or TOTAL) |
| R-005 | WI-001 (`load_rates`, `convert`), WI-004 (`<folder>/rates.csv` read by the CLI) |
| R-006 | WI-001 (`MissingRates` collects every currency), WI-004 (stderr names currency and month, exit 1, empty stdout) |
| R-007 | WI-002 (`Excluded` for unknown types), WI-003 (`load` raises `UnknownRows` with no collector), WI-004 (Q-007 = fail) |

## Planning decisions
<!-- optional -->
<!-- Owner answers taken during planning (milestone cut, deferrals, scope calls). Supersedes lines go here too. -->
| ID | Question | Answer | Date |
|---|---|---|---|
| Q-006 | KDP grouping: (a) channel column — one `kdp` or one per marketplace; (b) product key — `ASIN/ISBN`, `Title`, or mapped to existing SKUs | (a) "One `kdp` column (Recommended) — KDP is my third channel "kdp"." (b) "By ASIN/ISBN (Recommended)." → `channel_of(row) = "kdp"`; `product_key(row) = ASIN/ISBN`; paperback and ebook are separate products | 2026-10-17 |
| Q-007 | Unknown KDP row type: fail the run naming it, or report it outside the totals? | "Fail the run (Recommended) — I'd rather know than get quietly wrong totals." → ADR-0003 consequence "fail" applies in the CLI | 2026-10-17 |
| Q-012 | C-07: hours left for this change after design? | "5 h or more — a couple of evenings is what I have." | 2026-10-17 |
| Q-013 | Outline: write as outlined, trim to fit, or change order/first slice? | "Write the items as outlined (Recommended)." → 4 items, 5.0 h (fits Q-012) | 2026-10-17 |
| Q-019, Q-020, Q-021 | CR-001: how refunded KDP units appear; whether revenue changes; budget overrun | Separate negative `refunded units` column, units and TOTAL stay net; revenue stays price × net units; +1.25 h accepted ([CR-001](../changes/CR-001-kdp-refunds-negative-units.md)) | 2026-10-17 |
| Q-014 | Should WI-001 carry the `money` risk flag? | "No `money` flag (Recommended) — it is not accounting and the cents are locked by tests." → WI-001 keeps `wide-footprint` only | 2026-10-17 |

## Risks accepted in this phase
<!-- optional -->
<!-- New risks found in this phase and accepted by the owner (Q-nnn). The approved risk register is not edited; release-readiness reads these sections too. -->
| ID | Risk | Likelihood | Impact | Response (owner answer) |
|---|---|---|---|---|
