---
id: WI-033
type: work-item
status: draft
version: 0.2
depends_on: [WI-032, design, ADR-0002, ADR-0003]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-01
traces: [NFR-007, R-009]
kind: new
execution: todo
risk_flags: []
files: [env.lock.json, pipeline/tools/wclab/doctor.py, pipeline/tools/tests/test_doctor.py, pipeline/RUNBOOK.md]
size: M
---

# WI-033: Build wclab doctor (drift and register guard) and the env lock

## Goal
`env.lock.json` pins the live runtime (and the training venv when present). `wclab doctor` exits 0 only when the live environment matches it and no unregistered model file or custom node can be loaded. Listener and exposure checks come later (WI-060).

## Context
- [ADR-0002 § Decision](../../decisions/ADR-0002-comfyui-runtime.md#decision) — lock fields: tag + commit, `.7z` SHA-256, `comfyui_version`, Python, PyTorch, CUDA, `pip freeze` SHA-256, driver, GPU, launch args.
- [ADR-0003 § Consequences](../../decisions/ADR-0003-lora-training-tool.md#consequences) — `training` section: sd-scripts commit, venv Python, `pip freeze` SHA-256, accelerate config hash.
- [design § operability](../../03-design/design.md#operability) — session start, the R-009 block, update procedure.
- [design § run record](../../03-design/design.md#run-record) — `env` also carries Pillow.
- [WI-031](WI-031-install-comfyui-runtime.md) — data root in three files, model folders, `<DATA>/env/<tag>-custom_nodes.txt`.
- [WI-032](WI-032-license-register-wclab-skeleton.md) — register columns, command table, `Recovery:` helper.
- Planner decisions:
  - **`doctor --write-lock --tag <tag> --commit <sha>`** writes the lock from live values (owner copies tag + commit from the release page): `comfyui {tag, commit, sevenz_sha256, comfyui_version}`, `python`, `pytorch`, `cuda`, `pillow`, `pip_freeze_sha256`, `driver`, `gpu`, `windows_edition` (registry `EditionID`), `launch_args` (args line of the launch file), `data_root`, `custom_nodes_baseline` (relative path + SHA-256 of every file under `ComfyUI\custom_nodes\`, `__pycache__` ignored). It refuses when the live `custom_nodes` file list differs from `<DATA>/env/<tag>-custom_nodes.txt`. It writes the `training` section when `C:\wclab\sd-scripts\venv` exists (venv `pip freeze`, `git -C C:\wclab\sd-scripts rev-parse HEAD`, SHA-256 of `pipeline/train/accelerate.yaml`).
  - **Live values:** `comfyui_version.py`, the embedded `sys`/`torch`/`PIL`, `python -m pip freeze`, `nvidia-smi --query-gpu=driver_version,name --format=csv,noheader`, the launch file. ComfyUI need not be running.
  - **Model file** = any file under `<DATA>/models/**` **and** `C:\wclab\ComfyUI_portable\ComfyUI\models\**`, except `*.manifest.json` and the shipped `put_*_here` placeholders. Registered = a register row with the same `file` name and SHA-256. Hashes cached in `<DATA>/cache/model-hashes.json` by path + size + mtime.
  - **Custom node** = any entry in `custom_nodes/` not in `custom_nodes_baseline`, or a baseline file whose SHA-256 changed.
  - **Data root:** the launch file's `--output-directory`/`--input-directory` and the YAML base path must sit under `local.toml` `data_root`.
  - **Reusable checks** `check_drift()` and `check_registered()` are imported by `queue`, `finalize`, `record`, `export`, `regen`.
  - **RUNBOOK:** "Session start" and "Update procedure" (backup, rename to `ComfyUI_portable_prev`, fresh extract, `--write-lock`, `regen`, swap back on diff ≠ 0; details in WI-063).

## Acceptance criteria
### AC-1: Clean environment passes
- Given the WI-031 install and the WI-032 register
- When `wclab doctor --write-lock --tag <tag> --commit <sha>` runs once and `wclab doctor` after it
- Then `env.lock.json` holds every field above, and `doctor` exits 0 and prints the ComfyUI tag (≥ v0.3.76)
- Verify: `pipeline\tools\wclab.bat doctor`, then `echo %ERRORLEVEL%` on the next line prints 0; `type env.lock.json` shown in the evidence

### AC-2: Drift blocks the session
- Given fixture live values that differ from the lock in turn: driver, `pip freeze` hash, launch args, `comfyui_version`, Pillow, data root outside `data_root`, and each `training` field when the section is present
- When `doctor` runs
- Then it exits non-zero, names the field and prints `Recovery: pipeline/RUNBOOK.md#update-procedure`
- Verify: `pipeline\tools\wclab.bat test test_doctor` (NFR-007)

### AC-3: Unregistered files block the session (R-009)
- Given an unregistered model file in either model root, a `*.manifest.json` and a `put_*_here` file
- When `doctor` runs
- Then the first exits non-zero naming the file; the other two are ignored
- Verify: unittest; on the PC copy a dummy `x.safetensors` into `<DATA>\models\loras` and then into `ComfyUI\models\loras`, run `doctor` each time (non-zero), delete it, run again (0). D8

### AC-4: Custom-node baseline
- Given an extra folder in `custom_nodes/`, a changed baseline file, a `__pycache__` folder, and a live list ≠ the shipped list at `--write-lock`
- When `doctor` or `--write-lock` runs
- Then the first two exit non-zero naming the entry, `__pycache__` is ignored, and `--write-lock` refuses without writing
- Verify: `pipeline\tools\wclab.bat test test_doctor`

## Files / components
- `env.lock.json` — new, written by `--write-lock` on the PC
- `pipeline/tools/wclab/doctor.py` — lock writer, drift compare, model and node scan, `check_drift()`, `check_registered()`
- `pipeline/tools/tests/test_doctor.py` — AC-2…AC-4 with fakes, no GPU
- `pipeline/RUNBOOK.md` — "Session start", "Update procedure"

## Behavior
<!-- optional -->

## Run specification
Entry point `pipeline\tools\wclab.bat doctor`. Embedded Python, stdlib + the embedded `torch`/`PIL`. Inputs: lock, register, launch file, both model roots, `custom_nodes/`. Pass = all tests pass and the PC run exits 0.

## Out of scope
- Listener address, process path and command line, version bound (WI-060). Running `--write-lock` on the real venv (WI-061).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9).
2. On the PC: AC-1 and the AC-3 dummy-file check.
3. D17 grep and `git diff --stat` show no secret and no binary.

## Rollback
<!-- optional -->
