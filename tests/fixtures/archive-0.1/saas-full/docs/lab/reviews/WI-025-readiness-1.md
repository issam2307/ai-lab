---
id: WI-025-readiness-1
type: review
subject: WI-025
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, ux@1.0, WI-025#9da04105]
date: 2026-10-17
---

# readiness review — WI-025

## Verdict
CONCERNS — deliverable in one session; minor ambiguities in input bounds and filter options could cause rework.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S5, AC-2 | "At most 15 months apart" and "a 16-month window → 400" disagree by one (January to April next year is 15 apart but 16 buckets); `from` after `to` and single bound uncovered. [no Q] | /ai-lab:plan: state the count as inclusive buckets |
| 2 | minor | S5 | Filter options from `GET /policies/values` return ≤ 20 values per `q` (WI-021); a tenant with > 20 insurers gets an incomplete dropdown; state empty-`q` behaviour or use autocomplete. [no Q] | /ai-lab:plan |
| 3 | minor | AC-4 | Pipeline "load error" state from the screen inventory has no AC. [no Q] | /ai-lab:plan |

Invented decisions: window counting; filter control type.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
