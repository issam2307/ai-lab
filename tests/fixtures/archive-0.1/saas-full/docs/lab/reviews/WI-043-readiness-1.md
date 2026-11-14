---
id: WI-043-readiness-1
type: review
subject: WI-043
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0008@1.0, ADR-0009@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-043#0cb81b8c]
date: 2026-10-17
---

# readiness review — WI-043

## Verdict
CONCERNS — deliverable in one session, but stale-alert de-duplication state and how ops scripts connect to the database are recorded nowhere.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5, AC-3 | "One Sentry event when a heartbeat turns stale" needs an "already alerted" state; `ops_heartbeat (job, last_success_at)` has no column and V043_1 adds none; in memory it repeats after every restart or swap; say where it lives (e.g. `alerted_at`, cleared when fresh). [Q-114 does not cover it] | /ai-lab:plan |
| 2 | major | S5 | How `ops` scripts reach the database: `DB_URL` is JDBC with `sslmode=verify-full`; `pg_dump`/`psql` need a libpq string and the CA file in the image; without a rule an executor may weaken sslmode (NFR-008); this item defines the Ops image, so name the convention. [no Q] | /ai-lab:plan |
| 3 | minor | S5 | "An S3 CLI" and "cron" not named; classic cron drops the container environment (`DB_OWNER_PASSWORD`, S3 keys). [no Q] | /ai-lab:plan |
| 4 | minor | S5 | "PostgreSQL client at the production major version" depends on Q-108 (open); say "the major version WI-001 pins". [Q-108 open] | /ai-lab:plan |
| 5 | minor | risk (Rollback) | Running the `-- DOWN:` block by hand leaves V043_1 in `flyway_schema_history`; the reverted image fails Flyway validation unless DOWN deletes that row (Migration naming contract issue for every item); "dumps expire after 30 days" holds only once WI-046 applies the rule. [no Q] | /ai-lab:plan |

Invented decisions: stale-alert de-duplication storage; ops database connection and TLS convention; S3 CLI and cron implementation and environment passing.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
