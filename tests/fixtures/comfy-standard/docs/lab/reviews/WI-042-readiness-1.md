---
id: WI-042-readiness-1
type: review
subject: WI-042
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-042#6bd6301c]
date: 2026-10-17
---

# readiness review — WI-042

## Verdict
FAIL — neither the update method nor the two conditional paths (downgrade first, then `--deterministic` retry) has a recorded procedure, and the conditional paths make the item more than one session.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | Update method unfixed: fresh extract of the new tag's `.7z` (new embedded Python/PyTorch, matching "both archived `.7z`") or `update_comfyui_stable.bat` (in place); they test different things and roll back differently. | `/ai-lab:plan` |
| 2 | blocker | S5 | No procedure for (a) "previous stable tag with a fresh reference" (full queue → record → curate → finalize → export on the old tag, owner curation included? how marked as reference?) or (b) "`--deterministic` retry with a new reference" (swap back, flag, new lock, new reference, update, regen). | `/ai-lab:plan` |
| 3 | major | S1 | Happy path fits one session; either branch roughly doubles the work. | `/ai-lab:plan`: split regen + restart (AC-1, AC-2) from update + KC-07 (AC-3, AC-4), or make the branches contingent items |
| 4 | major | S5 | Regen's save prefix undecided (stored graphs put `D-nnnn-cnn…` in `comfy-out/`, where a later `record` could pick them up); W2b input (regen's W2a or archived), W2b twice, and what `diff_master` compares, undecided. | `/ai-lab:plan` |
| 5 | minor | S5 | No CLI input for `reason` (`--reason`?); `update.csv` columns; WI-033's `doctor --write-lock` needed for "new env lock is written". | `/ai-lab:plan` |
| 6 | minor | AC-1 | Refusal cases omit model hash ≠ record (determinism rules verify models by hash at regen). | `/ai-lab:plan` |
| 7 | minor | risk (wide-footprint) | Rollback omits the downgrade path where `_prev` holds a different tag than the original; owner approval must be recorded. | `/ai-lab:plan`; GATE-4 |

Invented decisions: update method; fresh-reference and `--deterministic` retry procedures; regen save prefix; W2b input and repeat inside regen; `diff_master` computation; `reason` input; `update.csv` columns.

## Owner decision
—
