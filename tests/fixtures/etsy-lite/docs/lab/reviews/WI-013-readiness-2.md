---
id: WI-013-readiness-2
type: review
subject: WI-013
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0003@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-013#8455d92b]
date: 2026-10-17
---

# readiness review — WI-013

## Verdict
CONCERNS — pass-1 findings 1–5 are fixed (the secret grep covers drafts and `runs.csv`, timing at the final cap, the restore path and the highest cost, R4/Q-029 linked, measured values kept apart from owner counts). Finding 6 (owner approval) is still open, and AC-3 departs from the approved cap rule without a record.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5, AC-3 | ADR-0003 § Decision and design A-010 set `pdf_char_cap` to the largest pilot value rounded up, which can be below 60,000. AC-3 "No raise" keeps 60,000 whenever the proposed cap is ≤ 60,000, so the cap is never lowered. This changes an approved rule, and no planner decision or Supersedes line records it | /ai-lab:plan (owner Supersedes question) or follow ADR-0003 |
| 2 | minor | risk | `money`, `external-party`: the owner must approve this item explicitly and be present at their machine (pass-1 #6) | owner at GATE-4 |

Invented decisions: none in the item text; finding 1 is an unrecorded deviation, not a gap.

## Owner decision
Plan mode — approval at GATE-4.
