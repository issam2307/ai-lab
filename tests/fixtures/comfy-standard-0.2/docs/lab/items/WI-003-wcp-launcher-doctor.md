---
id: WI-003
type: item
status: approved
version: 1.0
depends_on: [plan, WI-001, WI-002]
last_updated: 2026-11-14
type_profile: automation
traces: [Q-01, Q-11, Q-13, R-007]
kind: new
execution: todo
risk_flags: []
files: [pyproject.toml, config/wcp.yaml, wcp/cli.py, wcp/comfy.py, wcp/doctor.py, tests/test_doctor.py]
size: M
hours: 5
---

# WI-003: Add the local launcher and the safety check

## Goal
`wcp comfy` starts ComfyUI the only allowed way, `wcp/comfy.py` is the one client for ComfyUI, and `wcp doctor` proves the PC-safety, licence and token rules whenever it runs.

## Context
- [plan § PC safety](../plan.md#pc-safety): the launch flags, what `wcp doctor` checks, the token rule.
- [plan § Models, add-ons and licences](../plan.md#models-add-ons-and-licences): the only allowed components.
- [plan § How it is checked](../plan.md#how-it-is-checked): the rows for Q-01, Q-11, Q-13 and R-007.
- [plan § Decisions](../plan.md#decisions): D-05 (the four endpoints), D-06 (the flags), D-10 (no ComfyUI-Manager).
- [plan § Shared rules](../plan.md#shared-rules): rows Repository layout, Local paths and config, Commands, Lock files, Model locations, ComfyUI calls and No image viewing.
- [assumptions](../assumptions.md#assumptions): A-039 (paths, Python 3.11 or later, pytest).

## Acceptance criteria
### AC-1: Launch and pass on this PC
- Given the installs from WI-001 and WI-002
- When `wcp comfy` runs, and then `wcp doctor` runs
- Then ComfyUI runs with exactly `--listen 127.0.0.1 --port 8188 --disable-partner-nodes --offline`. `wcp doctor` prints one `ok` line for each check (listen address, ComfyUI commit, add-ons against the lock, model files against the lock, licences, tokens) and exits 0.
- Verify: `pgrep -af main.py`; `wcp doctor` output and exit code

### AC-2: Safety faults are caught
- Given temporary folders and lock copies
- When one fault is planted at a time: an add-on folder missing from the lock, an add-on at another commit, a `.ckpt` file, a `.safetensors` file with the wrong hash, ComfyUI at another commit, or something listening on `0.0.0.0:8188`
- Then each run fails with a line that names the fault, and exits non-zero
- Verify: `~/.venvs/wcp/bin/python -m pytest tests/test_doctor.py -k safety`

### AC-3: Licences are complete and allow selling
- Given the lock files and `pyproject.toml`
- When a tool, add-on, model or package line has no licence or source, or its licence contains `NC`, `non-commercial` or `research only`
- Then `wcp doctor` fails and names it. The real locks pass, and the output lists every component with its licence.
- Verify: `pytest tests/test_doctor.py -k licence`; `wcp doctor` output

### AC-4: No token in the files or the history
- Given a temporary git repository with a Hugging Face-style token (`hf_` followed by 30 or more letters and digits) planted in one file and in one earlier commit
- When the token check runs
- Then both are found. On this repository, across all files and the full history, none is found.
- Verify: `pytest tests/test_doctor.py -k token`; `wcp doctor`

### AC-5: Only 127.0.0.1 in the code
- Given the `wcp/` source
- When the network test runs
- Then the only network address is the configured `127.0.0.1`, and no mail, FTP or upload library is imported (R-007)
- Verify: `pytest tests/test_doctor.py -k network`

## Files
- `pyproject.toml`: the `wcp` entry point, Python 3.11 or later, version `0.1.0`, and exact pins for PyYAML, Pillow, numpy and pytest, each with a licence comment
- `config/wcp.yaml`: the path and host keys from the Local paths and config row
- `wcp/cli.py`: the entry point, `load_config()`, and the subcommands `comfy` and `doctor`
- `wcp/comfy.py`: starts ComfyUI and provides `queue`, `wait`, `interrupt` and `clear_queue`
- `wcp/doctor.py`: the checks, read-only
- `tests/test_doctor.py`: the tests for AC-2 to AC-5

## Behaviour
<!-- optional -->

## Run behaviour
`wcp comfy` runs in the foreground and refuses to start when port 8188 is already in use. `wcp doctor` only reads, so it is safe to run at any time. When ComfyUI is not running, the listen check reports "not running" and passes only if nothing listens on 8188 on any address other than this PC's. The models searched are the data root's `models/`, `style-models/` and `characters/`, plus ComfyUI's `models/` and `custom_nodes/`.

## Out of scope
- Any job command (WI-004 onward). Installing anything: `scripts/install.sh` stays the only installer.

## Verification
1. `~/.venvs/wcp/bin/pip install -e .`
2. `~/.venvs/wcp/bin/python -m pytest tests/test_doctor.py`: all pass.
3. Start `wcp comfy`.
4. `wcp doctor` exits 0.
5. `pgrep -af main.py` shows the exact flags.
