---
id: WI-006
type: item
status: approved
version: 1.0
depends_on: [plan, WI-002, WI-005]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, Q-02]
kind: new
execution: todo
risk_flags: []
files: [wcp/train.py, wcp/cli.py, config/train-style.toml, lock/models.yaml, tests/test_train.py]
size: M
hours: 4
---

# WI-006: Train a numbered style model

## Goal
`wcp train --dataset <n>` turns a training set into a complete, numbered style-model version folder, one per attempt, registered in the model lock.

## Context
- [plan § Style model training](../plan.md#style-model-training): kohya `sdxl_train_network.py`, the memory-saving options, the contents of a version folder, attempts numbered for S-01.
- [plan § Pipeline flow](../plan.md#pipeline-flow): stage 2.
- [plan § Decisions](../plan.md#decisions): D-02.
- [plan § Shared rules](../plan.md#shared-rules): rows Style version folder; Scans, captions, reference list; Lock files; Model locations; Create-only writes; No image viewing.
- WI-002 evidence: the measured peak memory and seconds per step, and the `config/train-style.toml` values that fitted.
- [brief § Stop if](../brief.md#stop-if): S-01 counts the attempts. Each version number is one attempt.

## Acceptance criteria
### AC-1: One attempt makes a complete version folder
- Given `training/<n>/` from WI-005, kohya from WI-002, and ComfyUI stopped
- When `wcp train --dataset <n>` runs
- Then `style-models/wc-style-v<m>/` exists (m is the next free number) and holds every file in the Style version folder row. Its `settings.toml` equals `config/train-style.toml` with only the paths filled in.
- Verify: a full training run on the PC (the sample run); a listing of the folder

### AC-2: The new model is registered
- Given AC-1 passed
- When `wcp doctor` runs
- Then `lock/models.yaml` has a new row (kind `style-lora`, its SHA-256, licence "owner's own", source set to the path of the version's `training-list.csv`), and the check passes
- Verify: `sha256sum` of the LoRA compared with the row; `wcp doctor` exits 0

### AC-3: Only the owner's training scans
- Given a training set whose list contains a hash that is not in the manifest, or one that is in the reference list
- When `wcp train --dataset` is given that set
- Then it refuses before starting kohya. On the real version folder, every hash is in the manifest and none is in the reference list (DONE-9).
- Verify: `pytest tests/test_train.py -k rights`; a re-check of the real `training-list.csv`

### AC-4: A failed or stopped attempt leaves nothing behind
- Given a stand-in trainer command that exits non-zero, and separately one real run stopped with Ctrl-C
- When the attempt ends
- Then no `wc-style-v<m>` folder or `.partial` folder remains, no lock row is added, the kohya log is saved as `style-models/failed-<timestamp>.log`, and the exit code is non-zero
- Verify: `pytest tests/test_train.py -k fail`; a listing of `style-models/` after the Ctrl-C

### AC-5: A second attempt never overwrites
- Given `wc-style-v1/` exists
- When `wcp train` runs again
- Then it writes `wc-style-v2/`, and every hash in `wc-style-v1/` is unchanged (Q-03)
- Verify: `pytest tests/test_train.py -k rerun`

## Files
- `wcp/train.py`: builds the kohya command from the TOML, writes `dataset.toml` and `version.yaml`, and makes the folder through `new_dir` and `finish_dir`
- `wcp/cli.py`: adds the `train` subcommand
- `config/train-style.toml`: the values that fitted in WI-002; any change is recorded here, never only on the command line
- `lock/models.yaml`: one row added by `wcp train` after each attempt; the owner commits it
- `tests/test_train.py`: tests with a stand-in trainer and temporary folders

## Behaviour
<!-- optional -->

## Run behaviour
The owner starts it, and it then runs unattended, possibly for hours. It refuses to start while ComfyUI answers on `127.0.0.1:8188`, because both need the card's memory. Re-runs are safe: each one is a new version number. There is no retry. The quality measure is the style check (WI-009).

## Out of scope
- The style check and its score (WI-009). Character models (WI-012). Tuning the settings for quality, which is the owner's call after a score.

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_train.py`: all pass.
2. Stop ComfyUI, then run `wcp train --dataset 1`; list the version folder.
3. `sha256sum` of the LoRA, compared with its lock row.
4. `wcp doctor` exits 0.
5. Start one more run, press Ctrl-C, and list `style-models/`.
