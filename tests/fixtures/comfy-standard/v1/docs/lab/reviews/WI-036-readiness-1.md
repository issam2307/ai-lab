---
id: WI-036-readiness-1
type: review
subject: WI-036
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-036#26ddc10a]
date: 2026-10-17
---

# readiness review — WI-036

## Verdict
FAIL — the NFR-010 pass/fail rule, which decides whether paid WI-055 runs, is ambiguous once the deliberate kill/resume is included, and the evidence depends on a training log no item creates.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 / AC-3 | "≤ 8 h of training time" undefined with a forced kill at ~40 % and resume from 25 % (~15 % redone plus restart and caching): wall clock with the redo, or step time without? Sized to 8 h, the forced redo alone can trip NFR-010 and start cloud spend. | `/ai-lab:plan` |
| 2 | major | S5 / AC-4 | No rule for a run that finishes over 8 h but produces a LoRA: registered and used, or discarded and WI-055 triggered? Changes behaviour and money; needs an owner decision. | `/ai-lab:plan` |
| 3 | major | AC-1 / AC-3 | Both Verify steps read "the TA-01 training log" in `<DATA>\training\TA-01\` with timestamps; `train.bat` defines none, sd-scripts writes none by default, console times carry no date. | `/ai-lab:plan` (WI-035 + WI-036) |
| 4 | minor | AC-3 | If `--resume` at the pinned commit restores weights but not the step counter (`--skip_until_initial_step` on newer sd-scripts), the run trains from step 0; NFR-018 failure or config fix unstated. | `/ai-lab:plan` |
| 5 | minor | S5 | Unrecorded: whether held-out prompts include the trigger word (affects WI-043); D16 time-record format; an absolute Windows `image_dir` in `dataset-v1.toml` breaks ADR-0003's "same TOML on Linux" for WI-055. | `/ai-lab:plan` |

Invented decisions: training time under kill/resume; fate of an over-time LoRA; training log source; trigger word in prompts.

## Owner decision
—
