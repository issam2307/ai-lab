---
id: WI-008-readiness-1
type: review
subject: WI-008
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-008

## Verdict
CONCERNS — the rules are clear and correctly gated on R2. But the draft data shape is not defined anywhere this item can see, and WI-006 and WI-007 produce drafts in the same wave.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | The structure of the `draft` and `rules` arguments is not defined in any linked artifact. WI-006, WI-007 and WI-009 need one shared definition | /ai-lab:plan |
| 2 | minor | Run behavior | "check on its own output yields the same flags" is wrong for the 14-tag NOTICE. Say "the same draft and BLOCKING flags" | /ai-lab:plan |
| 3 | minor | S1, DoR R2 | Extra title rules from the R2 reading may enlarge the item. Re-size it at R2 time | /ai-lab:plan |
| 4 | minor | S5 | The unit of the 140 limit (code points or Etsy's count) is not stated | owner R2 reading |

## Owner decision
Plan mode — approval at GATE-4.
