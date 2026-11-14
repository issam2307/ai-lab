---
id: WI-001
type: item
status: approved
version: 1.0
depends_on: [plan]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, Q-06, Q-08]
kind: new
execution: todo
risk_flags: []
files: [pyproject.toml, config/pipeline.toml, src/pod/cli.py, scripts/smoke_gpu.py, scripts/check_licences.py, LICENCES.md]
size: M
hours: 2.5
---

# WI-001: Set up the project and run every model once on the card

## Goal
A pinned Python project installs on the owner's PC. One script shows that the speech, text, image and upscaling models each load and run on the RTX 5090, and every licence is recorded before first use.

## Context
- [plan § Decisions](../plan.md#decisions) — what to install and pin: D-01 (Python 3.12, uv lockfile, PyTorch ≥ 2.7 with CUDA 12.8 wheels, Linux or WSL2 Ubuntu), D-02 (faster-whisper with Whisper large-v3, openai-whisper as the fallback), D-04 (Mistral Small 3.2 24B Instruct 2506 in Ollama, pinned digest), D-05 (SDXL base 1.0 via diffusers), D-06 (Real-ESRGAN x4plus via spandrel). Licence URLs are in the same rows.
- [plan § Run record and licences](../plan.md#run-record-and-licences) — pin by revision or digest, never `latest`; one `LICENCES.md` row per package, model and tool.
- [plan § How it is checked](../plan.md#how-it-is-checked) — row "Card support": load each model once and print the device and versions.
- [plan § Shared rules](../plan.md#shared-rules) — rows Commands, Code layout, Settings, Licence register.
- [assumptions](../assumptions.md#unverified-outside-facts) — A-047: whether CTranslate2 runs on compute 12.0 is unverified, and this item is its check. A-048: the Real-ESRGAN weights licence is unverified, so its row says so.
- Hardware: RTX 5090, 32 GB of video memory, 64 GB of RAM (brief C-02). Sample audio: a short clip from `eval/dev/` (A-055). Version starts at `0.1.0` (A-060).

## Acceptance criteria
### AC-1: The pinned project installs
- Given a clean checkout on the owner's PC
- When `uv sync` runs
- Then it installs from `uv.lock` with Python 3.12 and a PyTorch ≥ 2.7 CUDA 12.8 build, and `uv run pod --version` prints `0.1.0`
- Verify: `uv sync` exits 0; `uv run python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.get_device_name())"` prints ≥ 2.7, 12.8 and the RTX 5090

### AC-2: Every model runs once on the card
- Given the weights are downloaded and Ollama is running locally
- When the card check runs
- Then it runs four steps, one model at a time and unloading each before the next: faster-whisper large-v3 on the clip, one French prompt to the Ollama model, one 1024×1024 SDXL image, and a ×4 Real-ESRGAN upscale of that image. For each it prints the device, the library version, the revision or digest, the weights sha256 and the seconds taken
- Verify: `uv run python scripts/smoke_gpu.py` exits 0; its output is saved in the evidence (run-log)

### AC-3: A failing model is reported, not hidden
- Given one model cannot run on the card (for example CTranslate2 on compute 12.0)
- When the card check runs
- Then it names the model and the error, carries on with the others, and exits 1
- Verify: `uv run python scripts/smoke_gpu.py` with the Whisper revision in `config/pipeline.toml` set to a wrong value exits 1 and names faster-whisper

### AC-4: Models are pinned
- Given `config/pipeline.toml`
- When it is read
- Then `[models]` holds the Whisper large-v3 revision, the Ollama digest, the SDXL base 1.0 revision and the Real-ESRGAN weights sha256, and none of them is `latest`
- Verify: `grep -n latest config/pipeline.toml` prints nothing; the digests in the card check's output match the config

### AC-5: Every dependency has a licence row
- Given `LICENCES.md` has rows for every `pyproject.toml` dependency, the four models, Ollama and the CUDA wheels
- When the licence check runs
- Then it exits 0, and it exits 1 naming the thing when one row is removed
- Verify: `uv run python scripts/check_licences.py` exits 0; remove one row, rerun (exit 1), restore it

## Files
- `pyproject.toml` — project, pinned dependencies, `pod` entry point, version `0.1.0`; also produces `uv.lock`
- `config/pipeline.toml` — `[paths] data_root` and `[models]` pins (Shared rules: Settings)
- `src/pod/cli.py` — `pod` entry point with `--version` only
- `scripts/smoke_gpu.py` — the card check
- `scripts/check_licences.py` — the licence check (Shared rules: Licence register)
- `LICENCES.md` — the register; Real-ESRGAN weights marked `unverified (A-048)`

## Behaviour
<!-- optional -->

## Run behaviour
<!-- optional -->
Run by hand, once, and again after any driver or pin change. Input: the pins in config and a short clip from `eval/dev/`. Output: a printed log only; it writes no file except the downloaded weights. Re-running is safe. Off switch: Ctrl-C.

## Out of scope
- Any pipeline stage or `pod` subcommand (WI-002 onward).
- Judging output quality (WI-003, WI-005, WI-008).
- Verifying the Real-ESRGAN weights licence (before WI-008).

## Verification
1. `uv sync` — exits 0.
2. `uv run pod --version` — prints `0.1.0`.
3. `uv run python scripts/smoke_gpu.py` — exits 0, four models listed with device, versions and seconds.
4. `uv run python scripts/check_licences.py` — exits 0.
5. If faster-whisper fails on the card: set A-047 to `wrong` in `assumptions.md` and rerun the Whisper step with openai-whisper (the D-02 alternative). WI-003 then uses that engine.

## Rollback
<!-- optional -->
