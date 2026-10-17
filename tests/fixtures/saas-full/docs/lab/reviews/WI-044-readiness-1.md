---
id: WI-044-readiness-1
type: review
subject: WI-044
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0007@1.0, ADR-0012@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-044#ef0ebc4d]
date: 2026-10-17
---

# readiness review — WI-044

## Verdict
CONCERNS — mostly self-contained, but the JOURNAL listing WI-045 relies on is defined here and no AC covers it.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | AC-4, S3 | Object listing contract includes area `JOURNAL` (`journal/` in `BACKUP_BUCKET`, other credentials), used by WI-045; planner decisions, file note and AC-4 cover only the tenant area; add the JOURNAL case (right bucket, no tenant context). [no Q] | /ai-lab:plan |
| 2 | minor | S5 | "`import_job` rows over 30 days old": created or finished timestamp. [no Q] | /ai-lab:plan |
| 3 | minor | S3 | V044_1 lists only `removed_at`, the trigger and DOWN; the retention job needs `rd_app` DELETE on `email_event`, `unmatched_email_event`, `invitation`, `password_reset`, `import_job`, `recovery_code`; clearing `password_hash` and `totp_secret_enc` may need NOT NULL dropped. [no Q] | /ai-lab:plan |
| 4 | minor | AC-2 | Q-109 matches the planner decision and includes last sign-in, but AC-2's Then omits `last_sign_in_at`; cite Q-109 instead of "reported as an owner decision". [Q-109 resolves once applied] | /ai-lab:plan |
| 5 | minor | S3 | design § Entities gives `support_grant` 12-month retention; neither the design's `retention` row nor this item purges it; add it or log it. [no Q] | /ai-lab:plan |
| 6 | minor | risk (Rollback) | Same `flyway_schema_history` problem as WI-043 #5. [no Q] | /ai-lab:plan |

Invented decisions: `import_job` ageing timestamp; whether the JOURNAL area of `ObjectStorage.list` is built and tested here.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
