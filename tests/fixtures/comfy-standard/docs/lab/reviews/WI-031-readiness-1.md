---
id: WI-031-readiness-1
type: review
subject: WI-031
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, design@1.0, nfr@1.0, quality@0.1, WI-031#61f0394d]
date: 2026-10-17
---

# readiness review — WI-031

## Verdict
CONCERNS — fits one session and the rollback works, but the data-root wiring and two parts of the evidence are left open; `wide-footprint` needs the owner's explicit approval.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | Design: `<DATA>` is "set once in `local.toml`", but a `.bat` and `extra_model_paths.yaml` cannot read TOML; executor must choose hardcoding `C:\wclab\data` in three files or generating/deriving it. Affects WI-033's launch-args lock and any data-root move. | `/ai-lab:plan` |
| 2 | major | AC-2 | `dir <DATA>\env` proves only that an NVIDIA installer exists, not that it matches the installed driver (`nvidia-smi`); Verify never compares the `certutil` hash with the RUNBOOK one. | `/ai-lab:plan` |
| 3 | major | S5 / AC | The KC-03 build-hour log (`<DATA>/logs/time.csv`, `date,item,minutes,kind`) "starts from this item" but no AC or Verify creates it or checks the first row. | `/ai-lab:plan` |
| 4 | minor | S5 | Subfolder names under `<DATA>/models` (checkpoints / loras / upscale_models) not recorded; WI-032, WI-033, WI-036 rely on them. | `/ai-lab:plan` |
| 5 | minor | S5 | Dated log name needs `YYYY-MM-DD` but `%date%` is locale-dependent; console visible as well as logged (tee) undecided. | `/ai-lab:plan` |

Invented decisions: how the launch file and YAML get `data_root`; model subfolder layout; log-name date computation; console visible or only logged.

## Owner decision
—
