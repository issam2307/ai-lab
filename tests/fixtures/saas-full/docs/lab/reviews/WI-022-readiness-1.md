---
id: WI-022-readiness-1
type: review
subject: WI-022
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, ux@1.0, WI-022#64474a0b]
date: 2026-10-17
---

# readiness review — WI-022

## Verdict
CONCERNS — deliverable in one session; three small gaps in the data shape and API response could cause rework.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S5, AC-4 | `renewal_outcome.decided_by` undefined for an Operator under a grant (no `app_user` row): FK or not, and its value; AC-4 lets the Operator pass with any status, so a breaking FK choice for "renewed" goes unnoticed. [no Q] | /ai-lab:plan: state type and Operator value; make AC-4's Operator case use `renewed` |
| 2 | minor | S5 | "Reopening deletes the LOST row" shown only for `lost → todo`; `lost → reminder_sent` not covered. [no Q] | /ai-lab:plan |
| 3 | minor | S5 | Response of `POST /policies/{id}/status` (status code and body, incl. `nextRenewalDate`) not stated. [no Q] | /ai-lab:plan |

Invented decisions: `decided_by` shape and Operator value; outcome handling for `lost → reminder_sent`; status endpoint response.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
