---
id: WI-013-readiness-3
type: review
subject: WI-013
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0003@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-013#3eafaa41]
date: 2026-10-17
---

# readiness review — WI-013

## Verdict
CONCERNS — the pass-2 finding #1 is fixed. AC-3 follows ADR-0003 as approved (Q-035), and its four paths are complete and consistent with AC-4's choice of timing run. AC-1 accepts an empty request ID, consistent with WI-006. The live-run preconditions and the owner's approval are still open.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | DoR R3, R4 | Neither is met yet: R3 needs the key, `eur_per_usd`, the Console limit and the style-file markers; R4 needs the pilot paths (Q-029 "not known") | owner; recorded in the backlog |
| 2 | minor | risk | `money`, `external-party`: the owner must approve this item explicitly and be at the machine for the live runs | owner at GATE-4 |

Invented decisions: none.

## Owner decision
Plan mode — approval at GATE-4.
