---
id: WI-001-readiness-1
type: review
subject: WI-001
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-001

## Verdict
CONCERNS — the item can be delivered once it is revised for Q-029 and R4. Today AC-4 has no pilot folders, and two small output details are left for the executor to pick.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | DoR R4, AC-4 | AC-4 still carries the open clarification question, but Q-029 answers it (the KC-01 tag-pilot folders). Context links R1, not R4 | /ai-lab:plan; the owner records the paths |
| 2 | major | DoR R1 | R1 is not met yet (Q-027: the C-10 trial has not been run) | owner runs the trial; /ai-lab:plan records it |
| 3 | major | S5, S3 | How fixture PDFs are produced is not stated: pypdf cannot write text pages, and the only dev extra is pytest | /ai-lab:plan |
| 4 | minor | S5, AC-2 | "truncated at page n of N" does not define n: the last page sent or the first page cut | /ai-lab:plan |
| 5 | minor | S5 | The input notices (truncation, no PDF) do not belong to the title, tags or description field | /ai-lab:plan |
| 6 | minor | AC-4 | "Largest value" in the A-010 rule should mean the largest folder total | /ai-lab:plan |

## Owner decision
Plan mode — approval at GATE-4.
