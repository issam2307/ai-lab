---
id: WI-052-readiness-1
type: review
subject: WI-052
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, ADR-0007@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-052#8409f5b3]
date: 2026-10-17
---

# readiness review — WI-052

## Verdict
CONCERNS — deliverable once WI-051 and the change request are done, but the LoRA-hash step falls outside its files and the style-path regression check would pass even if broken.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S3 | AC-4 puts the LoRA SHA-256 into the character manifest via `manifest CH-01-TA-01 --lora`; `manifest.py` is not in this item's files and WI-051 does not build it. | `/ai-lab:plan`: give it to WI-051 |
| 2 | major | AC-1 | `train.bat TA-99` stops before the command is built (WI-035 AC-4), so "same command line built" is never observed; a broken style branch passes. | `/ai-lab:plan`: dry-run printing the accelerate command for a configured `TA-nn`, compared with WI-036's logged one |
| 3 | major | AC-3 | If the local run fails, AC-4 cannot be met and the item cannot be accepted, yet the Q-058 cloud item waits on this item's recorded failure; whether it closes with a recorded failure is unstated. | `/ai-lab:plan` |
| 4 | minor | S5 | Hyper-parameters delegated with no baseline; naming WI-036's `style-v1.toml` as the start keeps results comparable. | `/ai-lab:plan` |
| 5 | minor | DoR D8 | Register row's license snapshot (reuse SDXL?) and "character rights per KC-01" text unstated; `licenses/` not in files. | `/ai-lab:plan` |

Invented decisions: owner of character `--lora`; how the item closes on a local failure.

## Owner decision
Accepted as CONCERNS — Q-063, 2026-10-17: "WI-052 only — fix WI-050 and WI-055." Not revised in this planning pass; it will be revised after the NFR-002 change request (Q-057).
