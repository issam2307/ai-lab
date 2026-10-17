---
id: WI-006-readiness-1
type: review
subject: WI-006
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-006#47579e9e]
date: 2026-10-17
---

# readiness review — WI-006

## Verdict
FAIL — Q-114 settles the alert lifetime but is not yet in the item; log files written inside the swapped containers are lost at every deploy, breaking NFR-029's 30-day retention, and the file that would fix it is outside the item.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 / NFR-029 | Daily files with `maxHistory=30` are written inside `app-a`/`app-b`, replaced at each swap, so 30-day retention fails silently; no host volume, path or per-instance name decided; `deploy/compose.yml` not in files. [no Q] | /ai-lab:plan |
| 2 | major | S5 | Q-114 covers only the one-off batch alert; how a stale `ops_heartbeat` reaches `/health/alerts` (computed at read time? which item creates `ops_heartbeat`?), the `OwnerAlerts` API used by WI-033, WI-036, WI-043, and Sentry repeat/dedup policy are open. [Q-114 partial] | /ai-lab:plan (Owner alert contract: each source and where it is stored) |
| 3 | major | S5 | Behind Caddy, the 10-per-IP-per-minute limit needs trusted forwarded headers (`X-Forwarded-For` from Caddy only); not recorded here or in WI-002/WI-003. [no Q] | /ai-lab:plan |
| 4 | major | S1 | Five concerns (JSON logging, Sentry and scrubber, client-error endpoint with two limits and a size cap, owner alerts plus migration, SPA reporter) plus Q-114 expiry, at the 8-file cap; split AC-4 (alerts and `sending_state`). [no Q] | /ai-lab:plan |
| 5 | minor | S5 | Q-114's `failure_alert_until` column is not in approved design § Entities (`sending_state`); record a Supersedes or extension line as for Q-110; once applied, review whether `intent-gap` can be cleared. [Q-114] | /ai-lab:plan |
| 6 | minor | AC-3 | Not recorded: status for a dropped anonymous report, status and code for a body over 8 KB, what counts as a "valid session", payload fields. [no Q] | /ai-lab:plan |
| 7 | minor | S3 | If the Spring Boot version lacks a built-in JSON log encoder, `backend/pom.xml` must change and is not listed. [no Q] | /ai-lab:plan |

Invented decisions: log file location and volume; heartbeat-alert path and `OwnerAlerts` API; Sentry repeat policy; forwarded-header trust; response codes for dropped and oversize reports; client-error payload shape.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
