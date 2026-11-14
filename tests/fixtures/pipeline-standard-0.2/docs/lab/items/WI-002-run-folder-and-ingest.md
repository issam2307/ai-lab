---
id: WI-002
type: item
status: approved
version: 1.0
depends_on: [plan, WI-001]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, Q-05, Q-07, Q-12]
kind: new
execution: todo
risk_flags: []
files: [src/pod/cli.py, src/pod/runfolder.py, src/pod/runner.py, src/pod/stages/ingest.py, src/pod/review.py, tests/test_runner.py]
size: M
hours: 3
---

# WI-002: Create the run folder and ingest the episode audio

## Goal
`pod run AUDIO` creates the episode folder and a numbered run. It copies and checksums the source, converts it to 16 kHz mono WAV, and leaves a run record and a run report that stay correct when the run is killed or fails.

## Context
- [plan § Solution](../plan.md#solution) — the `pod run AUDIO [--name SLUG] [--date YYYY-MM-DD]` signature.
- [plan § Pipeline flow](../plan.md#pipeline-flow) — the ingest row: copy into `source/` plus sha256, then ffmpeg to 16 kHz mono WAV in `work/`.
- [plan § Episode folder and retention](../plan.md#episode-folder-and-retention) — the folder layout; `data_root` sits outside the repo.
- [plan § Safe re-runs, failures and off switch](../plan.md#safe-re-runs-failures-and-off-switch) — the `.lock` with PID, `.part` then rename, `run.json` written last, `incomplete` runs, exit codes, Ctrl-C.
- [plan § Shared rules](../plan.md#shared-rules) — rows Episode id and folders, Atomic writes, Stage contract, Run record, Run report, GPU child process (`runner.run_child` lives here), Licence register (add rows for ffmpeg and ffprobe).
- A second run of an existing episode with a different audio file is refused (A-061). The date defaults to today (A-039).

## Acceptance criteria
### AC-1: First run creates the episode
- Given a WAV, MP3 or FLAC file from `eval/dev/`
- When `uv run pod run <file> --name test --date 2026-12-03` runs
- Then the source is copied into `episodes/2026-12-03-test/source/` with the same sha256, and `runs/r001/work/audio-16k.wav` is 16 kHz mono. `run.json` has `stages.ingest.status` `done`, `source_sha256` and the `env` fields, and `review.md` has an ingest section
- Verify: `uv run pytest -q tests/test_runner.py -k first_run`; a sample run on a dev file, with its `run.json` in the evidence

### AC-2: A re-run adds a run and changes nothing earlier
- Given an episode with run `r001`
- When `pod run` runs again on the same file and name
- Then `r002` is created, every file in `r001` and `source/` keeps its sha256, and a different audio file under the same episode is refused with a plain error
- Verify: `uv run pytest -q tests/test_runner.py -k rerun`

### AC-3: One run at a time per episode
- Given a run holds the episode's `.lock` with a live PID
- When a second `pod run` starts on that episode
- Then it exits 1 with "already running", and a lock whose PID is no longer running is replaced
- Verify: `uv run pytest -q tests/test_runner.py -k lock`

### AC-4: A killed run is never complete
- Given a run is in progress in a stage
- When the process is killed with SIGKILL
- Then `run.json` shows `incomplete`, no `.part` file was renamed, and the next run gets the next number
- Verify: `uv run pytest -q tests/test_runner.py -k killed` (it kills a child running a slow test stage)

### AC-5: A failure is named
- Given a corrupt (truncated) audio file
- When `pod run` runs
- Then it exits 1, `review.md` opens with `FAILED: <episode> · ingest · <ffprobe error>`, `run.json` status is `failed`, and no stage is marked `done`
- Verify: `uv run pytest -q tests/test_runner.py -k corrupt`

## Files
- `src/pod/cli.py` — `pod run` subcommand
- `src/pod/runfolder.py` — episode id, run numbering, lock, atomic write helper
- `src/pod/runner.py` — stage order, the `run.json` record, failure handling, `run_child`
- `src/pod/stages/ingest.py` — copy, sha256, ffmpeg conversion, validator (the file decodes and has a duration)
- `src/pod/review.py` — writes `review.md` (failure line, stage sections)
- `tests/test_runner.py` — the tests above

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Trigger: the owner runs `pod run`. Input: one audio file. Output: the episode folder, `runs/rNNN/` with `work/audio-16k.wav`, `run.json` and `review.md`. Safe re-run key: the episode id, with each run taking the next number; `source/` is written once. No retries, because ingest gives the same result every time. Off switch: Ctrl-C leaves the run `incomplete`. Sample run: a dev file.

## Out of scope
- The transcript stage and every stage after it (WI-003 onward).
- `approve`, `regen` and `audit` (WI-007, WI-009).
- Any change to the source file: no tagging, no editing.

## Verification
1. `uv run pytest -q` — all tests pass.
2. `uv run pod run eval/dev/<file> --name test --date 2026-12-03` — exits 0; check the folder against AC-1.
3. Run step 2 again — `r002` appears and `r001` is unchanged.
4. `uv run python scripts/check_licences.py` — exits 0 with the ffmpeg row.

## Rollback
<!-- optional -->
