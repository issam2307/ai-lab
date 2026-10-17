---
id: ADR-0003
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0003: kohya-ss sd-scripts as the LoRA training tool

## Context
R-001 needs a style LoRA from a declared, hash-checked subset of the 42 scans (C-05, NFR-002). Training must run overnight on the RTX 4070 (NFR-010) and write a checkpoint every 25 % of steps (NFR-018). If the local attempt fails, the same training must run unchanged on a rented GPU (NFR-021, ADR-0006). Up to three attempts count toward KC-02, so attempts must differ only by a recorded config. The tool's code licence must allow local commercial use (C-04, NFR-001). The base model is SDXL (ADR-0001).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| **kohya-ss sd-scripts, CLI + TOML config** ([repo](https://github.com/kohya-ss/sd-scripts)) | Apache-2.0; the reference SDXL LoRA trainer; `sdxl_train_network.py` documented for 8 GB (10 GB recommended) with unet-only and cached outputs ([SDXL doc](https://github.com/kohya-ss/sd-scripts/blob/main/docs/train_SDXL-en.md)); `--save_every_n_steps` ([doc](https://github.com/kohya-ss/sd-scripts/blob/main/docs/train_network.md)); the same TOML runs on Windows and Linux | No GUI; Windows setup needs Python 3.10 + venv + PyTorch ≥ 2.6.0 (README), several copy-paste steps | €0; the LoRA file is tool-independent (reversible) |
| kohya_ss GUI wrapper around sd-scripts | GUI for an owner who prefers forms | Extra layer to pin; GUI state is harder to diff in git | €0; reversible |
| OneTrainer ([repo](https://github.com/Nerogar/OneTrainer)) | Windows `install.bat`; GUI | AGPL-3.0; SDXL LoRA support and loading a saved config from the CLI not confirmed on the README | €0; reversible |
| ostris AI-Toolkit ([repo](https://github.com/ostris/ai-toolkit)) | MIT; YAML config; supports SDXL and newer models | Examples target 24 GB; no 12 GB SDXL guidance found | €0; reversible |

## Decision
**sd-scripts at a pinned commit, in a Python 3.10 venv at `C:\wclab\sd-scripts`.** It is started only through `train.bat TA-nn`, which first runs `wclab manifest` (it refuses on any hash outside `scans.sha256`). Then it calls `accelerate launch sdxl_train_network.py` with `pipeline/train/style-vN.toml` and `dataset-vN.toml`. Config, manifest and captions are what differs between attempts and are recorded with the LoRA. The deciding reason: one text config, versioned in git, runs identically locally and on the cloud fallback.

## Consequences
- Starting settings to tune in the first experiment: `--network_train_unet_only`, cached latents and text-encoder outputs (so no caption shuffling), gradient checkpointing, `--sdpa`, mixed precision, `save_every_n_steps` = total steps ÷ 4.
- Resume after an interruption: `--save_state` ("save training state additionally (including optimizer states etc.) when saving model") together with `--save_every_n_steps`, then `--resume <state dir>` ("saved state to resume training") — all three defined in `library/args.py` on sd-scripts `main` ([source](https://github.com/kohya-ss/sd-scripts/blob/main/library/args.py), verified 2026-10-17); re-confirm at the pinned commit during setup (NFR-018).
- The training inputs are the original scan files, so manifest hashes match the 42-scan list. Any crop is recorded as source hash → derived hash.
- The venv is pinned like the runtime (NFR-007): the env lock's `training` section records the sd-scripts commit, the venv's Python version, the SHA-256 of its `pip freeze`, and the accelerate config hash; `wclab doctor` checks it, and drift blocks training until the update procedure has run.
- The venv packages are captured with `pip download` into `<DATA>/env`, and the exact Python 3.10 installer is archived there too, so the rebuild works offline from the USB drive (NFR-015, NFR-020).
- ADR-0002 rejected its option C (manual git + venv runtime) partly because it needs a Python install on the PC, and this ADR needs one anyway. The other reasons still hold: more steps for a copy-paste operator, and the portable `.7z` stays the single rebuild source for the generation runtime. The training venv only runs on training nights, so its drift cannot change generated pixels.
- Register entry: sd-scripts commit and Apache-2.0 snapshot (NFR-001).
