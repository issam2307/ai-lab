---
id: WI-029-readiness-1
type: review
subject: WI-029
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-029#2b723c2f]
date: 2026-10-17
---

# readiness review — WI-029

## Verdict
CONCERNS — deliverable in one session, but the refresh response contract is ambiguous and window edges are untested.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S5 | `{batchId, itemCount}`: count added this run or draft's total `PROPOSED`; WI-030's "Actualiser" consumes it. [no Q] | /ai-lab:plan: define `itemCount` |
| 2 | minor | AC-1 | Window "inclusive at both ends" but only yesterday and +91 days tested; seed today and today + 90. [no Q] | /ai-lab:plan |
| 3 | minor | AC-3 | Preparer skips `PENDING` tenants (planner decision) but no AC covers it. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | Refresh must return `409 ACCOUNT_READ_ONLY` before WI-039's filter exists; say whether the local check is removed by WI-039 or stays. [no Q] | /ai-lab:plan |

Invented decisions: meaning of `itemCount`.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
