---
id: CR-001
type: change-request
status: approved
version: 1.0
depends_on: [brief, design, backlog, WI-002, WI-003]
last_updated: 2026-10-17
---

# CR-001: Count refunded KDP units as negative units in the summary

## Change
Owner request, 2026-10-17: "Also count refunded KDP units as negative units in the summary, instead of using net units only."

This reverses part of Q-004 ("net units should count"), which R-002 and M-01 carry: today KDP units are `Net Units Sold` only, and `Units Refunded` is never read (`salesbook/importers/kdp.py` `REQUIRED`). Why now: WI-003, which renders KDP in the summary, has not started, so the summary shape can still change before it is built.

Note: `Net Units Sold` already equals `Units Sold` − `Units Refunded` (sample row 3: 5 − 1 = 4). Adding the refunded units as negatives to the sold units gives the same totals as today (13), so the change is only visible if the refunds are shown on their own.

| ID | Question | Answer | Date |
|---|---|---|---|
| Q-019 | How should refunded KDP units appear in the monthly summary? (separate negative column, units net / gross units plus negative column / split lines summed, no visible change) | "A — a separate "refunded units" column with negative numbers; units and TOTAL stay net." | 2026-10-17 |
| Q-020 | Should KDP revenue change with the units? (no, price × net units / yes, gross revenue plus a negative refunded-amount column) | "A — no, revenue stays offer price × net units." | 2026-10-17 |
| Q-021 | C-07: the CR's ~1.25 h takes the backlog past the 5 h of Q-012 | "About 1.25 h extra is small enough for me; going slightly past the 5 h is fine." | 2026-10-17 |

## Kind
requirement (R-002, M-01), with design and item consequences.

## Impact
<!-- From `lab_check.py impact R-002 M-01 WI-002 WI-003`, then reviewed. Cut for Q-019 = separate negative refunded-units column (units and TOTAL stay net) and Q-020 = revenue unchanged (price × net units). -->
| Artifact / ID | Impact | Action |
|---|---|---|
| brief R-002 | KDP units: net stays in `units`; `Units Refunded` shown as negative units in their own column (CR-001) | edit (reopen → 2.0) |
| brief M-01 | Adds the expected refunded total for the sample: −1 (`B0FAKE0002`) | edit (reopen → 2.0) |
| brief Non-goals | "Refund handling for Etsy or Shopify" stays a non-goal; the column is KDP-only | no change (still true) |
| design § Sale | `Sale` gains `refunded: int = 0` (units, ≤ 0); KDP maps it from −`Units Refunded`; `REQUIRED` gains `Units Refunded` | edit (reopen → 2.0) |
| design § Summarize and render | `summarize` adds a `refunded` entry per row; `render` adds a `refunded units` column next to the royalty column, only when the month has a KDP sale, so Etsy/Shopify months stay byte-identical to 0.3.0 | edit (reopen → 2.0) |
| design § Verification strategy | M-01 adds refunded total −1 | edit (same reopen) |
| ADR-0001, ADR-0002, ADR-0003 | Rates, conversion and unknown rows are untouched; refunded units are units, not money, so no conversion | no change |
| backlog | New item for the importer/model part; WI-003 changed; delivery order, coverage of R-002, hours | edit (reopen → 2.0) |
| WI-002 (accepted) | Reads `Net Units Sold` only; must now also read `Units Refunded` | no change — stays accepted; the rework is a new item (WI-005) |
| WI-003 (approved, todo) | AC-2 adds per-product refunded values; AC-3 render lines gain the `refunded units` column; AC-4 golden unchanged | edit (reopen → 2.0) |
| WI-004 (approved, todo) | CLI only passes `render` output through | no change — becomes stale; its just-in-time check re-reviews it |
| quality, conventions | DoR/DoD and rules unaffected | no change |
| new WI-005 | `Sale.refunded`; KDP importer reads `Units Refunded`; tests. Files: `salesbook/model.py`, `salesbook/importers/kdp.py`, `tests/test_kdp.py`. Wave between WI-002 and WI-003 | add |

## Work in flight
<!-- Items in-progress or delivered that are affected: continue, pause, or rework. Accepted items stay accepted; rework becomes new items. -->
| Item | Execution state | Decision |
|---|---|---|
| — | No impacted item is `in-progress` or `delivered` (WI-002 accepted, WI-003 and WI-004 todo) | none needed |

## Gates to re-run
CR-001 gate only: re-approves brief 2.0, design 2.0, backlog 2.0, WI-003 2.0 and the new WI-005.

## Cost of change
- Items: +1 (WI-005, size S, ~1.0 h); WI-003 grows slightly (~+0.25 h). Backlog total 5.0 h → ~6.25 h, above the 5 h of Q-012 (C-07); the owner accepts the overrun (Q-021).
- Risks added: refunds in a month's report can belong to sales of an earlier month, so a product can show refunded units with zero or negative net units in the month (already possible today through `Net Units Sold`; now visible).
