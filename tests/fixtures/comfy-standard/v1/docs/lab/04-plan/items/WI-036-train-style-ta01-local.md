---
id: WI-036
type: work-item
status: draft
version: 0.2
depends_on: [WI-034, WI-035, design, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-02
traces: [R-001, NFR-010, NFR-018, NFR-009]
kind: new
execution: todo
risk_flags: []
files: [pipeline/train/style-v1.toml, pipeline/train/dataset-v1.toml, pipeline/registry/components.csv, pipeline/eval/heldout_prompts.csv]
size: S
---

# WI-036: Train style LoRA TA-01 locally overnight

## Goal
The 30 held-out prompts are committed before any training. A short separate run has proven kill/resume. TA-01 has run locally overnight, and the result is recorded: a registered `style-v1`, or a recorded NFR-010 failure that triggers WI-055.

## Context
- [design § evaluation](../../03-design/design.md#evaluation) — 30 held-out prompts written **before** attempt 1, never used in tuning; attempt n uses prompts 10n−9…10n with fixed seeds.
- [ADR-0003 § Consequences](../../decisions/ADR-0003-lora-training-tool.md#consequences) — starting settings: `--network_train_unet_only`, cached latents and text-encoder outputs, gradient checkpointing, `--sdpa`, mixed precision, `save_every_n_steps` = total ÷ 4, `--save_state`.
- [design § compute budget](../../03-design/design.md#compute-budget) — local run ≤ 8 h (NFR-010).
- [design § verification strategy](../../03-design/design.md#verification-strategy) — NFR-010/NFR-018 row: kill at ~40 %, resume from the last 25 % state.
- [WI-035](WI-035-training-environment.md) — `train.bat` modes, `train-*.log` `START`/`END` lines, `runs.csv`, `--register`.
- [backlog § planner conventions](../backlog.md#planner-conventions) — NFR-009 memory evidence; trigger word; owner readings on NFR-010 (A-019 for the counters).
- [quality § DoD](../quality.md#definition-of-done) — D5, D15, D16.
- Planner decisions:
  - `heldout_prompts.csv`: `n,prompt,negative,seed`, 30 rows written by the owner, **without** the trigger word (`queue` prepends the attempt's trigger, WI-037). Never queued except through `queue --heldout`.
  - Values ADR-0003 leaves open (dim/alpha, learning rate, total steps, resolution/bucketing, training seed) are the executor's starting choice from the sd-scripts SDXL doc, sized for ≤ 8 h and recorded in `style-v1.toml`. `dataset-v1.toml` uses `image_dir = "img"` (relative; the same file runs on a pod, WI-055).
  - **NFR-010 time** = the wall clock from `START` to `END` of the full run (caching included), from `runs.csv`; the kill/resume test does not count.
  - **Outcome rule (owner reading, not corrected):** > 8 h or an OOM = NFR-010 failure: write `training/TA-01/nfr010-failure.txt` (reason, log name), do not run `--register`, trigger WI-055. A shared-memory spill alone is reported to the owner, not a cloud trigger. Any other error: stop and report (no cloud run).
  - If `--resume` at the pinned commit does not continue the step count, the executor adds what the commit offers for it (e.g. `--skip_until_initial_step`) to the resume path only if it is in `library/args.py`, and records it; otherwise stop and report (NFR-018).

## Acceptance criteria
### AC-1: Held-out prompts fixed first
- Given the owner's 30 prompts with fixed seeds
- When they are committed
- Then the commit time is earlier than the first `START` line in `training/TA-01/runs.csv`
- Verify: `git log -1 --format=%ci -- pipeline/eval/heldout_prompts.csv` vs `runs.csv`

### AC-2: Valid manifest
- Given `subset.txt` ("all 42" unless the owner writes another reason) and the v1 configs
- When `train.bat TA-01` starts
- Then `TA-01.manifest.json` exists with 0 images outside `scans.sha256`, the rights note and a caption hash on every image, and `--verify-dir` passed
- Verify: manifest + `wclab manifest TA-01 --check` output (D15)

### AC-3: Kill/resume on a short separate run
- Given `train.bat TA-01 --test-steps 200` (states at 50, 100, 150, 200)
- When it is killed between step 80 and 100 and restarted with `--test-steps 200 --resume <step-50 state dir>`
- Then the resumed log continues from step 50 (≤ 1 interval lost) and reaches 200
- Verify: the step lines of both `train-*.log` files (NFR-018)

### AC-4: Overnight run, time and memory
- Given an idle baseline of the counters and a `typeperf` sampling of `\GPU Adapter Memory(*)\Dedicated Usage`, `Shared Usage` and `\Memory\Committed Bytes` every 5 s
- When `train.bat TA-01` runs uninterrupted overnight
- Then `runs.csv` gives the wall time; the log has no `out of memory`; peaks and baselines are in the evidence; a shared-usage rise > 0.5 GB over the baseline is reported as a possible spill
- Verify: `runs.csv` row, `findstr /i "out of memory" <log>`, the typeperf CSV maxima (NFR-010, NFR-009, D16)

### AC-5: LoRA registered, or failure recorded
- Given the AC-4 result
- When it meets the outcome rule's pass side
- Then `train.bat TA-01 --register` puts `style-v1.safetensors` and its manifest in `<DATA>/models/loras/`, the SHA-256 is in the manifest and a register row (as the style LoRA in design § models and assets), and `doctor` exits 0
- When it fails instead
- Then `nfr010-failure.txt` exists, no LoRA is registered, and WI-055 is triggered
- Verify: `certutil -hashfile` vs manifest and row; `pipeline\tools\wclab.bat doctor`, then `echo %ERRORLEVEL%` (D8)

## Files / components
- `pipeline/eval/heldout_prompts.csv` — 30 rows
- `pipeline/train/style-v1.toml`, `pipeline/train/dataset-v1.toml` — attempt 1 config
- `pipeline/registry/components.csv` — `style-v1` row
- Data (not in git): `<DATA>/training/TA-01/` (manifest, logs, `runs.csv`, states, typeperf CSV)

## Behavior
<!-- optional -->

## Run specification
`pipeline\train\train.bat TA-01`. Pinned: sd-scripts commit (lock), SDXL SHA-256 (register), training seed in `style-v1.toml`. Input: 42 scans + captions. Metric: ≤ 8 h, 0 OOM, no spill. Style is judged at WI-043.

## Out of scope
- Blind evaluation (WI-043). The cloud run (WI-055). Tuning across attempts (WI-056, WI-057).

## Verification
1. DoR R6: `wclab doctor` exits 0. 2. AC-1, AC-2, AC-3 in the evening; AC-4 overnight; AC-5 in the morning.
3. `git status` shows no LoRA, checkpoint or scan in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
