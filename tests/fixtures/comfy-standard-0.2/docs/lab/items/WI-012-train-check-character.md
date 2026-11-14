---
id: WI-012
type: item
status: draft
version: 0.1
depends_on: [plan, WI-006, WI-008, WI-009]
last_updated: 2026-11-14
type_profile: automation
traces: [R-003, Q-02, Q-05]
kind: new
execution: todo
risk_flags: []
files: [wcp/dataset.py, wcp/train.py, wcp/evaluate.py, wcp/cli.py, lock/models.yaml, tests/test_character.py]
size: M
hours: 5
---

# WI-012: Train and check a character model

## Goal
An owner-made character gets its own numbered character LoRA, trained only on the owner's sheet and views (and later on outputs the owner approved), and a 6-scene check scores it against the character goal (G-03).

## Context
- [plan § Character consistency](../plan.md#character-consistency): `characters/<slug>/`, same training tool, own trigger word, used with the style LoRA; approved outputs tagged and never in style training; refuse a character that is not owner-made.
- [plan § Quality measure and reference set](../plan.md#quality-measure-and-reference-set): 6 fixed scenes per test character, marked against the sheet, 5 or more of 6.
- [plan § Shared rules](../plan.md#shared-rules): rows Character file, Model locations, Lock files, Scene list, Scans, captions, reference list, Settings file, Run log, Run report, Stop switch, Forced faults (tests only), ComfyUI calls, Candidate size, Create-only writes, No image viewing.
- [brief § Risks](../brief.md#risks): K-06 (drift), K-10 (publisher characters stay out).
- [assumptions](../assumptions.md#assumptions): A-031 (owner-made sheet and views), A-055 (`images.csv`, training settings), A-056 (check scene list and seeds).
- Reuse, do not copy: `wcp/train.py` (WI-006) runs kohya and makes version folders; `wcp/generate.py` (WI-008) runs generation jobs; `wcp/evaluate.py` (WI-009) writes marks templates and scores.
- Owner steps: put the sheet and views and `character.yaml` in `characters/<slug>/`, write `images.csv` and `scenes/check-<slug>.yaml`, and after training set `lora:` in `character.yaml`.

## Acceptance criteria
### AC-1: A character training set from owner-made images only
- Given `characters/<slug>/` with `character.yaml` (`owner_made: true`) and `images.csv` filled by the owner
- When `wcp dataset character <slug>` runs
- Then `characters/<slug>/set-<n>/` holds resized copies, one caption per copy starting with the character's trigger word (the first of its `words`, A-055), and `training-list.csv` (`file, sha256, source, output_id, caption`). A rerun writes `set-<n+1>/`.
- Verify: `~/.venvs/wcp/bin/python -m pytest tests/test_character.py -k set`

### AC-2: Anything else is refused
- Given, one at a time: no `owner_made: true`, an image at the top of `characters/<slug>/` missing from `images.csv`, an image whose hash is in `reference/reference-list.csv`, an `approved-output` row whose output's settings file names another character or has no `made` line in the run log, or an empty caption
- When `wcp dataset character <slug>` runs
- Then it refuses before writing and names the file (Q-02, Q-05, K-10)
- Verify: `pytest tests/test_character.py -k refuse`

### AC-3: Training makes a numbered character LoRA
- Given `set-<n>/` and ComfyUI stopped
- When `wcp train --character <slug> --set <n>` runs
- Then `characters/<slug>/<slug>-v<m>.safetensors` and `train-v<m>/` (training list, `settings.toml`, `dataset.toml`, `train.log`, `version.yaml`) exist, `lock/models.yaml` gains a `character-lora` row, and no style training list gains a row. A failed or stopped attempt leaves no file, folder or lock row (as WI-006 AC-4).
- Verify: `pytest tests/test_character.py -k train`; the real run on the PC; `wcp doctor` exits 0

### AC-4: The 6-scene check is built and scored
- Given ComfyUI running, `character.yaml` naming the new LoRA, and `scenes/check-<slug>.yaml` with 6 scenes and `candidates: 1`
- When `wcp eval --character <slug>` runs, and later `wcp eval --character <slug> --score`
- Then `characters/<slug>/check-<k>/` holds 6 images with settings files, `marks.csv` (`scene_id, matches_sheet`) and `report.md`. Check 2 onward reuses check 1's seeds, and check 1 is unchanged. The score writes `score.yaml` with the count against "5 or more of 6"; an incomplete marks file is refused.
- Verify: `pytest tests/test_character.py -k check`

### AC-5: The owner's first real score
- Given the first real character LoRA and the owner's marks against the sheet
- When `--score` runs
- Then the score is reported against G-03 (DONE-6). Below 5, the evidence says so and the owner decides on a second round (A-031).
- Verify: `score.yaml`, kept in the evidence

## Files
- `wcp/dataset.py`: adds `character`, writing through `wcp/store.py`
- `wcp/train.py`: adds `--character`, reusing the kohya run and its failure handling
- `wcp/evaluate.py`: adds `--character`: the check folder, the marks template and the score
- `wcp/cli.py`: the new options
- `lock/models.yaml`: one row per character attempt, added by `wcp train`; the owner commits it
- `tests/test_character.py`: tests with a stand-in trainer, a fake ComfyUI client and images made in code

## Behaviour
<!-- optional -->

## Run behaviour
The owner runs each command. Training runs unattended and refuses while ComfyUI answers on `127.0.0.1:8188`. Re-runs are safe: sets, versions and checks each take the next number. A failed job is reported with no retry; the stop switch is checked between jobs. The quality measure is the 6-scene check (G-03).

## Out of scope
- Publisher-set characters (K-10). Character drift fixes beyond a second training round. Changing the training settings (A-055).

## Verification
1. `~/.venvs/wcp/bin/python -m pytest tests/test_character.py`: all pass.
2. On the PC: `wcp dataset character <slug>`, `wcp train --character <slug> --set 1`, then `wcp eval --character <slug>`.
3. After the owner's marks: `wcp eval --character <slug> --score`.
4. `wcp doctor` exits 0.
