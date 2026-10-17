---
id: WI-061
type: work-item
status: draft
version: 0.1
depends_on: [WI-033, design, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-02
traces: [R-001, NFR-007, NFR-020]
kind: new
execution: todo
risk_flags: []
files: [env.lock.json, pipeline/registry/, pipeline/train/accelerate.yaml, pipeline/RUNBOOK.md]
size: S
---

# WI-061: Set up the pinned sd-scripts training environment

## Goal
sd-scripts runs at a pinned commit in a Python 3.10 venv at `C:\wclab\sd-scripts\venv`. The venv is locked in `env.lock.json` and checked by `doctor`, and everything needed to rebuild it offline, PyTorch included, is in `<DATA>/env`.

## Context
- [ADR-0003 § Decision](../../decisions/ADR-0003-lora-training-tool.md#decision) — pinned commit, venv at `C:\wclab\sd-scripts`, started only through `train.bat`.
- [ADR-0003 § Consequences](../../decisions/ADR-0003-lora-training-tool.md#consequences) — `training` lock fields; `pip download` into `<DATA>/env`; Python 3.10 installer archived; re-confirm `--save_state` / `--resume` at the pinned commit; register row.
- [design § operability](../../03-design/design.md#operability) — setup step 6; rebuild from offline wheels.
- [design § models and assets](../../03-design/design.md#models-and-assets) — Apache-2.0 (parts MIT/BSD-3); PyTorch ≥ 2.6.0 per the README.
- [WI-033](WI-033-wclab-doctor-env-lock.md) — `doctor --write-lock` already writes and checks the `training` section; this item only runs it.
- Planner decisions:
  - **Python:** the latest 3.10 release with a Windows installer on python.org, installed for the current user into `C:\wclab\python310`, "Add to PATH" off; the installer copied to `<DATA>/env`.
  - **sd-scripts commit:** `main` HEAD on the setup day (what ADR-0003 verified), cloned to `C:\wclab\sd-scripts`; the commit is recorded.
  - **Venv:** `C:\wclab\python310\python.exe -m venv C:\wclab\sd-scripts\venv`. torch/torchvision at the versions and index URL the README names at that commit (must be ≥ 2.6.0), then `pip install -r requirements.txt`.
  - **Accelerate config:** `accelerate config --config_file pipeline/train/accelerate.yaml` with: this machine, no distributed training, no DeepSpeed/FSDP, one GPU, mixed precision `bf16`. Committed; `train.bat` passes it with `--config_file`; its SHA-256 is in the lock.
  - **Offline wheels:** `pip download` of the same torch/torchvision (same index) and of `requirements.txt` into `<DATA>/env/sd-scripts-wheels`.

## Acceptance criteria
### AC-1: Pinned venv with the needed options
- Given Python 3.10 installed from the archived installer and sd-scripts at the chosen commit
- When torch and the requirements are installed in the venv
- Then `torch.__version__` is ≥ 2.6.0 with CUDA available, `sdxl_train_network.py --help` lists `--save_state`, `--resume`, `--save_every_n_steps`, `--network_train_unet_only`, and the three resume options are found in `library/args.py` at the commit
- Verify: the commands' output and `findstr /n "save_state resume save_every_n_steps" library\args.py` in the evidence

### AC-2: Locked and checked
- Given `accelerate.yaml` committed and `wclab doctor --write-lock --tag <tag> --commit <sha>` run with the venv present
- When `doctor` runs
- Then the lock's `training` section holds the commit, venv Python, `pip freeze` SHA-256 and accelerate config SHA-256, and `doctor` exits 0
- Verify: `type env.lock.json`; `pipeline\tools\wclab.bat doctor`, then `echo %ERRORLEVEL%` on the next line prints 0 (NFR-007)

### AC-3: Offline rebuild material, PyTorch included
- Given the wheel folder
- When an offline install is dry-run into a scratch venv
- Then torch, torchvision and every requirement resolve from the folder alone
- Verify: `pip install --dry-run --no-index --find-links <DATA>\env\sd-scripts-wheels torch==<v> torchvision==<v> -r requirements.txt` exits 0 (NFR-020 input)

### AC-4: Registered
- Given the sd-scripts register row (code: commit, maintainer, last-commit date) and its Apache-2.0 snapshot
- When `register` and `doctor` run
- Then the register validates and `doctor` exits 0
- Verify: `pipeline\tools\wclab.bat register`; `pipeline\tools\wclab.bat doctor` (D8)

## Files / components
- `env.lock.json` — `training` section
- `pipeline/registry/` — sd-scripts row + `licenses/sd-scripts.txt`
- `pipeline/train/accelerate.yaml` — the accelerate config above
- `pipeline/RUNBOOK.md` — "Training environment" (install, venv, offline rebuild)

## Behavior
<!-- optional -->

## Run specification
No training run. Pinned: Python 3.10.x, sd-scripts commit, torch version, `accelerate.yaml` SHA-256. Pass = AC-1…AC-4.

## Out of scope
- `train.bat` (WI-035). Attempt configs and the first run (WI-036).

## Verification
1. AC-1…AC-4 on the PC.
2. `git status` shows no wheel, installer or weight in the repo. D17 grep is clean.

## Rollback
<!-- optional -->
