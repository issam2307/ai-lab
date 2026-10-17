---
id: WI-040-readiness-1
type: review
subject: WI-040
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0004@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-040#4e90e3e0]
date: 2026-10-17
---

# readiness review — WI-040

## Verdict
FAIL — AC-3's A3 timing has no data source, and whether W2a keeps W1's `SaveImage` is ambiguous in a way that changes which files are produced.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | AC-3 | "Timings from the records' `duration_s`": one field, none recorded for W2a/W2b by WI-038; ≤ 10 min per A3 (W2a + both W2b, `/free`, copy, model loads) cannot be proven. | `/ai-lab:plan`: `finalize` wall clock, or per-workflow durations from WI-038 |
| 2 | major | S5 | "W1's nodes + …": if W1's `SaveImage` stays, two nodes titled `save` are both patched to `…_w2a` and two `_w2a` files (848 × 1200, 1272 × 1800) land in `comfy-out/`. | `/ai-lab:plan`: W1's `SaveImage` dropped, `VAEDecodeTiled` feeds `ImageScaleBy` |
| 3 | major | AC-3 | `nvidia-smi` cannot show > 12 GB on a 12 GB card, so "peak within 12 GB" cannot fail; shared-memory fallback hides overflow; 64 GB RAM not measured. | `/ai-lab:plan` (as WI-039 #3) |
| 4 | minor | S5 | Hires `KSampler` sampler, scheduler, steps, cfg uncovered (WI-037 patches only its seed; delegation covers only `d` and tiles); restate the non-ancestral, non-SDE rule. | `/ai-lab:plan` |
| 5 | minor | AC-1 | Grep proves only that plain VAE nodes are absent; add a node-list review as in WI-039. | `/ai-lab:plan` |
| 6 | minor | AC-4 | `_w2b-repeat` and leftovers after a kill and re-run (counter suffix) unhandled; depends on WI-038 #5. | `/ai-lab:plan` |

Invented decisions: W1 `SaveImage` in W2a; hires-pass sampler/scheduler/steps/cfg; A3 time measurement.

## Owner decision
—
