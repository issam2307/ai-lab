---
id: WI-058-readiness-1
type: review
subject: WI-058
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0007@1.0, brief@1.0, challenge@1.0, design@1.0, nfr@1.0, quality@0.1, WI-058#99bf2744]
date: 2026-10-17
---

# readiness review — WI-058

## Verdict
FAIL — bundles re-curation, a new manifest, an overnight training run and set regeneration with curation, regen and scoring (WI-051…WI-053's work) in one item, and leaves the config change and the regen-on-candidate question open.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S1 | Four pipeline steps, two owner-gated, around an overnight run; the size guide allows one step or one experiment with one evaluation, and the original work took three items. | `/ai-lab:plan`: split into (a) picks + manifest + training + registration, (b) set regeneration + reference + scoring |
| 2 | blocker | S5 | "Changes from iteration 1 (picks, captions, config) are the owner's and executor's choice": config change unrecorded, no owner sign-off; character LoRA strength inherited from WI-053, also undecided. | `/ai-lab:plan` at trigger time |
| 3 | major | AC-1 | "D15 as amended" points to an NFR-002 change request that does not exist yet, so pass criteria are undefined; where/how the owner's "review line" is recorded is unstated. | `/ai-lab:plan` after the CR (DoR R3) |
| 4 | major | AC-3 / S3 | As WI-053 #3: `regen` on a W3 candidate-only reference undefined; `regen.py` not in `files`. | `/ai-lab:plan` |
| 5 | minor | S5 | Q-058's cloud fallback covers WI-052 only; no rule if WI-058's local training fails NFR-010; unstated whether new bootstrap images may be generated or only existing ones re-picked. | `/ai-lab:plan` |
| 6 | minor | risk | `external-party`: no step for the owner's explicit approval at readiness. | `/ai-lab:plan` |

Invented decisions: iteration-2 config/caption change; character LoRA strength; regen on a W3 candidate reference; amended D15 criteria.

## Owner decision
—
