---
id: release-0.4.0
type: release
status: approved
version: 1.0
depends_on: [backlog, brief, design]
last_updated: 2026-10-17
---

# Release 0.4.0 — salesbook

## Scope
| Item | Execution | Acceptance record |
|---|---|---|
| WI-001 `Sale` currency and royalty, rates file and EUR conversion | accepted | [WI-001 acceptance](../reviews/WI-001-acceptance-1.md), [evidence](../evidence/WI-001-1.md) |
| WI-002 KDP importer (detect, parse, `Excluded`) | accepted | [WI-002 acceptance](../reviews/WI-002-acceptance-1.md), [evidence](../evidence/WI-002-1.md) |
| WI-005 KDP refunded units (CR-001) | accepted | [WI-005 acceptance](../reviews/WI-005-acceptance-1.md), [evidence](../evidence/WI-005-1.md) |
| WI-003 KDP in the summary, refunded and royalty columns | accepted | [WI-003 acceptance](../reviews/WI-003-acceptance-1.md), [evidence](../evidence/WI-003-1.md) |
| WI-004 CLI wiring: rates, conversion, failures on stderr | accepted | [WI-004 acceptance](../reviews/WI-004-acceptance-1.md), [evidence](../evidence/WI-004-1.md) |

## Readiness checks
| Check | Result | Evidence |
|---|---|---|
| All scoped items accepted | pass — 5/5 accepted, each with an ACCEPT row in the gate log | `lab_check.py release-check` 2026-10-17; acceptance records above |
| Every in-scope requirement covered by an accepted item | pass — R-001 to R-007 each delivered by accepted items; nothing deferred | [backlog Coverage](../04-plan/backlog.md#coverage) |
| NFR evidence present | pass — NFR-001: 7647 revenue / 3116 royalty cents and the 970/0.80 → 1213 half-up case asserted ([WI-001](../evidence/WI-001-1.md), [WI-003](../evidence/WI-003-1.md), [WI-005](../evidence/WI-005-1.md)); NFR-002: `python3 -m unittest discover -s tests` → `Ran 51 tests … OK` on 2026-10-17, `tests/test_salesbook.py` unchanged since v0.3.0 ([WI-003](../evidence/WI-003-1.md), [WI-004](../evidence/WI-004-1.md)); NFR-003: no manifest in the repo, every import in `salesbook/` and `tests/` is stdlib or local | [brief Quality bar](../02-definition/brief.md#quality-bar) |
| Open risks closed or accepted | pass — RISK-001 mitigated by WI-002 (fixtures in `tests/data_kdp/`); RISK-002 by WI-003 (`rates.csv` dropped by name, `summary.py:10`); RISK-003 by WI-002/WI-004 (unknown rows fail the run, Q-007); RISK-004 by WI-003 (golden test, 4 existing tests unchanged); RISK-005 accepted by the owner (Q-034); CR-001's earlier-month refund risk accepted (Q-035); ADR-0001's renamed-rates-file residual accepted (Q-036). The design and backlog "Risks accepted in this phase" sections are empty | [brief Risks](../02-definition/brief.md#risks), [CR-001](../changes/CR-001-kdp-refunds-negative-units.md#cost-of-change), [ADR-0001](../decisions/ADR-0001-rates-file.md#consequences) |
| Rollback / recovery path ready | pass — `git checkout v0.3.0`; salesbook stores no data, and the owner's export folders and `rates.csv` are only read | [design Operability](../03-design/design.md#operability) |

Owner decisions taken at release readiness (2026-10-17):

| ID | Question | Answer |
|---|---|---|
| Q-022 | Deferred: unrecognised CSV files skipped silently | "Later — a warning would be nice but it's not urgent." |
| Q-023 | Deferred: Shopify multi-line order date crash | "Later — it's a known annoyance and not intended, but not for this release." |
| Q-024 | Deferred: `to_cents` EU thousands separators | "Later." |
| Q-025 | Deferred: `.pyc` tracked, no `.gitignore` | "Drop: already fixed by 5a4ea5d." |
| Q-026 | Deferred: one malformed Etsy/Shopify row crashes the run | "Later." |
| Q-027 | Deferred: lab artifacts show Q-006/Q-007 open and ADRs "draft" | "Later." |
| Q-028 | Deferred: DoD check D16 can never pass | "Later." |
| Q-029 | Deferred: `load_rates` accepts an empty or non-ISO currency | "Later." |
| Q-030 | Deferred: `date.fromisoformat` differs between Python 3.10 and 3.11+ | "Later." |
| Q-031 | Deferred: `_day_or_none` raises `TypeError` on a missing `Royalty Date` | "Later." |
| Q-032 | Deferred: `Sale.channel` comment omits `"kdp"` | "Later." |
| Q-033 | Deferred: malformed `--month` ends in a traceback | "Later." |
| Q-034 | RISK-005: KDP header drift → file skipped silently (skipped-file reporting deferred) | "Accept and ship — I'll check the KDP line appears each month." |
| Q-035 | CR-001: refunds of earlier-month sales can show refunded units with zero or negative net units | "Accept and ship." |
| Q-036 | ADR-0001 residual: a rates file under another name is skipped silently (a needed rate still fails the run) | "Accept and ship." |
| Q-037 | `__version__` still `"0.3.0"`; no item covers the bump | "Ship with \"0.3.0\" — I don't want to edit the code by hand; list it as a known limitation and bump it in the next release." |

## Delivery notes
**New**
- Amazon KDP: a KDP royalties CSV in the month's export folder is recognised and appears as a third channel `kdp`, one product per ASIN/ISBN (paperback and ebook separate).
- KDP units are `Net Units Sold`; revenue is `Avg. Offer Price without tax` × net units, converted to EUR.
- Two new columns, both outside revenue and the revenue TOTAL: `refunded units` (KDP `Units Refunded` as negative units) and `royalty (not in revenue)` (KDP royalty in EUR).
- Rates: put a `rates.csv` (`month,currency,units_per_eur`, e.g. the ECB figure) in the export folder. It is needed only when the month has USD or GBP sales.

**Changed**
- The run now fails, with a message on stderr, exit 1 and no summary, when a rate needed for the month is missing (naming the currency and month) or when a KDP row type is unknown (naming the type, file and line).
- Months with only Etsy and Shopify sales print exactly the 0.3.0 output. The invocation `python3 -m salesbook summary --month YYYY-MM <dir>` is unchanged.

**Known limitations**
- A KDP export whose header changes, or any unrecognised CSV, is still skipped without a message: check that the KDP line appears each month (RISK-005, Q-034).
- A rates file saved under any name other than `rates.csv` is skipped without a message; with USD or GBP sales the run still fails on the missing rate, so totals are never silently wrong (Q-036).
- Refunds in a month's KDP report can belong to sales of an earlier month, so a product can show refunded units with zero or negative net units (Q-035).
- `salesbook.__version__` still reports `0.3.0`; it is bumped in the next release (Q-037).
- Inherited from 0.3.0 and deferred: Shopify multi-line orders and malformed Etsy/Shopify rows end in a traceback; `to_cents` misreads EU thousands separators; a malformed `--month` ends in a traceback.

**Roll back**: `git checkout v0.3.0`. Nothing to restore: salesbook only reads the export folder.

## Deferred
<!-- optional -->
<!-- deferred.md entries that remain open, with a decision for each. -->
- 11 of the 12 deferred findings stay open, marked "next release" (Q-022, Q-023, Q-024, Q-026 to Q-033); row 4 is dropped as already fixed (Q-025). See [deferred](../deferred.md).
- Supersedes: [design Operability](../03-design/design.md#operability) — release 0.4.0 is tagged without bumping `salesbook/__init__.py`; `__version__` stays `"0.3.0"` and is bumped in the next release (Q-037).
