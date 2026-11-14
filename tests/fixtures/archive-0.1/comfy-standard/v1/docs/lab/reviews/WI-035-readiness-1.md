---
id: WI-035-readiness-1
type: review
subject: WI-035
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-035#a43a8d87]
date: 2026-10-17
---

# readiness review — WI-035

## Verdict
FAIL — AC-2 needs `doctor` code no item's `files` covers, the offline-rebuild Verify can pass without the PyTorch wheels, and the size is understated.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S3 / AC-2 | `--write-lock` must produce the `training` section from live venv values; WI-033 puts that out of scope and hands it to WI-035, but `pipeline/tools/wclab/doctor.py` and its test are not in this item's `files`. | `/ai-lab:plan` |
| 2 | major | S5 | Accelerate config: no location (user-profile default or repo file via `--config_file`) and no values (fp16 or bf16); `doctor` must hash it and the rebuild restore it. | `/ai-lab:plan` |
| 3 | major | AC-3 | sd-scripts `requirements.txt` excludes torch/torchvision (installed separately from the PyTorch index); the dry-run passes while an offline rebuild cannot install PyTorch. | `/ai-lab:plan`: Verify covers the torch wheels |
| 4 | major | S5 | Unspecified: command re-checking copied `img/` hashes against the manifest; `subset.txt` → `wclab manifest` arguments (WI-034 #2); how "success" is detected; no training log file, though WI-036 AC-1/AC-3 rely on a timestamped log in `training/TA-nn/`. | `/ai-lab:plan` |
| 5 | major | S1 | Python install, venv, CUDA torch, requirements, accelerate config, multi-GB wheel download, offline dry-run, `train.bat` with resume, register row, lock section, two RUNBOOK sections: not size S (1.5 h). | `/ai-lab:plan`: split environment setup from `train.bat` |
| 6 | major | AC-2 | Same `%ERRORLEVEL%` expansion bug as WI-033 #5; Verify does not show the four `training` fields. | `/ai-lab:plan` |
| 7 | minor | S5 / risk | sd-scripts commit rule (latest tag or `main` HEAD) and Python 3.10 install options (per-user, no PATH change) unrecorded; ADR-0003's "re-confirm `--save_state`/`--resume` at the pinned commit" reduced to "present in `--help`". | `/ai-lab:plan` |

Invented decisions: location of the training live-value code; accelerate config path and precision; offline torch source; hash re-check command; `subset.txt` mapping; training log path and format; sd-scripts commit rule; Python install options.

## Owner decision
—
