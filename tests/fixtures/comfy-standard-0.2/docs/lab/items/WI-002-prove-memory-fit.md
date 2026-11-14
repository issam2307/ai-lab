---
id: WI-002
type: item
status: approved
version: 1.0
depends_on: [plan, WI-001]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, R-004, Q-13]
kind: new
execution: todo
risk_flags: [external-party]
files: [scripts/install.sh, lock/tools.yaml, lock/env-kohya.txt, lock/addons.yaml, config/train-style.toml, workflows/enlarge.json]
size: M
hours: 5
---

# WI-002: Prove training and master enlarging fit in 12 GB

## Goal
It is measured, not assumed, whether style training and enlarging to a 7200×10800 master both fit in the RTX 4070's 12 GB, before any further training or enlarging work (A-038).

## Context
- [plan § Style model training](../plan.md#style-model-training): `sdxl_train_network.py` in its own environment, and the memory-saving options to use.
- [plan § Enlarging and print sizes](../plan.md#enlarging-and-print-sizes): master sizes, and the chain of a Lanczos resize of at most ×2 followed by `UltimateSDUpscaleNoUpscale`, with the last pass landing exactly on the master size.
- [plan § Models, add-ons and licences](../plan.md#models-add-ons-and-licences): the kohya sd-scripts row and the ComfyUI_UltimateSDUpscale row (with its submodule).
- [plan § PC safety](../plan.md#pc-safety): add-ons are installed by `git clone` and checkout of the pinned commit, after a recorded review.
- [plan § Decisions](../plan.md#decisions): D-02, D-04, D-10.
- [plan § Shared rules](../plan.md#shared-rules): rows Local paths and config, Lock files, ComfyUI calls, Candidate size and No image viewing.
- [assumptions § Unverified outside facts](../assumptions.md#unverified-outside-facts): A-038, which this item checks. [Assumptions](../assumptions.md#assumptions): A-050 (the probe data).
- [brief § Risks](../brief.md#risks): K-04. If something does not fit, nothing is bought, and the decision goes back to the owner (C-04).

## Acceptance criteria
### AC-1: kohya installs pinned
- Given WI-001 is done
- When `scripts/install.sh kohya` runs, twice
- Then sd-scripts is at the commit in its `lock/tools.yaml` row, and `~/kohya-sd-scripts/venv/` holds exactly `lock/env-kohya.txt`, with a licence on each line. The second run changes nothing.
- Verify: `git -C ~/kohya-sd-scripts rev-parse HEAD` equals the lock; `pip freeze`, compared with the lock, shows no difference

### AC-2: The enlarging add-on is reviewed, then pinned
- Given the add-on and its submodule cloned into a scratch folder at the chosen commits
- When the code is reviewed, and then `scripts/install.sh addons` runs
- Then the `lock/addons.yaml` row records the commits and what the review found for network calls, subprocesses, `eval`/`exec` and downloads at import time. Both repositories sit in `custom_nodes/` at those commits, and nothing else does. ComfyUI's start log shows the add-on loaded with no import error.
- Verify: `git rev-parse HEAD` for both repositories; the `grep -rnE` search output kept with the review; the start log

### AC-3: Training fits
- Given 5 images of 832×1248 made with `workflows/generate.json` into `<data root>/probe/`, each captioned with the trigger word only (A-050)
- When `sdxl_train_network.py` runs 50 steps with `config/train-style.toml` and the plan's memory-saving options
- Then it ends without running out of memory and writes a `.safetensors` LoRA into `probe/`
- Verify: the highest value in a `nvidia-smi --query-gpu=memory.used --format=csv,noheader -lms 1000` log; the training log's seconds per step

### AC-4: Enlarging to the master fits
- Given one 832×1248 test image in ComfyUI's input folder
- When `workflows/enlarge.json` (one pass: resize to a target, then `UltimateSDUpscaleNoUpscale` with the SDXL base) is queued once per pass, with targets 1664×2496, 3328×4992, 6656×9984 and 7200×10800
- Then every pass ends without running out of memory, and the last image is exactly 7200×10800
- Verify: the highest value in the `nvidia-smi` log; minutes per pass; a one-liner that prints the last image's width and height

### AC-5: Clean up and record the verdict
- Given AC-3 and AC-4 have run
- When the probe ends
- Then `<data root>/probe/` and the probe LoRA are deleted. The evidence states, for training and for enlarging, either "fits" (peak memory and margin) or "does not fit" (the step that failed and its peak).
- Verify: a listing of the data root; the evidence text

## Files
- `scripts/install.sh`: adds the subcommands `kohya` and `addons`
- `lock/tools.yaml`: the kohya sd-scripts row
- `lock/env-kohya.txt`: the kohya environment's pins, each with its licence
- `lock/addons.yaml`: the ComfyUI_UltimateSDUpscale row, with its submodule and the review
- `config/train-style.toml`: training settings. Starting values come from the kohya SDXL doc, with the memory-saving options on.
- `workflows/enlarge.json`: one enlarge pass, with `wcp:` titled inputs for the image, the size and the seed. Denoise, tile size and steps are set in this file.

## Behaviour
<!-- optional -->

## Run behaviour
Run by hand, once. On an out-of-memory error, first apply only the options the plan names (gradient checkpointing, cached latents and text-encoder outputs, `--no_half_vae` with fp16; for enlarging, a smaller tile size), and retry once with each. If it still fails, stop and report. Nothing is bought and no machine is rented (C-04, K-04). The probe LoRA is never used for anything.

## Out of scope
- Real style training (WI-006) and `wcp enlarge` (WI-010). WI-010 re-checks memory with the LoRAs loaded.
- Tuning denoise for quality (WI-010). Any other add-on.

## Verification
In order: `scripts/install.sh kohya` twice; review the add-on, then `scripts/install.sh addons`, then start ComfyUI and keep its log; the probe training and the four enlarge passes, each with the `nvidia-smi` log running; delete `probe/` and list the data root. Passing means both runs fit, or the failure is recorded and the item stops.

## Rollback
Delete `~/kohya-sd-scripts` and `~/comfyui/custom_nodes/ComfyUI_UltimateSDUpscale`. Revert this item's commit. Takes under 5 minutes.
