---
id: WI-005
type: item
status: approved
version: 1.0
depends_on: [plan, WI-004]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, Q-02, Q-05]
kind: new
execution: todo
risk_flags: []
files: [wcp/dataset.py, wcp/cli.py, config/wcp.yaml, tests/test_dataset.py]
size: S
hours: 3
---

# WI-005: Prepare the training set from the owner's scans

## Goal
`wcp dataset` records the 42 own scans in a manifest, sets aside the 10 reference scans, and builds numbered training sets from the other 32. Nothing else can get into training.

## Context
- [plan § Style model training](../plan.md#style-model-training): the 10 and 32 split, the owner's captions with no style words, `scans/` read-only, the refusals.
- [plan § Pipeline flow](../plan.md#pipeline-flow): stage 1 inputs and outputs.
- [plan § Quality measure and reference set](../plan.md#quality-measure-and-reference-set): the reference list is read only by `wcp eval`.
- [plan § Shared rules](../plan.md#shared-rules): rows Scans, captions, reference list; Create-only writes; Data root and IDs; Local paths and config; No image viewing.
- [brief § Constraints](../brief.md#constraints): C-03, only the 42 own scans.
- [assumptions](../assumptions.md#assumptions): A-030 (the owner writes the captions), A-041 (exactly 42 scans), A-042 (random draw unless the owner names 10).
- Owner steps: before `init`, copy the 42 scans into `<data root>/scans/`. After `split`, fill in `captions.csv`.

## Acceptance criteria
### AC-1: The manifest records exactly the owner's scans
- Given the owner's 42 scans in `scans/`
- When `wcp dataset init` runs
- Then `scans/manifest.csv` has 42 rows and every scan is read-only. With any count other than `expected_scans`, or with a manifest already present, it refuses and writes nothing.
- Verify: `pytest tests/test_dataset.py -k init` (cases of 41, 43 and a second run); on the PC, the `wcp dataset init` output

### AC-2: The reference set is drawn once
- Given a manifest
- When `wcp dataset split` runs, with or without `--ids` and 10 scan IDs
- Then `reference/reference-list.csv` holds 10 IDs with their hashes, the seed or the owner's list is written to `reference/split.yaml`, and `captions.csv` lists the other 32 IDs with empty captions. A second split refuses.
- Verify: `pytest tests/test_dataset.py -k split`

### AC-3: A training set is built from copies
- Given `captions.csv` filled in by the owner
- When `wcp dataset build` runs
- Then `training/<n>/` holds 32 resized copies (longest side no more than `max_bucket_reso` in `config/train-style.toml`), one `.txt` caption per copy starting with `style_trigger`, and `training-list.csv`. Every scan's hash is unchanged.
- Verify: a sample run on the PC; a re-hash of `scans/` matches the manifest; `training-list.csv` has 32 rows

### AC-4: Anything else is refused
- Given, one at a time: a file in `scans/` that is not in the manifest, a reference scan named in `captions.csv`, an empty caption, or no reference list
- When `wcp dataset build` runs
- Then it refuses before writing anything, and names the file or ID (Q-02, Q-05)
- Verify: `pytest tests/test_dataset.py -k refuse`

### AC-5: A rebuild never overwrites
- Given `training/1/` exists
- When `wcp dataset build` runs again
- Then it writes `training/2/`, and the hashes of `training/1/` are unchanged (Q-03)
- Verify: `pytest tests/test_dataset.py -k rerun`

## Files
- `wcp/dataset.py`: `init`, `split` and `build`, all writing through `wcp/store.py`
- `wcp/cli.py`: adds the `dataset` subcommand
- `config/wcp.yaml`: adds `style_trigger` (a made-up word that is not an English word), `expected_scans: 42` and `reference_count: 10`
- `tests/test_dataset.py`: tests with temporary folders and images made in code

## Behaviour
<!-- optional -->

## Run behaviour
The owner runs it. Inputs: scans, the manifest, captions and the reference list. Output: `training/<n>/`. It is safe to re-run: `init` and `split` happen once, and `build` always writes the next number. It accepts `.jpg`, `.jpeg`, `.png`, `.tif` and `.tiff`. Builders read pixel values to resize and hash, and never view a scan.

## Out of scope
- Training (WI-006), the style check (WI-009), character sets (WI-012).
- Judging whether captions contain style words: that is the owner's job (A-030).

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_dataset.py`: all pass.
2. On the PC, run `wcp dataset init`, then `split`, then (after the owner's captions) `build`.
3. Re-hash `scans/` against the manifest.
4. `wcp doctor` exits 0.
