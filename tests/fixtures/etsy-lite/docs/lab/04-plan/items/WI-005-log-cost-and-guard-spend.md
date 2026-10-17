---
id: WI-005
type: work-item
status: approved
version: 1.0
depends_on: [WI-001, brief, design, ADR-0001, quality, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-008, R-011, NFR-003, NFR-007]
kind: new
execution: todo
risk_flags: [money]
files: [drafter/runlog.py, tests/test_runlog.py]
size: M
---

# WI-005: Log the cost of each run and refuse runs at the €15 guard

## Goal
The run log can append one `runs.csv` row per run with tokens and cost, and sum the current UTC month exactly. It refuses a run once that total reaches `guard_eur`. A missing `data_dir` or a malformed log stops the run, because either could understate the month's spend.

## Context
- [quality § Definition of Ready](../quality.md#definition-of-ready): **R5**. The owner confirms that a backup covers the product folders and `data_dir`, recorded under **Q-031** in [backlog § Planning decisions](../backlog.md#planning-decisions), before this item starts. This is the first item that writes to `data_dir`. The Supersedes line for NFR-007 in the same section explains why the check moved from plan to here: no backup existed at plan, and the owner sets up OneDrive sync of the shop folder before the build. With no backup, NFR-007 goes to `/ai-lab:change-request` and this item waits.
- [design § Draft writer and run log](../../03-design/design.md#draft-writer-and-run-log): `runs.csv` in `data_dir` is append-only. The section gives the exact column list and the formulas:
  - `cost_usd = input_tokens × price_in + output_tokens × price_out` (per MTok);
  - `cost_eur = cost_usd × eur_per_usd` (R-008).
- [design § Cost guard](../../03-design/design.md#cost-guard): sum `cost_eur` over the rows of the current **UTC** calendar month. At or above `guard_eur`, stop with "AI cost this month €x.xx has reached the €15 guard — no run". The guard runs before any API call, and dry runs skip it.
- [design § Kill switch and alerting](../../03-design/design.md#kill-switch-and-alerting): the guard is layer 1. The Console spend limit (`20 / eur_per_usd` USD, Q-024) is layer 2.
- [WI-001 § Shared types](WI-001-read-product-folder-input.md#shared-types): `StoppedError` (exit 1). WI-004 provides validated config values: `eur_per_usd` > 0, `guard_eur` > 0, prices ≥ 0.

### Number and file rules (planner decisions; money)
- **Arithmetic**: all money arithmetic uses `decimal.Decimal`, never `float`. Config numbers are converted with `Decimal(str(value))`, and token counts with `Decimal(int)`.
- **CSV values**: `cost_usd` and `cost_eur` are written with 6 decimal places (`quantize(Decimal("0.000001"), ROUND_HALF_UP)`), for example `0.284000`.
- **Guard comparison**: the guard compares the **unrounded** month sum (the sum of the 6-place values) with `Decimal(str(guard_eur))`.
- **Display**: amounts are shown with 2 places, truncated (`ROUND_DOWN`), as `€x.xx`. A sum below the guard therefore never shows as reaching it. The guard amount is shown with no decimals when it is a whole number (`€15`), else with 2 places (`€12.50`).
- **Month-total line**: the run uses the same format for the line `AI cost this month: €x.xx of €15`, which WI-010 prints.
- **`data_dir`**: it must exist and be a directory, otherwise `StoppedError` "data_dir not found: <path>". It is **never created**. A typo would otherwise start a fresh log and reset the month to €0. The check runs when the run log is opened, which happens for real runs and dry runs alike.
- **`runs.csv`**:
  - A missing or 0-byte file means no rows. The first append writes the header.
  - The header line is the 11 column names with no spaces: `timestamp_utc,folder,draft_file,model,input_tokens,output_tokens,cost_usd,cost_eur,outcome,blocking_flags,request_id`.
  - `outcome` is one of `ok`, `dry-run`, `provider-error` and `write-error`. The fourth value comes from the Q-034 Supersedes line in [backlog § Planning decisions](../backlog.md#planning-decisions): a billed call whose draft write failed. WI-010 writes it. This module neither validates nor filters `outcome`, so **every** row's `cost_eur` counts toward the month total and the guard, whatever its outcome.
  - Every data row is parsed. Blank lines are ignored.
  - A different header → `StoppedError` "runs.csv line 1: unexpected header (<path>)".
  - A `timestamp_utc` that does not parse as `YYYY-MM-DDTHH:MM:SSZ`, or a `cost_eur` that does not parse as a decimal → `StoppedError` "runs.csv line <n>: <column> is not valid (<path>)". A row is never skipped.
- **Encoding**: UTF-8, read and written with the `csv` module.

## Acceptance criteria
### AC-1: the cost formula is exact
- Given 31,000 input tokens, 8,000 output tokens, prices $4 / $20 per MTok and `eur_per_usd` 0.9 (config floats)
- When the cost is computed and a row is written
- Then `cost_usd` is `Decimal("0.284")` and `cost_eur` is `Decimal("0.2556")`, and the CSV holds `0.284000` and `0.255600`
- Verify: `python3 -m pytest tests/test_runlog.py -q -k formula` passes

### AC-2: a row is appended, never rewritten, and data_dir is never created
- Given:
  - an existing `runs.csv` with two rows;
  - an existing `data_dir` with no `runs.csv`;
  - a `data_dir` path that does not exist.
- When one row is appended to each
- Then:
  - the first file keeps its two rows byte-identical and gains one;
  - the second is created with the header row and one row, with exactly the 11 columns above;
  - the third raises `StoppedError` "data_dir not found: <path>", and the directory still does not exist.
- Verify: `python3 -m pytest tests/test_runlog.py -q -k append` passes

### AC-3: the guard refuses at €15.00 and allows below, with exact sums
- Given fixture logs whose current-UTC-month totals are:
  - €14.99;
  - €14.999999;
  - €15.00;
  - rows whose decimal sum is exactly `15.000000` but whose float sum is below 15 (the test asserts the float sum is below 15 to prove the case);
  - €15.00 made of an `ok` row of €14.00 and a `write-error` row of €1.00;
  - €15.00 with `guard_eur` 12.5.
- When the guard runs (not a dry run)
- Then:
  - €14.99 and €14.999999 pass;
  - €15.00, the exact-15 rows and the `ok` + `write-error` rows raise `StoppedError` "AI cost this month €15.00 has reached the €15 guard — no run";
  - the 12.5 case says "… €15.00 has reached the €12.50 guard — no run";
  - with the dry-run switch, the €15.00 log passes.
- Verify: `python3 -m pytest tests/test_runlog.py -q -k guard` passes (D11)

### AC-4: the month is the UTC calendar month
- Given rows at `2026-10-31T23:59:59Z` and `2026-11-01T00:00:00Z`, and a clock set to 2026-11-01 00:30 UTC
- When the month total is computed
- Then only the second row counts, and a missing `runs.csv` gives €0.00
- Verify: `python3 -m pytest tests/test_runlog.py -q -k month` passes

### AC-5: a malformed log stops the run instead of undercounting
- Given:
  - a `runs.csv` with a different header;
  - one whose line 3 has `cost_eur` = `abc`;
  - one whose line 2 has `timestamp_utc` = `yesterday`.
- When the month total is computed
- Then each raises `StoppedError` naming the file and the line ("runs.csv line 1: unexpected header (<path>)", "runs.csv line 3: cost_eur is not valid (<path>)", "runs.csv line 2: timestamp_utc is not valid (<path>)"), and the file is unchanged
- Verify: `python3 -m pytest tests/test_runlog.py -q -k malformed` passes

## Files / components
- `drafter/runlog.py`:
  - opening the log, with the `data_dir` check;
  - the cost formula;
  - append;
  - month total and guard;
  - the `€` display helpers for amounts and for the guard amount.
- `tests/test_runlog.py`: the tests of AC-1 to AC-5. Fixture logs are written to `tmp_path`, and the clock is injected.

## Run behavior
- Trigger: none of its own. Opening the log and the guard are steps 1 and 4 of the draft run, and the append is step 7 ([design § Draft run](../../03-design/design.md#draft-run)). WI-010 wires them.
- Idempotency: append-only. Each run adds exactly one row, or none when it stops before the call. A re-run adds a new row, which is intended (design § Idempotency and retries).
- Failure: a missing `data_dir`, a malformed log or a reached guard raises `StoppedError` before any API call, with no draft and no row.
- Rate limits: none.
- Dry run: the guard is skipped, but the `data_dir` check and the log parsing still run. WI-010 writes the dry-run row (outcome `dry-run`, cost 0).

## Out of scope
- Reconciling with the Console bill (a monthly owner task, M-05).
- Setting the Console spend limit (owner, DoR R3).
- Wiring into the CLI: WI-010.
- Repairing a malformed `runs.csv`. The owner fixes the named line by hand.

## Verification
1. `python3 -m pytest tests/test_runlog.py -q`: all tests pass, including D11's €14.99 / €15.00 check.
2. `git grep -n "float(" -- drafter/runlog.py`: no match.

## Rollback
The guard is the code layer of the spend protection. If it misbehaves after merge, revert this item's commit (no release tag exists yet). Until it is fixed, rely on the Console spend limit (`20 / eur_per_usd` USD), which hard-stops requests independently ([design § Kill switch and alerting](../../03-design/design.md#kill-switch-and-alerting)). A rollback never edits `runs.csv`, which is append-only. Time to undo: minutes.
