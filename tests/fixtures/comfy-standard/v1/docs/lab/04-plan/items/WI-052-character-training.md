---
id: WI-052
type: work-item
status: draft
version: 0.1
depends_on: [WI-035, WI-049, WI-051, design, ADR-0003, ADR-0007]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-06
traces: [R-012, NFR-010, NFR-018]
kind: modify
execution: todo
risk_flags: [external-party]
files: [pipeline/train/train.bat, pipeline/train/char-v1.toml, pipeline/train/dataset-char-v1.toml, pipeline/registry/components.csv]
size: M
---

# WI-052: Train character LoRA char-CH-01-v1 locally

## Goal
`train.bat CH-01-TA-01` trains `char-CH-01-v1` on SDXL base 1.0 from the character manifest, locally overnight with checkpoints. The LoRA is registered with its manifest next to it.

## Context
- [quality § DoR](../quality.md#definition-of-ready) — R2 (Stage 2 open), R3 (NFR-002 CR approved), R4 (a cloud run only after a recorded local NFR-010 failure).
- [design § training run](../../03-design/design.md#training-run) — "Character training": `train.bat CH-nn-TA-nn` → `wclab manifest --character CH-nn` → the same sd-scripts commit on SDXL base 1.0 with `char-vN.toml`; same local-first rule and RunPod fallback.
- [design § identifiers](../../03-design/design.md#identifiers) — `CH-01-TA-01` → `char-CH-01-v1` with `CH-01-TA-01.manifest.json`.
- [design § models and assets](../../03-design/design.md#models-and-assets) — register row for the character LoRA: as the style LoRA; character rights per KC-01 / Q-016.
- [ADR-0003 § Consequences](../../decisions/ADR-0003-lora-training-tool.md#consequences) — starting settings, `save_every_n_steps` = total ÷ 4, `--save_state` / `--resume`.
- [WI-035](WI-035-training-environment.md) — current `train.bat` flow (`subset.txt`, `img/`, `out/`, LoRA copy, `--resume`).
- Planner decisions:
  - For `CH-nn-TA-nn`, `train.bat` reads picks instead of `subset.txt`, copies the pick PNGs + captions to `<DATA>/training/CH-nn-TA-nn/img/` and re-checks their hashes.
  - N for `char-vN.toml` / `dataset-char-vN.toml` = the TA number.
  - Hyper-parameters are the executor's starting choice, recorded in `char-v1.toml`.
  - On success the `CH-nn-TA-nn` branch runs `wclab manifest CH-nn-TA-nn --character CH-nn --lora <file>`, built in [WI-051](WI-051-character-manifest.md).

## Acceptance criteria
### AC-1: Character path, style path unchanged
- Given `train.bat`
- When `train.bat CH-01-TA-99` runs without configs, and `train.bat TA-99` runs as in WI-035
- Then the first stops before `accelerate` with a `Recovery:` line; the second still behaves exactly as before (same refusal, same command line built)
- Verify: both outputs in the evidence; `git diff pipeline/train/train.bat` reviewed (regression)

### AC-2: Manifest checked first
- Given the WI-051 manifest and DoR R3 met
- When `train.bat CH-01-TA-01` starts
- Then `wclab manifest --character CH-01` passes and the `img/` hashes equal the manifest
- Verify: the start of the training log + manifest (D15 as amended)

### AC-3: Local overnight run with checkpoints
- Given the run in progress
- When it finishes
- Then training time is ≤ 8 h, checkpoints were written at each 25 %, there was no OOM, and the time is recorded in `training/CH-01-TA-01/`. If it failed on time or memory, the failure is recorded and the owner decides on a cloud run under DoR R4
- Verify: training log lines + time record (NFR-010, NFR-018, D16)

### AC-4: LoRA registered
- Given a successful run
- When the LoRA is copied to `<DATA>/models/loras/char-CH-01-v1.safetensors`
- Then its SHA-256 is in the manifest and in a register row, the manifest sits next to it, and `doctor` exits 0
- Verify: `certutil -hashfile`; `pipeline\tools\wclab.bat register`; `pipeline\tools\wclab.bat doctor` (D8)

## Files / components
- `pipeline/train/train.bat` — `CH-nn-TA-nn` branch
- `pipeline/train/char-v1.toml`, `pipeline/train/dataset-char-v1.toml` — character attempt 1 config
- `pipeline/registry/components.csv` — `char-CH-01-v1` row

## Behavior
<!-- optional -->
- Current: `train.bat` handles only `TA-nn` style attempts.
- Expected: it also handles `CH-nn-TA-nn` through the character manifest and char configs.
- Unchanged: the `TA-nn` path and its outputs (AC-1).

## Run specification
Entry point `pipeline\train\train.bat CH-01-TA-01`. Configs `char-v1.toml` + `dataset-char-v1.toml`. Pinned: sd-scripts commit, SDXL SHA-256, training seed in `char-v1.toml`. Input: the 10–20 picks + captions. Metric: ≤ 8 h, 0 OOM. Consistency is judged in WI-053.

## Out of scope
- A cloud character run (only after AC-3 records a failure, with an owner decision under DoR R4). Set generation (WI-053).

## Verification
1. Check DoR R2, R3 and R6.
2. AC-1, then AC-2 → AC-4 overnight.
3. `git status` shows no LoRA or image in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
`git revert` the `train.bat` change. Delete `char-CH-01-v1.safetensors` and its register row (minutes). No image generated with it is delivered at this point.
