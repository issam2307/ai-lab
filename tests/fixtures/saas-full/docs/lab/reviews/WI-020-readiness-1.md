---
id: WI-020-readiness-1
type: review
subject: WI-020
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0007@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-020#eb416eab]
date: 2026-10-17
---

# readiness review — WI-020

## Verdict
CONCERNS — deliverable from what it links, but large for one session, and the Member's pre-DPA view depends on an open WI-018 decision.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | Migration, CRUD, search, syntax and MX validator with a port, transactional deletion with journal entry, four screens and an E2E; likely > ≈500 lines. [no Q] | /ai-lab:plan: split (a) API, migration, `EmailValidator`, deletion; (b) screens and Flow 4 E2E — or confirm the estimate |
| 2 | major | AC-5, S5 | Only Admin-without-DPA tested; the Member's view depends on WI-018 #2 (`GET /dpa`). [no Q] | /ai-lab:plan: add the Member case once WI-018 decides |
| 3 | minor | S5, S3 | MX lookup implementation not chosen (JNDI DNS or a library); a library touches `backend/pom.xml`, not in files. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | Required client fields and postcode format not given; whether an unchanged address re-runs MX check open. [no Q] | /ai-lab:plan |
| 5 | minor | AC-1 | Only the `bounced` correction tested; clearing `complained` (design § Book) not proved. [no Q] | /ai-lab:plan |

Invented decisions: required fields and postcode rule; MX implementation; MX re-check on an unchanged address.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
