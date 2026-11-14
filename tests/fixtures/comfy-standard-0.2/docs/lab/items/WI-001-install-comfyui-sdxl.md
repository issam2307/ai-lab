---
id: WI-001
type: item
status: approved
version: 1.0
depends_on: [plan]
last_updated: 2026-11-14
type_profile: automation
traces: [R-002, Q-04, Q-13]
kind: new
execution: todo
risk_flags: [external-party]
files: [.gitignore, scripts/install.sh, lock/tools.yaml, lock/env-comfyui.txt, lock/models.yaml, workflows/generate.json]
size: S
hours: 3
---

# WI-001: Install pinned ComfyUI and SDXL on this PC

## Goal
The RTX 4070 is confirmed inside WSL2. One repeatable script installs a pinned ComfyUI with the SDXL base model, ComfyUI can be reached from this PC only, and it makes one test image.

## Context
- [plan § Solution](../plan.md#solution): ComfyUI runs in WSL2 and is driven only through its local web interface.
- [plan § Models, add-ons and licences](../plan.md#models-add-ons-and-licences): the ComfyUI and SDXL rows (pin, licence, source). No other component.
- [plan § PC safety](../plan.md#pc-safety): launch flags, `.safetensors` only, no ComfyUI-Manager, no token in the repository.
- [plan § Decisions](../plan.md#decisions): D-01 (SDXL 1.0 base), D-06 (WSL2, release tag, the three flags), D-10.
- [plan § Shared rules](../plan.md#shared-rules): rows Repository layout, Local paths and config, Model locations, Lock files, ComfyUI calls, Candidate size and No image viewing.
- [assumptions](../assumptions.md#assumptions): A-027 (this PC, inside WSL2), A-039 (paths), A-049 (`extra_model_paths.yaml`).
- Fact: the base model is `sd_xl_base_1.0.safetensors` from the Hugging Face repository `stabilityai/stable-diffusion-xl-base-1.0`. Downloading it needs no account (plan § PC safety).

## Acceptance criteria
### AC-1: The graphics card is visible in WSL2
- Given the WSL2 shell that holds this repository
- When `nvidia-smi --query-gpu=name,memory.total --format=csv` runs
- Then it shows an RTX 4070 with about 12 GB. If it does not, the item stops and reports that A-027 is wrong.
- Verify: the command output, kept in the evidence

### AC-2: ComfyUI installs pinned and repeatably
- Given `~/comfyui` does not exist
- When `scripts/install.sh comfyui` runs, twice
- Then ComfyUI is at the release tag and commit in `lock/tools.yaml`, and `venv/` holds exactly the pins in `lock/env-comfyui.txt`, each with a licence comment. `extra_model_paths.yaml` points at the data root folders (A-049). The second run changes nothing.
- Verify: `git -C ~/comfyui rev-parse HEAD` equals the lock; `~/comfyui/venv/bin/pip freeze`, compared with the lock with comments removed, shows no difference; the second run's output

### AC-3: The SDXL base file is the right one
- Given AC-2 passed
- When `scripts/install.sh sdxl` runs
- Then `<data root>/models/checkpoints/sd_xl_base_1.0.safetensors` exists and its SHA-256 equals both the value on its Hugging Face file page and its `lock/models.yaml` row (kind `base`, CreativeML Open RAIL++-M, source link). A file that already matches is not downloaded again.
- Verify: `sha256sum` output, compared with the lock row and the Hugging Face page

### AC-4: Reachable from this PC only
- Given ComfyUI started with `~/comfyui/venv/bin/python main.py --listen 127.0.0.1 --port 8188 --disable-partner-nodes --offline`, and never `--enable-manager`
- When the listening sockets are listed
- Then port 8188 is bound to `127.0.0.1` only. `main.py --help` at the pinned commit lists all three flags; if one is missing, stop and report it, because D-06 then needs a change. `custom_nodes/` holds only what ComfyUI ships with.
- Verify: `ss -ltn`; `main.py --help`; a listing of `~/comfyui/custom_nodes/`

### AC-5: One test image is made
- Given ComfyUI is running as in AC-4
- When `workflows/generate.json` (API format, SDXL base, inputs on `wcp:` titled nodes, 832×1248) is posted with `curl` to `http://127.0.0.1:8188/prompt`
- Then one PNG of 832×1248 pixels appears in ComfyUI's output folder
- Verify: a Python one-liner that prints the PNG's width and height, without opening it for viewing

## Files
- `.gitignore`: ignores `venv/`, caches, `*.partial`, and every image and model file extension (D-07)
- `scripts/install.sh`: subcommands `comfyui` and `sdxl`. Reads its pins from `lock/`. Refuses to touch an install that is at another commit.
- `lock/tools.yaml`: the ComfyUI row
- `lock/env-comfyui.txt`: the ComfyUI environment's pins, each with its licence
- `lock/models.yaml`: the SDXL base row
- `workflows/generate.json`: a minimal text-to-image graph, which WI-008 extends

## Behaviour
<!-- optional -->

## Run behaviour
Trigger: run by hand, once per install. It is safe to re-run, because both steps skip whatever already matches the lock. Downloads happen only in this script, never in `wcp` (R-007). Use the newest stable ComfyUI release tag at build time, and record the tag and commit before installing (Q-13). The test image is never opened.

## Out of scope
- `wcp`, `wcp comfy` and `wcp doctor` (WI-003); kohya and the enlarging add-on (WI-002).
- Any add-on, ComfyUI-Manager, or any model other than the SDXL base.

## Verification
In order: the AC-1 command; `scripts/install.sh comfyui` twice with the AC-2 checks; `scripts/install.sh sdxl` and `sha256sum`; start ComfyUI as in AC-4, then `ss -ltn` and `--help`; post the workflow with `curl` and print the image's width and height. Passing means every value matches the lock and nothing changed outside `~/comfyui`, the data root and this repository.

## Rollback
Stop ComfyUI. Delete `~/comfyui` and `<data root>/models/checkpoints/sd_xl_base_1.0.safetensors`. Revert this item's commit. Takes under 5 minutes, and nothing else on the PC depends on them.
