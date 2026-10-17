---
id: WI-035
type: work-item
status: draft
version: 0.2
depends_on: [WI-061, WI-033, WI-034, design, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-02
traces: [R-001, NFR-010, NFR-018]
kind: new
execution: todo
risk_flags: []
files: [pipeline/train/train.bat, pipeline/RUNBOOK.md]
size: S
---

# WI-035: Build train.bat, the training entry point

## Goal
`train.bat TA-nn` drives doctor → manifest → hash-checked image copy → sd-scripts, writes a timestamped training log and a run list in `training/TA-nn/`, and registers the LoRA only on an explicit step after the time check. (The environment itself is WI-061.)

## Context
- [ADR-0003 § Decision](../../decisions/ADR-0003-lora-training-tool.md#decision) — `train.bat TA-nn` → `wclab manifest` → `accelerate launch sdxl_train_network.py` with `style-vN.toml` + `dataset-vN.toml`.
- [design § identifiers](../../03-design/design.md#identifiers) — `TA-01` → LoRA `style-v1`, so `TA-nn` uses `style-vN.toml` with N = nn.
- [design § training run](../../03-design/design.md#training-run) — checkpoints every 25 % (`save_every_n_steps`, NFR-018).
- [WI-034](WI-034-training-manifest.md) — `manifest TA-nn --subset … --config … --dataset …`, `--verify-dir`, `--lora`; `subset.txt` format.
- [WI-061](WI-061-sd-scripts-environment.md) — venv path, `pipeline/train/accelerate.yaml`.
- [WI-032](WI-032-license-register-wclab-skeleton.md) — call `wclab.bat` with `call`; it returns the exit code.
- Planner decisions:
  - **Usage:** `train.bat TA-nn [--resume <state dir>] [--test-steps N] [--print-cmd] | --register`.
  - **Flow:** (1) `call wclab.bat doctor`, stop on non-zero; (2) refuse with `Recovery: pipeline/RUNBOOK.md#train` if `style-vN.toml`, `dataset-vN.toml` or `<DATA>/training/TA-nn/subset.txt` is missing; (3) `manifest TA-nn --subset …` (skipped when the manifest exists, i.e. on `--resume`); (4) recreate `<DATA>/training/TA-nn/img/` and byte-copy the subset images + `<stem>.txt` captions into it; (5) `manifest TA-nn --verify-dir …\img`, stop on non-zero; (6) `cd /d <DATA>\training\TA-nn` (the dataset TOML uses the relative `image_dir = "img"`), set `PYTHONUNBUFFERED=1`, run `accelerate launch --config_file …\accelerate.yaml …\sdxl_train_network.py --config_file …\style-vN.toml --dataset_config …\dataset-vN.toml [--resume <dir>]`.
  - **Log:** output goes to `<DATA>/training/TA-nn/train-<yyyyMMdd-HHmmss>.log` with a `START <ISO time> mode=<full|resume|test>` line before and `END <ISO time> exit=<code>` after (times from `powershell Get-Date -Format o`). Each run appends `start,end,exit_code,log,mode` to `training/TA-nn/runs.csv`.
  - **Test mode:** `--test-steps N` adds `--max_train_steps N --save_every_n_steps N/4 --output_dir resume-test`; its LoRA is never registered.
  - **`--print-cmd`:** prints the full accelerate command after steps 1–5 and exits 0 without training.
  - **`--register`:** after the owner's NFR-010 time check (WI-036), copies `out\style-vN.safetensors` to `<DATA>/models/loras/` and runs `manifest TA-nn --lora …`; refuses if the file is missing or a `nfr010-failure.txt` exists in `training/TA-nn/`.
  - Training success = exit 0 and `out\style-vN.safetensors` exists (`output_dir = "out"`, `output_name = "style-vN"` in the TOML).

## Acceptance criteria
### AC-1: Refusals before training
- Given `train.bat TA-99` with no config and no `subset.txt`, and then with configs but `doctor` failing
- When it runs
- Then it stops before `accelerate` with a `Recovery:` line whose anchor exists, and exits non-zero
- Verify: `pipeline\train\train.bat TA-99`, then `echo %ERRORLEVEL%` on the next line; output in the evidence (D9)

### AC-2: Image copy is hash-checked
- Given scratch configs `style-v99.toml` / `dataset-v99.toml` and a 2-scan `subset.txt` for `TA-99`
- When `train.bat TA-99 --print-cmd` runs, then again after one byte of a copied image is changed by hand and `--verify-dir` is re-run
- Then the first creates the manifest and `img/`, passes `--verify-dir` and prints the accelerate command with the repo config paths; the second refuses naming the file
- Verify: both outputs in the evidence (D15); scratch configs and `TA-99` data deleted afterwards

### AC-3: Log and run list
- Given the `TA-99` setup with `--test-steps 4`
- When `train.bat TA-99 --test-steps 4` runs
- Then `train-*.log` has the `START` and `END` lines, `runs.csv` has one `test` row, and nothing is copied to `<DATA>/models/loras/`
- Verify: `type` of both files (NFR-018 input for WI-036)

### AC-4: Register only on request
- Given `TA-99` with no LoRA in `out\`, then with a `nfr010-failure.txt`
- When `train.bat TA-99 --register` runs
- Then both are refused with a `Recovery:` line
- Verify: outputs in the evidence

## Files / components
- `pipeline/train/train.bat` — the flow above
- `pipeline/RUNBOOK.md` — "Train" (full, resume, test, register)

## Behavior
<!-- optional -->

## Run specification
Entry point `pipeline\train\train.bat`. Pinned: the WI-061 venv and `accelerate.yaml`. AC-3 trains 4 steps only. Pass = AC-1…AC-4.

## Out of scope
- The v1 configs and TA-01 (WI-036). Character attempts `CH-nn-TA-nn` (WI-052).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included.
2. AC-1…AC-4 on the PC; `TA-99` data removed afterwards.
3. `git status` shows no scratch config, LoRA or image in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
