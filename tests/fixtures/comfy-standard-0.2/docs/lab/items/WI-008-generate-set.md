---
id: WI-008
type: item
status: approved
version: 1.0
depends_on: [plan, WI-004, WI-006]
last_updated: 2026-11-14
type_profile: automation
traces: [R-002, R-003, R-005, R-006, R-008, Q-06, Q-10]
kind: new
execution: todo
risk_flags: []
files: [wcp/scenes.py, wcp/generate.py, wcp/cli.py, workflows/generate.json, scenes/sample.yaml, tests/test_generate.py]
size: M
hours: 6
---

# WI-008: Generate a set of candidates unattended

## Goal
`wcp generate scenes/<set>.yaml` makes every candidate of a set with no one present. Each candidate has a settings file and a run-log line, every run ends with a report, and `wcp stop` or Ctrl-C stops it cleanly.

## Context
- [plan § Pipeline flow](../plan.md#pipeline-flow): stage 4 and the scene list sketch.
- [plan § Run folders, versions and safe re-runs](../plan.md#run-folders-versions-and-safe-re-runs): run and output IDs, a new run ID for every re-run.
- [plan § Run report and stop switch](../plan.md#run-report-and-stop-switch): generate never writes into `finals/`.
- [plan § Character consistency](../plan.md#character-consistency): marking and colour words plus the character LoRA; refuse a character that is not owner-made.
- [plan § Owner approvals, delivery and listing](../plan.md#owner-approvals-delivery-and-listing): no upload; `127.0.0.1` only.
- [plan § Shared rules](../plan.md#shared-rules): rows Scene list, Character file, Style version folder, Model locations, Settings file, Run log, Run report, Stop switch, Forced faults (tests only), ComfyUI calls, Candidate size, No image viewing.
- [assumptions](../assumptions.md#assumptions): A-029 (4 candidates), A-045 (no retry).

## Acceptance criteria
### AC-1: A 6-scene set runs unattended
- Given ComfyUI is running, `wc-style-v1` exists, and `scenes/sample.yaml` lists 6 scenes with no character
- When `wcp generate scenes/sample.yaml` runs and nobody touches the PC
- Then `runs/<run-id>/` holds 24 `<output-id>.png` files, each with its `<output-id>.json`, plus a copy of the scene list. `runlog.jsonl` gains 24 `made` lines with `ai_assisted: true`. `report.md` says `complete`. Nothing asks for input.
- Verify: the sample run; `report.md`; a count of files and of run-log lines

### AC-2: Every settings file is complete
- Given the AC-1 run
- When `validate_settings` checks every settings file
- Then all pass. Each prompt is `style_trigger`, then any character words, then the scene text, and each candidate has its own seed (R-006).
- Verify: `pytest tests/test_generate.py -k settings`; a validation loop over the real run folder

### AC-3: A re-run never overwrites
- Given the hashes of the first run's files
- When the same scene list runs again
- Then a new run ID folder is written, the first run's hashes are unchanged, and nothing appears in `finals/` (Q-03)
- Verify: hash listings taken before and after

### AC-4: Failures are visible
- Given a 2-scene run with `WCP_FAULTS=delete:1,blank:2,truncate:3`, and then a 2-scene run stopped with Ctrl-C partway through
- When both end
- Then the first report flags `missing`, `blank` and `undecodable`. The second says `stopped`, and ComfyUI's queue is empty. No `.partial` file is left, `finals/` is untouched, and both exit non-zero (Q-06).
- Verify: both `report.md` files; `find ~/watercolor-data -name '*.partial'`; a queue read on `127.0.0.1:8188`

### AC-5: Bad input and other people's characters are refused
- Given, one at a time, a scene list with: a character lacking `owner_made: true`, a style model that does not exist, two scenes with the same ID, or an unknown orientation
- When `wcp generate` runs
- Then it refuses before queueing any job, writes nothing and names the problem (Q-02, K-10)
- Verify: `pytest tests/test_generate.py -k refuse`

## Files
- `wcp/scenes.py`: loads and checks a scene list and its character file
- `wcp/generate.py`: one job per candidate; the output, settings file and `made` event for each
- `wcp/cli.py`: adds the `generate` and `stop` subcommands
- `workflows/generate.json`: adds `wcp:style-lora` and `wcp:character-lora` loaders (the character loader is bypassed when there is no character)
- `scenes/sample.yaml`: the 6 sample scenes, animals in garden settings
- `tests/test_generate.py`: tests with a fake ComfyUI client

## Behaviour
<!-- optional -->

## Run behaviour
The owner runs it. Input: a scene list. Outputs: candidates, settings files and the report. Each run is keyed by a new run ID. A failed job is reported and the run continues, with no retry. The stop switch is checked between jobs. The report records the minutes per image. The quality measure is the style check (WI-009).

## Out of scope
- Picks and enlarging (WI-010), the style check (WI-009), training a character model (WI-012). Here a character is only checked and its existing LoRA loaded.

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_generate.py`: all pass.
2. Run AC-1, then AC-3, then the two AC-4 runs.
3. Check the reports, the file counts and the hash listings.
4. `wcp doctor` exits 0.
