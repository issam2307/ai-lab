---
id: WI-040-readiness-1
type: review
subject: WI-040
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-040#ef67bb44]
date: 2026-10-17
---

# readiness review — WI-040

## Verdict
CONCERNS — deliverable, but probably more than one session, and AC-4 changes a shared test harness the item does not list.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | SQL function, grant API, session start and end, per-request check with audit, scope enforcement, tenant-list badge, Admin screen, Operator badge, SPA support mode and an E2E; well past ≈500 lines; split backend (grants, lookup, sessions, audit) from SPA support mode and screens. [no Q] | /ai-lab:plan |
| 2 | major | S3 / AC-4 | Running `RoleMatrixTest`'s "Operator (active grant)" column with a real session edits WI-009's shared harness (registry rows are not enough); harness file not in files (D3 risk); list it or move the real-session variant into a `rd/support` test. [no Q] | /ai-lab:plan |
| 3 | minor | S5 | `GET /support-grants` response shape (live grant or history) and whether dead-grant detection writes `SUPPORT_SESSION_ENDED` not stated. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | SPA support-mode screen allow-list must be derived from the Q-063 matrix row; name the screens. [no Q; Q-063 is design input] | /ai-lab:plan |

Invented decisions: `GET /support-grants` response; `SUPPORT_SESSION_ENDED` on expiry or revocation; support-mode screen list (derivable).

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
