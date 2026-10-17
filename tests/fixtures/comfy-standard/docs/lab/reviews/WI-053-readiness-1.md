---
id: WI-053-readiness-1
type: review
subject: WI-053
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0007@1.0, backlog@0.1, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-053#fd5174f9]
date: 2026-10-17
---

# readiness review — WI-053

## Verdict
FAIL — the executor would have to pick the character LoRA strength and write the 12 set prompts, and nothing records either; both change the KC-04 result.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | `LoraLoader(char-CH-nn-vN, strength)` has no value in the design, WI-052 or this item, and unlike WI-039 the item does not say the executor sets a starting value recorded as `wf_version` 1. Strength drives the M-05 score. | `/ai-lab:plan`: state the strength, or "executor's starting choice, recorded in `w3.api.json` `wf_version` 1, not tuned on the scored set" |
| 2 | blocker | S5 | The 12 rows of `CH-01-set.csv` (the scenes the publisher set shows) have no author or source; the executor would invent a deliverable for an outside party. | `/ai-lab:plan`: owner writes the 12 prompts (or names their source) before AC-3, as a precondition |
| 3 | major | S3 / AC-4 | AC-4 uses a kept W3 candidate as the regen reference; WI-042's `regen` is built around a master reference (`diff_w1`, `diff_w2a`, `diff_w2b`, `diff_master`) and M-08 says "reference master". Regen on a W3 candidate-only record is undecided and `regen.py` is not in `files`. | `/ai-lab:plan`: say whether regen changes (add file + test) or the reference must be a finalized master |
| 4 | minor | S1 | One new graph, ~96 generations with curation, a regen reference and owner scoring in one item; design rule is "graph changes are one work item each". | `/ai-lab:plan`: optionally split graph + AC-2 from AC-3…AC-5 |
| 5 | minor | AC-1 | A file time shows order but not that the checklist stayed unchanged; a hash recorded before the first queue proves both. | `/ai-lab:plan` |
| 6 | minor | risk | `external-party` → Full treatment, but Verification has no step for the owner's explicit approval at readiness. | `/ai-lab:plan` |

Invented decisions: character LoRA strength; content of the 12 set prompts; regen behaviour on a candidate-only W3 reference.

## Owner decision
—
