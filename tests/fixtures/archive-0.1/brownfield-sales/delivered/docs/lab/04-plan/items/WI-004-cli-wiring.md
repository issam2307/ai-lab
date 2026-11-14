---
id: WI-004
type: work-item
status: approved
version: 1.0
depends_on: [WI-003, design, ADR-0001, ADR-0002, ADR-0003, onboarding, backlog]
last_updated: 2026-10-17
profile: automation
epic: none
traces: [R-001, R-005, R-006, R-007]
kind: modify
execution: accepted
risk_flags: []
files: [salesbook/__main__.py, tests/test_cli.py, tests/data_kdp_cases/missing-gbp/kdp-royalties-2026-09.csv, tests/data_kdp_cases/missing-gbp/rates.csv, tests/data_kdp_cases/unknown-type/kdp-royalties-2026-09.csv]
size: M
base_commit: 3e8d32e
---

# WI-004: Wire rates, conversion and failures into the CLI

## Goal
`python3 -m salesbook summary --month YYYY-MM <folder>` prints KDP sales in EUR with the royalty column. It exits 1 with one stderr message and empty stdout on a missing rate, a malformed `rates.csv`, or an in-month unknown KDP row (Q-007 = fail).

## Context
- [design § CLI](../../03-design/design.md#cli) — step order: `load(folder, excluded=[])`, then `load_rates` if `<folder>/rates.csv` exists (else an empty map), then `convert`, the Q-007 policy, and `print(render(summarize(...)))`.
- [ADR-0003 § Consequences](../../decisions/ADR-0003-unknown-kdp-rows.md#consequences) — fail: each in-month `Excluded` type with file and line goes to stderr; records outside the month are ignored; `day=None` counts as in the month.
- [ADR-0002 § Consequences](../../decisions/ADR-0002-currency-royalty-conversion.md#consequences) — missing-rate message, which is `str(MissingRates)` (WI-001).
- [ADR-0001 § Decision](../../decisions/ADR-0001-rates-file.md#decision) — a malformed file fails naming the line (`ValueError` from `load_rates`); EUR-only months need no rates file.
- [backlog § Planning decisions](../backlog.md#planning-decisions) — Q-007: "Fail the run".
- [design § Idempotency and retries](../../03-design/design.md#idempotency-and-retries) — read-only run, no dry-run flag (DoD D9, D10).
- Planner decisions: catch only `MissingRates` and the `ValueError` raised by `load_rates`; other errors (malformed export rows) crash as they do today. Print one stderr line per in-month `Excluded`, e.g. `unknown KDP row type "KENP Read" in kdp-royalties-2026-09.csv line 4`. If a rate is missing and an unknown row is also present, the missing-rate error is the one reported (design step order). Tests call `main([...])` under `contextlib.redirect_stdout`/`redirect_stderr`. Fixtures: `missing-gbp/` = the sample copy plus a `rates.csv` holding only `2026-09,USD,1.25`; `unknown-type/` = the sample header, its two EUR rows, and a `KENP Read` EUR row dated 2026-09-20 at line 4.

## Acceptance criteria
### AC-1: KDP month end to end (R-001, R-005)
- Given `tests/data_kdp/` (from WI-002 and WI-003)
- When `main(["summary", "--month", "2026-09", "tests/data_kdp"])` runs twice
- Then it returns 0, stdout equals the 4 lines of WI-003 AC-3 both times, and stderr is empty
- Verify: unit test in `tests/test_cli.py`

### AC-2: Missing rate fails cleanly (R-006, M-02)
- Given `tests/data_kdp_cases/missing-gbp/`
- When the summary for 2026-09 runs
- Then it returns 1, stderr is `missing rate for GBP in 2026-09 (rates.csv)`, and stdout is empty
- Verify: unit test in `tests/test_cli.py`

### AC-3: Unknown in-month row fails the run (R-007, Q-007)
- Given `tests/data_kdp_cases/unknown-type/`, and a temporary folder whose only `KENP Read` row is dated 2026-10-02
- When the summary for 2026-09 runs on each
- Then the first returns 1 with stderr naming `KENP Read`, `kdp-royalties-2026-09.csv` and line 4, and empty stdout; the second returns 0 and prints its summary
- Verify: unit tests in `tests/test_cli.py`

### AC-4: Malformed rates file fails cleanly (ADR-0001)
- Given a temporary folder holding only a `rates.csv` whose line 2 has the rate `0`
- When the summary for 2026-09 runs
- Then it returns 1, stderr is one message naming line 2, and stdout is empty
- Verify: unit test in `tests/test_cli.py`

### AC-5: Existing invocation unchanged (C-01, C-02, C-05)
- Given `tests/data/`, which has no `rates.csv`
- When `python3 -m salesbook summary --month 2026-09 tests/data` runs
- Then it exits 0 and stdout equals the v0.3.0 golden text from WI-003; the 4 existing tests pass unchanged
- Verify: unit test in `tests/test_cli.py` reusing the golden literal; `git diff --stat tests/test_salesbook.py` prints nothing

## Files / components
- `salesbook/__main__.py` — the step order above, Q-007 fail policy, stderr and exit 1.
- `tests/test_cli.py` (new) — AC-1 to AC-5.
- `tests/data_kdp_cases/missing-gbp/kdp-royalties-2026-09.csv`, `…/missing-gbp/rates.csv`, `tests/data_kdp_cases/unknown-type/kdp-royalties-2026-09.csv` (new) — failure fixtures.

## Behavior
- Current: `main` calls `load`, ignores `skipped`, prints `render(summarize(...))` and returns 0. There is no stderr path. After WI-003, a USD/GBP month stops with a traceback ([onboarding](../../00-intake/onboarding.md#current-behavior-of-target-areas); `salesbook/__main__.py:7-16`).
- Expected: as in Goal.
- Unchanged: the command, its arguments and `--month` format (C-02); `tests/data` output and exit 0 (AC-5); `skipped` still ignored (deferred).

## Run behavior
Trigger: the owner runs it by hand each month; there is no schedule. Idempotency: the run is read-only over a sorted glob, so a re-run prints identical stdout and needs no key (D9). Failure: exit 1, one message on stderr, nothing on stdout, no partial output, and no retry: the owner fixes the inputs and runs it again. Rate limits: none (local files, no network). Dry-run: every run is a dry run, so no separate mode is added (D10).

## Out of scope
- The "report outside totals" mode (Q-007 answered fail); a `--rates` flag; reporting skipped files ([deferred](../../deferred.md)).
- Error handling for malformed Etsy, Shopify or known KDP rows; the 0.4.0 version bump, tag and README (release step).

## Verification
1. `python3 -m unittest discover -s tests` — all pass.
2. `python3 -m salesbook summary --month 2026-09 tests/data_kdp`, run twice — identical stdout, pasted into evidence (D7, D9).
3. `python3 -m salesbook summary --month 2026-09 tests/data_kdp_cases/missing-gbp`, then the same for `unknown-type` — exit 1, stderr only (D11).
4. `git diff --stat tests/test_salesbook.py` — no output; no `.pyc` in `git diff --cached --name-only` (D16).
