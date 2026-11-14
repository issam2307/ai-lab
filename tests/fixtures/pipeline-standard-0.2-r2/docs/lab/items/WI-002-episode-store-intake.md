---
id: WI-002
type: item
status: approved
version: 1.0
depends_on: [plan, WI-001]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, R-007, Q-03, Q-08, Q-11]
kind: new
execution: todo
risk_flags: []
files: [podpipe/store.py, podpipe/runner.py, podpipe/stages/intake.py, podpipe/cli.py, config/pipeline.yaml, tests/test_store_intake.py]
size: M
hours: 4
---

# WI-002: Build the episode store, intake stage and run report

## Goal
`podpipe run` picks up new inbox audio, files each episode in its own folder without touching the original, and every run leaves a report and an updated status list, safe to interrupt and re-run.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow) — intake row; commands `run`, `run E042 --from <stage>`, `--only <stage>`, `status`; a number missing from `episodes.csv` fails intake.
- [plan § Safe re-runs and retries](../plan.md#safe-re-runs-and-retries) — episode folder layout, `done.json`, `current.json`, each stage's read list and targeted staleness (O-020), `--from` / `--only`, `inbox/.ledger`, `--replace-audio`, no automatic retry, D-11 rename test.
- [plan § Monitoring and off switch](../plan.md#monitoring-and-off-switch) — report fields, `STATUS.md` states, `PAUSE`, exit code.
- [Shared rules](../plan.md#shared-rules) — Pipeline config, Data root layout, Episode ID, Run ID, Stage contract, current.json, Run report, Licence register.
- A-034 data folder, A-035 column mapping, A-050 ID and date format ([assumptions](../assumptions.md#assumptions)).

## Acceptance criteria
### AC-1: Intake files the episode, original untouched
- Given `inbox/042 <title>.wav` and a row for 42 in `episodes.csv`
- When `podpipe run` runs
- Then `episodes/E042/input/` holds a read-only copy, `input.sha256` and `meta.json` (number, title, publish date); `.ledger` maps the hash to E042; the inbox file's sha256 is unchanged
- Verify: `uv run pytest tests/test_store_intake.py -k intake`, then `sha256sum` of a real inbox file before and after a real run

### AC-2: Same audio twice, or new audio for a known number
- Given an episode already ingested
- When the same file is dropped again, then a different file with the same number
- Then the first is skipped as already ingested; the second fails with a reason unless `--replace-audio` is given, and the old copy is kept in the episode folder either way
- Verify: `uv run pytest tests/test_store_intake.py -k duplicate`

### AC-3: Failures and the pause switch are visible
- Given an inbox file whose number has no row in `episodes.csv`; then `<data>/PAUSE` present
- When `podpipe run` runs each time
- Then intake is "failed" with that reason in `report.md` and `report.json`, `STATUS.md` shows the episode failed, there is no `done.json`, `current.json` is unchanged, and the exit code is non-zero. With `PAUSE`, no episode starts and the report says paused; `podpipe status` prints `STATUS.md`
- Verify: `uv run pytest tests/test_store_intake.py -k "failure or pause"`

### AC-4: Interrupted runs are safe
- Given a stage killed before its `done.json` is written
- When the episode is run again
- Then the killed stage counts as failed, `current.json` is unchanged and still points to the last complete run, and the re-run completes in a new run folder; `os.replace` and the read-only flag work inside `data_root` on the Windows drive (D-11)
- Verify: `uv run pytest tests/test_store_intake.py -k "interrupt or data_root"`

### AC-5: A re-run marks stale only the stages that read it
- Given stub stages registered with the Stage contract's `reads` lists, all current after a full run
- When names is re-run with `--only`, then with `--from`; and notes is re-run with `--only`
- Then `--only names` gives names a new run id and sets clean, chapters and notes `stale`, never cover; `--from names` re-runs exactly names, clean, chapters, notes and leaves all current. Re-running notes changes only the notes entry: cover keeps its run id and `done.json` checksums, and no stage is stale
- Verify: `uv run pytest tests/test_store_intake.py -k stale` (compares `current.json` before and after)

## Files
- `podpipe/store.py` — episode folders, run folders, `done.json`, `current.json` (temp file + `os.replace`, stale marking from `reads`), ledger.
- `podpipe/runner.py` — `STAGES` list with `reads`, run loop, `--from`/`--only`, report, `STATUS.md`, `PAUSE`, licence check first.
- `podpipe/stages/intake.py` — the intake stage.
- `podpipe/cli.py` — `run`, `status` commands.
- `config/pipeline.yaml` — `data_root`, `episodes_csv`, `columns`, `date_format`.
- `tests/test_store_intake.py` — the tests above, on a temporary data root plus the real one for D-11; stub stages for the later names in `STAGES`.

## Behaviour
<!-- optional -->

## Run behaviour
Trigger: `podpipe run` started by hand (A-039). Input: new inbox files (wav, mp3, m4a). Safe re-run key: the audio's sha256. No retries; the next run retries a failed stage. Inbox files are never moved or deleted. Sample run: one real episode file.

## Out of scope
- Any stage after intake (WI-003 onwards); `review/` and `approve` (WI-009); the nightly scheduled start (Not in this version).

## Verification
1. `uv run pytest tests/test_store_intake.py` — all pass.
2. Real sample: drop one real episode, `uv run podpipe run`, then `uv run podpipe status` — E042 listed, report shows intake ok, sha256 of the inbox file unchanged.
3. Owner confirms a test file in `data_root` appears in their backup (A-034).

## Rollback
<!-- optional -->
