---
id: WI-033-readiness-1
type: review
subject: WI-033
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0003@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-033#1b830780]
date: 2026-10-17
---

# readiness review — WI-033

## Verdict
FAIL — several behaviour-changing decisions on R-009 and session gating are left to the executor, and the AC-1 Verify can print 0 when `doctor` failed.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | No behaviour when nothing listens on 8188; AC-1 expects 127.0.0.1:8188, but WI-036 (DoR R6) and `train.bat` run `doctor` on training nights, when ComfyUI would hold VRAM. Pass, fail or skip undecided. | `/ai-lab:plan` |
| 2 | blocker | S5 / AC-3 | "Model file" undefined (extensions, folders); WI-034/WI-035 copy `TA-nn.manifest.json` next to the LoRA in `<DATA>/models/loras/`, so flagging every unregistered file makes WI-036 AC-4 unable to exit 0. | `/ai-lab:plan` |
| 3 | major | S5 / risk | Only `<DATA>/models` is scanned; the portable's own `ComfyUI\models\` folders are still loadable, so an unregistered file there bypasses R-009. | `/ai-lab:plan` |
| 4 | major | S5 | "Files shipped inside the `.7z` under `custom_nodes/` count as core" has no mechanism: where the baseline list lives, whether hashed; captured by `--write-lock` from the live folder, a rogue node present at lock time is accepted. | `/ai-lab:plan` |
| 5 | major | AC-1 | `wclab.bat doctor & echo %ERRORLEVEL%` expands `%ERRORLEVEL%` before `doctor` runs; use two lines or `&& echo OK \|\| echo FAIL`, and end `wclab.bat` with `exit /b`. Verify never checks lock contents (every ADR-0002 field plus Pillow). | `/ai-lab:plan` |
| 6 | major | S1 | Seven concerns (lock writer, drift compare, model scan with hash cache, custom-node baseline, exposure checks incl. socket-owning process path, training-section compare, two RUNBOOK sections) plus unknowns (process path with stdlib only, `wmic` gone on recent Windows 11): at the limit of one session. | `/ai-lab:plan`: consider splitting the exposure checks |
| 7 | minor | S5 | Hash-cache location; whether "launch args" means the launch file or the running process command line (design § security says both); how the live ComfyUI commit is read; design component row's "edition" check not mentioned. | `/ai-lab:plan` |

Invented decisions: behaviour when ComfyUI is not running; what counts as a model file; which model folders are scanned; storage of the shipped custom-node baseline; hash-cache location; launch args from file or process.

## Owner decision
—
