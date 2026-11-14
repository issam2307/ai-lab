---
id: WI-002-readiness-1
type: review
subject: WI-002
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0002@1.0, ADR-0008@1.0, ADR-0009@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, WI-002#c8388df7]
date: 2026-10-17
---

# readiness review — WI-002

## Verdict
FAIL — clearly more than one session (about eight external integration points); Q-105 is open (staging hostname, lab_check WI-002:32); role creation, staging DNS, secrets, the `migrate` image and the "deployed tag" source are left to the executor.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S1 | Spans Scaleway instance, database, bucket and registry, SSH deploy, Caddy certificate and DNS, the two-container swap, a scheduled scan and `/health`. Split into (a) `staging.sh` up/down, `compose.local.yml`, Caddy edge settings and `/health`; (b) `deploy.yml` with the `release.sh` swap and `scan-deployed.yml`. [no Q] | /ai-lab:plan |
| 2 | major | S5 | How `rd_owner` and `rd_app` are created on DB-DEV-S (Scaleway user API, or `CREATE ROLE` as admin over a stated network path) is not said — exactly what A-017 tests in WI-005. [no Q] | /ai-lab:plan |
| 3 | major | S5 | Each `up` gives a new IP; how the staging DNS record is updated before Caddy requests a certificate, and how `deploy.yml` learns the host, are not said. Q-105 gives the name, not the mechanism. [Q-105 open, partial] | /ai-lab:plan |
| 4 | major | S5 | Staging secrets: who generates role passwords and keys, how `/opt/renewaldesk/.env` is written; per-service env scoping missing (`DB_OWNER_PASSWORD` to `migrate` only, design § Secrets and keys). [no Q] | /ai-lab:plan |
| 5 | major | S5 | What the `migrate` service runs (app image in Flyway-only mode, or a Flyway image with mounted migrations) is not said. [no Q] | /ai-lab:plan |
| 6 | major | AC-4 | Source of "the deployed tag" undefined (staging deleted after use, production absent before WI-046); the manual-dispatch log does not prove failure on a critical/high finding. [no Q] | /ai-lab:plan |
| 7 | minor | S3 | AC-1 puts GreenMail on staging, but `compose.yml` lists only `caddy`, `app-a`, `app-b`, `migrate`; no staging override or profile listed. [no Q] | /ai-lab:plan |
| 8 | minor | AC-2 | A swap with no failed request needs Spring graceful shutdown (`application.yml` not listed) and Caddy retry settings; neither recorded. [no Q] | /ai-lab:plan |
| 9 | minor | AC-5 | `/health` 200/503 checked by manual `curl` only; no integration test file listed. [no Q] | /ai-lab:plan |
| 10 | minor | S5 | JDBC `sslmode=verify-full` (design § Data protection) needs the Scaleway CA certificate; source not said. [no Q] | /ai-lab:plan |

Invented decisions: staging hostname (Q-105 open); role-creation mechanism; staging DNS update and deploy target; secret generation and per-service env; `migrate` image and command; deployed-tag source; where the staging mail sink runs.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
