---
id: WI-051-readiness-1
type: review
subject: WI-051
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0007@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-051#ca334976]
date: 2026-10-17
---

# readiness review — WI-051

## Verdict
FAIL — DoR R3 needs an NFR-002 change request not yet raised (Q-057); the item's rules and AC-4's "D15 as amended" depend on wording that does not exist yet.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | DoR R3, AC-4 | Refusal and field rules come from ADR-0007's proposed wording; the approved NFR-002 wording and amended D15 do not exist yet (deferred row 2026-10-17, WI-030 #3), so AC-4's Verify points at a missing criterion. | `/ai-lab:change-request` once KC-01 passes (Q-057), then `/ai-lab:plan`, then readiness again |
| 2 | major | S5 | For character images the Q-028 rights note ("no publisher-set characters…") and WI-034's `trigger` field have no defined value: keep, replace or drop? | Same change request, then `/ai-lab:plan` |
| 3 | major | S3, S5 | Usage line has no `--config` / `--dataset`, yet AC-3 needs config hashes; character-mode `--lora` (needed by WI-052 AC-4) is in neither item's files or ACs. | `/ai-lab:plan` |
| 4 | minor | AC-1 | No refusal case for a pick whose record's `character` ≠ `--character`, or a pick count outside 10–20. | `/ai-lab:plan` |

Invented decisions: NFR-002 / D15 wording; rights note and trigger for character images; source of config paths; character-mode `--lora`.

## Owner decision
—
