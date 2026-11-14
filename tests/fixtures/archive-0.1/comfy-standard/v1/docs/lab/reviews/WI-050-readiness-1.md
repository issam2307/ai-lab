---
id: WI-050-readiness-1
type: review
subject: WI-050
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0007@1.0, brief@1.0, design@1.0, quality@0.1, WI-050#f135d4fd]
date: 2026-10-17
---

# readiness review — WI-050

## Verdict
CONCERNS — deliverable, but the block-append rule and allowed flag combinations are unrecorded, and the existing resemblance question may reject every bootstrap candidate.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | Which `--purpose` values `--character` may go with, and whether `--purpose character-bootstrap` without `--character` is refused, is unstated; design § identifiers requires `character` on bootstrap records. | `/ai-lab:plan` |
| 2 | major | AC-4, S5 | WI-038's `curate` turns "yes" to "resembles a known character or brand?" into a reject; bootstrap images are meant to show CH-01, and the item does not say how the owner answers for them. | `/ai-lab:plan`: RUNBOOK rule for character-bootstrap |
| 3 | minor | S5 | Separator and whitespace handling for the appended block not given; they change prompt bytes and so the images. | `/ai-lab:plan` |
| 4 | minor | AC-4 | Who writes the bootstrap prompt CSV, and how many candidates fit Stage 2's 12 h, unstated. | `/ai-lab:plan` |
| 5 | minor | AC-3 | "Byte-identical to before" needs a golden file captured before the change; not said. | `/ai-lab:plan` |

Invented decisions: allowed flag combinations; block separator and trimming.

## Owner decision
—
