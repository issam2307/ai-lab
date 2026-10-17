---
id: WI-014-readiness-1
type: review
subject: WI-014
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, ADR-0011@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-014#58dee6b8]
date: 2026-10-17
---

# readiness review — WI-014

## Verdict
FAIL — the Admin-name clarification is open as written, and re-inviting a removed or expired-invited user is blocked by the unique email, so the Rollback does not work.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, AC-4, AC-5 | Admin-name clarification marker still open in the email and removal dialog. [Q-112 resolves: use the email address, no schema change] | /ai-lab:plan |
| 2 | major | S5 | Q-112 departs from design § Notifications, the NFR-030 verification row and ADR-0011 ("Admin's name and email"); no Supersedes line records it (Q-110 has one). [Q-112 partial] | /ai-lab:plan |
| 3 | blocker | S5, risk | Inviting an address whose user is `removed` (row kept 30 days) or `invited` with an expired token returns `409 EMAIL_ALREADY_USED`; Flow 9 has no re-send; the Rollback's "re-invite them" fails; decide whether `POST /users` re-issues for such a same-tenant user. [Q-109 frees the address only after 30 days] | /ai-lab:plan |
| 4 | major | S5, AC-2, AC-4 | (a) Whether removing an invited Admin or changing an invited user's role sends the Admin-change email; (b) whether the last-Admin rule counts only `active` Admins; (c) concurrent demotions have no guard and no AC. [no Q] | /ai-lab:plan |
| 5 | minor | S5 | Admin-change email subject and French wording per change type not given; whether `removed` users are listed (Flow 9 shows invité and actif). [no Q] | /ai-lab:plan |
| 6 | minor | S1 | User management, after-commit notifier, a screen with three dialogs and Flow 9 E2E; borderline M. [no Q] | /ai-lab:plan |
| 7 | minor | S5 | `SUPPORT_ADDRESS` value undecided but tests set it; audit action codes for role changes and removals unnamed (see WI-010 #6). [Q-105 open] | /ai-lab:plan |

Invented decisions: Admin name (Q-112 resolves); re-invite of removed or expired-invited users; email triggers for invited Admins; last-Admin counting and concurrency guard; email subject and wording; whether removed users are listed; audit action codes.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
