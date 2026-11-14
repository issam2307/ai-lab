---
id: conventions
type: conventions
status: approved
version: 1.0
depends_on: []
last_updated: 2026-11-14
---

# Conventions — Watercolor ComfyUI pipeline

<!-- Only what a builder would get wrong by following common defaults. Each rule names its trigger (a path, a file type, a situation) and its evidence. -->

## Commands
| Action | Command | Verified |
|---|---|---|
| Install ComfyUI, kohya sd-scripts and the base model (pinned) | `bash scripts/install.sh` | available after WI-001 |
| Run tests | `~/.venvs/wcp/bin/python -m pytest tests/<file>` | available after WI-003 |
| Start ComfyUI (local only) | `wcp comfy` — never `python main.py` directly | available after WI-003 |
| Safety check | `wcp doctor` (exit 0 = pass) | available after WI-003 |
| Sample run with forced failures | `WCP_FAULTS=delete:1,blank:2,truncate:3 wcp generate scenes/<set>.yaml` | available after WI-008 |
| Stop a running batch | `wcp stop` or Ctrl-C | available after WI-008 |
| Lab checks | `python3 /home/issam/dev/AI-Lab/plugins/ai-lab/scripts/lab_check.py check` | yes (2026-11-14) |

## Rules
| Trigger | Rule | Why / evidence |
|---|---|---|
| Any image file (scans, outputs, character art, masters) | Never open, read or view it. Checks print numbers, hashes and paths only. | Viewing an image sends it off the PC (C-01); plan [PC safety](plan.md#pc-safety), DONE-13 |
| Any image or model file | Never commit it; it lives under `~/watercolor-data/` | D-07; plan [Shared rules](plan.md#shared-rules) "Repository layout" |
| Writing any file under the data root | Only through `wcp/store.py` (`write_new`, `new_dir`/`finish_dir`, `seal`); never `open(..., "w")` on an existing path | Q-03; plan [Run folders, versions and safe re-runs](plan.md#run-folders-versions-and-safe-re-runs) |
| Calling ComfyUI | Only through `wcp/comfy.py`, only to `127.0.0.1:8188`; no other network address anywhere in `wcp/` | D-05, R-007 |
| Starting ComfyUI | Always `--listen 127.0.0.1 --disable-partner-nodes --offline`; never `--enable-manager`; no ComfyUI-Manager | D-06, D-10, Q-13 |
| Adding a model, add-on, tool or Python package | Add its row to the licence table (plan [Models, add-ons and licences](plan.md#models-add-ons-and-licences)) and the matching `lock/` file first; model files only `.safetensors`; add-ons only by `git clone` + pinned commit after a recorded review | Q-01, Q-13, DONE-7 |
| Base model choice | SDXL 1.0 base only; never FLUX.1 [dev] or another base model | D-01 (licence) |
| Character references | Refuse any character without `owner_made: true`; never use publisher-set characters | K-10, Q-02 |
| Training images | Only files in `scans/manifest.csv` and not in `reference/reference-list.csv`; nothing from Pinterest or other sites | C-03, Q-02, Q-05 |
| Sold files (Shopify exports) | JPEG, sRGB with embedded profile, 300 ppi, written fresh from pixels with no ComfyUI prompt/workflow metadata | D-09, DONE-10 |
| Anything that uploads, posts, emails or lists | Not built. Shopify upload and publisher delivery stay manual | R-007 |
| Deleting files (`wcp prune`) | Dry-run listing by default; deletes only with the owner's `--yes` and `--drive <mount>`, after a non-trial clean backup in the drive's own log, re-checking each file's SHA-256 on the drive just before deleting it; builders use `--yes` only on temporary test data | WI-013, plan [Data stored, backup and retention](plan.md#data-stored-backup-and-retention); deleting needs an explicit yes |
| Backup of changed files (`wcp backup`) | Never overwrite on the drive: a changed hand-edited file gets a new dated copy; a changed must-never-change file (scans, model files, masters, exports, sealed versions) stops the backup; trial targets are marked and never count as clean | WI-007, plan [Data stored, backup and retention](plan.md#data-stored-backup-and-retention) |
| Tokens | Never in the repository; any Hugging Face token stays in the user's cache | Q-11 |
| Retries | No automatic retry; a failed job is reported and the run continues | A-045 |

## Pitfalls
<!-- optional -->
| Pitfall | Where | How to avoid |
|---|---|---|
| Unpinned ComfyUI or add-on versions change outputs between runs | `lock/`, `scripts/install.sh` | Pin tag + commit; `wcp doctor` compares against the lock |
| A batch "succeeds" with missing, blank or cut-off files | `wcp/report.py` | Every expected file is checked for existence, full decode, size and pixel spread |
| Measuring style on images used for training | `wcp/dataset.py`, `wcp/evaluate.py` | Reference list read only by `wcp eval`; dataset refuses reference hashes |
| Out-of-memory on the 12 GB card when LoRAs are loaded during enlarging | WI-002, WI-010 | Memory-saving options per plan; re-check with LoRAs loaded |
| GPU not visible inside WSL2 | WI-001 | Check `nvidia-smi` inside WSL2 first |
