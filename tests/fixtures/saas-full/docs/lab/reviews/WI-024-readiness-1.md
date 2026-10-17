---
id: WI-024-readiness-1
type: review
subject: WI-024
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0007@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-024#4666c573]
date: 2026-10-17
---

# readiness review — WI-024

## Verdict
FAIL — clearly more than one session; the commit progress mechanism and the retry-after-failure behaviour are invented or contradict ADR-0007.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S1 | 14 row-rule cases, client matching, parallel DNS lookups, preview, shared CSV writer, chunked re-checking commit, audit event, three UI steps, full Flow 3 E2E and a 10,000-row format test; at max_files (8) with 9 traces; split (a) preview plus rejected-rows CSV (R-007, UX-04); (b) commit, summary, Flow 3 E2E. [no Q] | /ai-lab:plan |
| 2 | blocker | S5 | Flow 3 shows commit "progress" (up to 10 chunks); sync POST vs async job with polling, and which counts `GET /imports/{id}` exposes, not recorded; decides the API contract. [no Q] | /ai-lab:plan |
| 3 | major | S5 | Retry rule contradicts ADR-0007: a second commit relies on duplicate rejection, but ADR-0007 only flags fallback-key matches with empty insurer or policy type and imports them, so they would be imported twice; needs a resume marker (e.g. committed rows in `import_job.counts`); no AC for the failed-chunk path. [no Q] | /ai-lab:plan |
| 4 | major | S5 | Client matching open: (a) two rows with the same new email → one or two clients; (b) matched client's phone and address updated or kept; (c) which in-file duplicate is kept. [no Q] | /ai-lab:plan |
| 5 | major | S5 | Unreadable values open in the item. [Q-113 resolves: import with the field empty (term 12), flag "valeur illisible" in preview and CSV; AC-1 and AC-2 need that case and reason] | /ai-lab:plan (apply Q-113) |
| 6 | minor | S5 | `rejected.csv` columns (original headers incl. unmapped, or mapped fields; line number; reason column position) and whether the preview returns all or paged flagged/rejected rows (size ≤ 100) not stated. [no Q] | /ai-lab:plan |
| 7 | minor | AC-4 | Preview time only "logged", so the test passes above 30 s; names a 10,000-row file against a 5,000-row target; assert ≤ 30 s on 5,000 rows. [no Q] | /ai-lab:plan |
| 8 | minor | S5 | Error for preview or commit on a job in the wrong step not in the error model. [no Q] | /ai-lab:plan |

Invented decisions: commit progress mechanism; retry without duplicates; in-file client matching; updating a matched client; which in-file duplicate is kept; `rejected.csv` columns; flagged/rejected list shape; wrong-step error code.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
