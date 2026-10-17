---
id: WI-013-readiness-1
type: review
subject: WI-013
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0003@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-013#60806ce8]
date: 2026-10-17
---

# readiness review — WI-013

## Verdict
FAIL — AC-3's lock rule either opens an account-enumeration oracle or depends on an unrecorded mechanism, and the per-IP limit has no recorded IP source.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | AC-3, S5 | "An unknown email never reveals a lock": if known accounts get `429` after 5 failures while unknown get `401`, existence leaks in 6 requests, contradicting ADR-0003 and T-005; the alternative (unknown emails throttled alike, held in memory) is not recorded; AC unverifiable. If the owner accepts the residual, ADR-0003 changes. [no Q] | /ai-lab:plan; /ai-lab:change-request if the residual is accepted |
| 2 | major | S5 | Client IP for "≤ 10 resets per IP per hour" behind Caddy (header, trusted proxy) recorded nowhere. [no Q] | /ai-lab:design (Deployment) or /ai-lab:plan shared contract |
| 3 | major | S5 | Reset request for an `invited` or `removed` user undecided; an invited user could set a password outside invitation acceptance. [no Q] | /ai-lab:plan |
| 4 | major | S1 | Four capabilities (reset, change, password-step throttle, three Bucket4j limits incl. a filter on every API request) plus screens and Flow 2 E2E; split out rate limits. [no Q] | /ai-lab:plan |
| 5 | minor | risk | Per-user filter on every `/api/v1` request is a wide footprint, not flagged `wide-footprint`. [no Q] | /ai-lab:plan |
| 6 | minor | S5 | Reset email French body not given; whether a new request voids earlier tokens; screen after completed reset. [no Q] | /ai-lab:plan |
| 7 | minor | S5 | The "open point reported to the owner" (no screen for `PUT /me/password`) has no Q-nnn and no deferred.md row. [no Q] | /ai-lab:plan |

Invented decisions: lock disclosure for known vs unknown emails; client-IP source; reset for non-active users; reset email body; outstanding-token handling; screen after completion; Bucket4j refill mode.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
