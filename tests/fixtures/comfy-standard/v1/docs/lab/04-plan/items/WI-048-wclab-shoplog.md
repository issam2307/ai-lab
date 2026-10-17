---
id: WI-048
type: work-item
status: draft
version: 0.2
depends_on: [WI-045, design, brief]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-05
traces: [R-011]
kind: new
execution: todo
risk_flags: [personal-data]
files: [pipeline/tools/wclab/shoplog.py, pipeline/tools/tests/test_shoplog.py, pipeline/RUNBOOK.md]
size: M
---

# WI-048: Build wclab shoplog and compute the M-04 comparator

## Goal
`wclab shoplog` lets the owner check listing names first, then reduces a Shopify orders export to per-listing counts and deletes it, writes the M-04 comparator, and computes the KC-05 statistic against the baseline comparator once all 15 windows have closed. The C-02 baseline export has been processed and deleted.

## Context
- [design § shop comparator (M-04)](../../03-design/design.md#shop-comparator-m-04) — the five columns read; cancelled orders ignored; proxy go-live = first `Created at`; 56-day window; a listing counts only if its window closed; SKU = candidate ID → AI-assisted; distinct names printed; `listing-aliases.csv`; median + context median; KC-05 = mean of the 15 vs comparator, "n of 15 windows closed"; `kc05.csv` row.
- [design § data](../../03-design/design.md#data) — the export is read outside `<DATA>` and the repo, reduced to counts and deleted (Q-045).
- [design § verification strategy](../../03-design/design.md#verification-strategy) — M-04/KC-05/R-011 row: the fixture cases.
- [brief § scope](../../02-definition/brief.md#scope) — KC-05 Supersedes line: comparator from the C-02 baseline export.
- [backlog § risks accepted in this phase](../backlog.md#risks-accepted-in-this-phase) — RISK-012 ends with AC-4.
- [WI-045](WI-045-listing-check.md) — `shop-test.csv` columns; `listing_date` = AI-assisted go-live.
- Planner decisions:
  - **Two steps:** `shoplog --orders <file> --names` prints the distinct `Lineitem name` values and writes and deletes nothing; the owner edits `logs/listing-aliases.csv` (`alias,canonical`); then `shoplog --orders <file>` runs for real.
  - **Header check:** the five columns are matched exactly as the design spells them (`Created at`, `Lineitem name`, `Lineitem SKU`, `Lineitem quantity`, `Canceled at`); any one missing → refuse with `Recovery:` before reading rows, and the export is **not** deleted (the RUNBOOK says to report the header line to the planner).
  - **`logs/comparator.csv`:** `date,kind(baseline|later),export_from,export_to,export_sha256,n_listings,median_units,context_median`. The first row written is `baseline` (the C-02 export); later runs write `later`. KC-05 always uses the `baseline` row's `median_units` (brief Supersedes).
  - **Context median (context only, never decides anything):** window = [earliest `listing_date` in `shop-test.csv`, +56 days); per hand-painted listing with proxy go-live before the window, units in the window (0 if none); the median. Blank when no AI listing exists (baseline run).
  - It fills `units_8w` and `comparator` in `shop-test.csv` for closed windows. Every output is written via temp + rename before the export is deleted.

## Acceptance criteria
### AC-1: Comparator and header check (unittest)
- Given a fixture orders CSV with cancelled orders, a hand-painted window still open at the export end, two names merged by an alias row; and one fixture without `Canceled at`
- When `shoplog` runs
- Then cancelled rows and the open window are excluded, the alias merges, the `baseline` row is written with date range and SHA-256 and a blank context median; the second is refused and its file still exists
- Verify: `pipeline\tools\wclab.bat test test_shoplog` (M-04)

### AC-2: KC-05 statistic (unittest)
- Given a `baseline` and a `later` comparator row with different medians, and `shop-test.csv` with 14, then 15 closed windows (one AI listing with no order)
- When `shoplog` runs
- Then the first prints "14 of 15 windows closed" and writes nothing to `kc05.csv`; the second counts the no-order listing as 0 and writes the 15 values, mean, the **baseline** comparator and the result
- Verify: `pipeline\tools\wclab.bat test test_shoplog`

### AC-3: Buyer data handling (unittest)
- Given an export path inside `<DATA>` or the repo, a `--names` run, and a valid outside path whose fixture holds buyer names and addresses
- When `shoplog` runs
- Then the inside path is refused; `--names` writes and deletes nothing; the real run reads only the five columns, no output holds a fixture name or address, and the export is gone
- Verify: `pipeline\tools\wclab.bat test test_shoplog` (Q-045)

### AC-4: Baseline processed
- Given the C-02 baseline export outside `<DATA>` and the repo
- When the owner runs `--names`, fills `listing-aliases.csv` if needed, then runs `shoplog --orders <file>`
- Then `comparator.csv` has the `baseline` row and the export file is gone
- Verify: the row; `dir <export folder>` shows no export (RISK-012 ends)

## Files / components
- `pipeline/tools/wclab/shoplog.py` — `shoplog`, `--names`
- `pipeline/tools/tests/test_shoplog.py` — AC-1…AC-3 with fixture CSVs built at run time
- `pipeline/RUNBOOK.md` — "Shop export" (download, `--names`, aliases, real run, file gone), "KC-05 check"

## Behavior
<!-- optional -->

## Run specification
`wclab shoplog --orders <file> [--names]`. Embedded Python, stdlib only. Inputs: the C-02 baseline export; later the second export. Metric: M-04 comparator; KC-05 fires when mean < baseline comparator.

## Out of scope
- The KC-05 decision (owner, 8 weeks after the 15th listing). The A-016 risk entry (next risks.md change request).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9).
2. AC-4 on the PC. 3. D17 grep and `git status` show no sales data in the repo.

## Rollback
Delete `comparator.csv` and restore `shop-test.csv` from the last backup (minutes). The export cannot be restored from the pipeline: the owner downloads a new one (design § shop comparator). No buyer data is kept anywhere.
