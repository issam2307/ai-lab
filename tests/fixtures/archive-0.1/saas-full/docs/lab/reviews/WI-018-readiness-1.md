---
id: WI-018-readiness-1
type: review
subject: WI-018
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-018#c7f84210]
date: 2026-10-17
---

# readiness review — WI-018

## Verdict
FAIL — as written the legal texts have no source (lab_check WI-018:34); Q-107 covers only who supplies them and by when; who may read the DPA status and whether the DPA step can be skipped are undecided.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, DoR | Missing: where the four texts are committed and in what format, the initial DPA version constant, a DoR gate; AC-4 needs the privacy notice to list exactly the app's cookies (lawyers' text carries real names, or the executor may insert the technical table); design § Legal review items lists only DPA and sub-processor list for the first engagement, so cite Q-107. [Q-107 partial] | /ai-lab:plan: record Q-107, the repository path (like Q-106), who supplies the cookie table; add a DoR line like R3 to quality.md |
| 2 | major | S5, AC-1 | Roles for `GET /dpa` open: item and design § Resources say Admin only, but Members see the Flow 1 empty state and the `shared/dpa/` status service is read by clients, import and home for every user. [no Q] | /ai-lab:plan (e.g. GET for Admin, Member, Operator with grant; POST Admin only); /ai-lab:design if it conflicts with design § Roles and permissions |
| 3 | major | S5, AC-3 | Whether the DPA panel can be left without accepting or blocks the session is not recorded. [no Q] | /ai-lab:plan |
| 4 | minor | S3 | DPA text page not in the screen inventory, so WI-003 creates no route; `app.routes.ts` not in files (8 of 8). [no Q] | /ai-lab:plan: child route inside `public/legal/` |
| 5 | minor | S3 | DPA acceptance action needs a label in `action-labels.ts`. [no Q] | /ai-lab:plan (WI-016 #1) |

Invented decisions: location and format of the legal texts and cookie table; initial DPA version; who may call `GET /dpa`; whether the DPA step can be skipped; DPA page route.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
