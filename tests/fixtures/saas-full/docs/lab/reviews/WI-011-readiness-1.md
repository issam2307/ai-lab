---
id: WI-011-readiness-1
type: review
subject: WI-011
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0003@1.0, ADR-0010@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-011#b2615671]
date: 2026-10-17
---

# readiness review — WI-011

## Verdict
CONCERNS — deliverable, but the invite vs re-send request contract, a second first-Admin address, and the invitation email body are not recorded.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | AC-4, S5 | Request body of `POST /operator/tenants/{id}/admin-invitation` for new invite vs re-send undefined; AC-4's "path B for a user of A → 404" holds only if the call names a user ID; an email gets `409 EMAIL_ALREADY_USED` (AC-3, ADR-0003). [no Q] | /ai-lab:plan |
| 2 | major | S5 | A new first-Admin invite to a different address while one is pending (typo fix) is uncovered; the mistyped recipient keeps a valid 7-day token and the wrong address stays held by the unique index; decide whether the new invitation voids or removes the earlier invited user. [no Q] | /ai-lab:plan |
| 3 | major | S5 | Only the invitation email subject is recorded (Flow 1); French body and content limits (brokerage name, link, 7-day validity) missing; WI-014 reuses this template. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | "Creates and invites in one go": one call with `email` or two chained SPA calls; partial failure undefined; name and declared book size validation not given. [no Q] | /ai-lab:plan |
| 5 | minor | S1 | Two capabilities (tenant creation; tokens and invitations) plus three screens; borderline M. [no Q] | /ai-lab:plan |
| 6 | minor | S5 | Audit action codes for tenant creation and invitations unnamed (see WI-010 #6). [no Q] | /ai-lab:plan |

Invented decisions: invite vs re-send request shape; behaviour on a second, different first-Admin address; invitation email body; single vs chained calls; field validation; how a token is voided.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
