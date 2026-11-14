---
id: WI-041-readiness-1
type: review
subject: WI-041
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, brief@1.0, challenge@1.0, design@1.0, nfr@1.0, quality@0.1, WI-041#1914e423]
date: 2026-10-17
---

# readiness review — WI-041

## Verdict
FAIL — pixel-hash rule and sRGB ICC source undecided (both change the output); the KC-03 hour sum and the safeguards before the irreversible deletion are underspecified.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | Precondition 1 and step 3 rely on a decoded-pixel hash no item defines (WI-038 #4). | `/ai-lab:plan` |
| 2 | major | S5 | sRGB ICC source unchosen: Pillow `ImageCms.createProfile("sRGB")` or an sRGB IEC61966-2.1 `.icc` file (which would need a register row, D8). | `/ai-lab:plan` |
| 3 | major | AC-4 | KC-03 sum uses `time.csv` (WI-031, `date,item,minutes,kind`, kinds `build`/`stage2`/`ops`), not linked; which kinds count, and whether the C-02 export time counts, is unstated. Planned hours through WI-041 are 17.5, so this likely decides KC-03 — the owner's call. | `/ai-lab:plan` |
| 4 | major | risk (irreversible) | AC-5 copies only `output/`; the old install's `input/` and `user/default/workflows` may hold owner files; no completeness check (count + size) before deletion, which cannot be undone. | `/ai-lab:plan` (owner confirms the folder list) |
| 5 | minor | S5 | Default format (PNG/TIFF) unchosen; PNG stores DPI as px/m (11811), read back ≈ 299.9994, so `== 300` fails — state the rounding. | `/ai-lab:plan` |
| 6 | minor | AC-3 | Killing `export` mid-write needs a way to hit a seconds-long window; name the method (e.g. a test-only pause). | `/ai-lab:plan` |
| 7 | minor | risk | Full treatment: explicit owner approval of WI-041 must be recorded. | GATE-4 / `/ai-lab:check-readiness` |

Invented decisions: pixel-hash definition; ICC profile source; `time.csv` kinds counted as build hours; default master format; DPI tolerance.

## Owner decision
—
