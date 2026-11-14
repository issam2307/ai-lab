---
id: WI-004
type: item
status: approved
version: 1.0
depends_on: [plan, WI-003]
last_updated: 2026-11-14
type_profile: automation
traces: [Q-03, Q-06, R-006, R-008, Q-10]
kind: new
execution: todo
risk_flags: []
files: [wcp/store.py, wcp/runlog.py, wcp/settings.py, wcp/report.py, tests/test_core.py, tests/test_report.py]
size: M
hours: 5
---

# WI-004: Build safe writes, run log, settings files and run report

## Goal
Every later command has one shared way to write without overwriting, add a line to the run log, check a settings file, write its run report and obey the stop switch.

## Context
- [plan § Run folders, versions and safe re-runs](../plan.md#run-folders-versions-and-safe-re-runs): `.partial` then rename, create-only writes, read-only approved folders, the settings fields, the run-log events.
- [plan § Run report and stop switch](../plan.md#run-report-and-stop-switch): the report is always written; the file checks; what happens on a stop.
- [plan § How it is checked](../plan.md#how-it-is-checked): the rows for Q-03, Q-06 and R-006.
- [plan § Done rules](../plan.md#done-rules): DONE-3, DONE-5 and DONE-11.
- [plan § Shared rules](../plan.md#shared-rules): rows Create-only writes, Settings file, Run log, Run report, Stop switch, Forced faults (tests only), ComfyUI calls (`interrupt` and `clear_queue` on a stop) and No image viewing.
- [assumptions](../assumptions.md#assumptions): A-044 (the blank threshold), A-045 (a failed job is reported and the run goes on).

## Acceptance criteria
### AC-1: Writes never overwrite
- Given a temporary data root
- When `write_new` writes a new path, then the same path again, and then a write that is killed halfway
- Then the first write leaves exactly one file, written through `<path>.partial`. The second is refused and leaves the first file's hash unchanged. The killed write leaves nothing under the final name.
- Verify: `~/.venvs/wcp/bin/python -m pytest tests/test_core.py -k store`

### AC-2: Sealed folders stay read-only
- Given a folder built with `new_dir` and `finish_dir`
- When `seal` runs, and then a `write_new` into the folder is tried
- Then the folder and its files are read-only, and the write fails
- Verify: `pytest tests/test_core.py -k seal`

### AC-3: The run log only grows
- Given an existing `runlog.jsonl`
- When `append_event` adds one event of each type
- Then each adds exactly one JSON line with the shared-rule fields, and the earlier lines are unchanged. An output event without `ai_assisted: true` is refused (Q-10).
- Verify: `pytest tests/test_core.py -k runlog`

### AC-4: Settings files are complete
- Given a complete settings dictionary, and copies of it each missing one required field
- When `validate_settings` checks each one
- Then the complete one passes, and each incomplete one fails with the missing field's name (R-006)
- Verify: `pytest tests/test_core.py -k settings`

### AC-5: The report is always written and catches bad files
- Given a loop of 6 jobs run through the report helper, with images made in code (numpy arrays)
- When it ends normally, raises an exception, gets Ctrl-C, or sees a `STOP` file. Separately, `WCP_FAULTS=delete:1,blank:2,truncate:3` is set.
- Then `report.md` exists every time, with the status `complete`, `crashed`, `stopped` or `stopped`. The three faults show as `missing`, `blank` and `undecodable`, and a wrong-size file shows as `wrong size`. No `.partial` file is left. On a stop, the handler calls `interrupt` and `clear_queue` and deletes `STOP`. The exit code is non-zero unless every row is `ok`.
- Verify: `pytest tests/test_report.py`

## Files
- `wcp/store.py`: `write_new`, `new_dir`, `finish_dir`, `seal`, `next_number` and `sha256`
- `wcp/runlog.py`: `append_event`
- `wcp/settings.py`: the settings schema and `validate_settings`
- `wcp/report.py`: the job loop with its `finally` report, the file checks, the stop switch handling and the `WCP_FAULTS` hook
- `tests/test_core.py`: the tests for AC-1 to AC-4
- `tests/test_report.py`: the tests for AC-5

## Behaviour
<!-- optional -->

## Run behaviour
This is library code with no trigger of its own. The stop handler receives the ComfyUI client from `wcp/comfy.py`; the tests pass in a fake client. Tests build their images in code and never read a real scan or output.

## Out of scope
- Subcommands and any real ComfyUI job (WI-008 onward). Backups (WI-007).

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_core.py tests/test_report.py`: all pass.
2. `wcp doctor` exits 0.
3. `grep -rn "open(" wcp/`: every file write in `wcp/` goes through `store.py`; note any other hit in the evidence.
