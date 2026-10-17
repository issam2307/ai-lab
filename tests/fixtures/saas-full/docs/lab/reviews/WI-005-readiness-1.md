---
id: WI-005-readiness-1
type: review
subject: WI-005
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-005#a485e9f0]
date: 2026-10-17
---

# readiness review — WI-005

## Verdict
CONCERNS — deliverable, but the `tenant` table's column shapes are invented and then frozen by the "`tenant` table" contract, and the `access_state` values sit in an unlinked design section.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | `access_state` values (`PENDING`, `FREE_PERIOD`, `ACTIVE`, `READ_ONLY`, `DELETED`) are only in design.md#account-states, not linked. [no Q] | /ai-lab:plan (add the link) |
| 2 | major | S5 | Column types, nullability, defaults and checks invented while later items may not alter the table: postal address shape, `reply_to`, `paused_reason` values, `dpa_version` type, `lead_time_days` CHECK. Q-115 gives the range (30–120, default 90) but not where it is enforced. [Q-115 partial] | /ai-lab:plan |
| 3 | minor | S5 | Shape of `TenantContext.actor` (type plus ID for user, operator, system, client) not given; WI-007's `actor_type`/`actor_id` depend on it. [no Q] | /ai-lab:plan |
| 4 | minor | AC-1 | `@TenantId` insert and no-context cases need a tenant table; state it is a test-only table and entity, not shipped in `V005_1`, not tripping `SchemaTest`. [no Q] | /ai-lab:plan |
| 5 | minor | AC-3 | `flyway_schema_history` is not in the design's global list, and `tenant` (own policy, no `tenant_id`) needs explicit handling in `SchemaTest`. [no Q] | /ai-lab:plan |
| 6 | minor | AC-5 | Where `check-a017.sh` runs and where its credentials come from not said; also check `rolsuper` false. [no Q] | /ai-lab:plan |

Invented decisions: `tenant` column types and constraints; `TenantContext.actor` shape; test fixture table; host and credentials for the A-017 script.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
