---
id: WI-034-readiness-1
type: review
subject: WI-034
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0004@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, ux@1.0, WI-034#37b74da9]
date: 2026-10-17
---

# readiness review — WI-034

## Verdict
CONCERNS — small and well bounded, but tag handling and one AC are ambiguous.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S5 | "`group = c` and tag `ENVOI_INCERTAIN`, whatever else matches": other tags (e.g. "client non joignable") dropped or kept. [no Q] | /ai-lab:plan |
| 2 | minor | AC-1 | "No other tenant is touched" contradicts a job iterating every tenant; Given seeds nothing in tenant B. [no Q] | /ai-lab:plan: seed a 25 h item in B, assert it is updated only in B's own transaction |
| 3 | minor | D17 | UX-09's second half verified manually; an E2E could seed `sent_at` via a fixture; acceptable if the reason is recorded. [no Q] | /ai-lab:plan (optional) |

Invented decisions: whether other tags stay on a group (c) row.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
