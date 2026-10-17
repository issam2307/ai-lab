---
id: WI-001-readiness-1
type: review
subject: WI-001
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0002@1.0, ADR-0008@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, WI-001#b78c338f]
date: 2026-10-17
---

# readiness review — WI-001

## Verdict
FAIL — Q-108 is open (PostgreSQL major version, lab_check WI-001:31), so the executor would pick the Testcontainers version; Java/Spring Boot versions, base image and owner-credential binding are also unrecorded.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | Java major version, Spring Boot version, Maven wrapper version and runtime base image (and non-root user) are not recorded; the base image drives Trivy results and every later item builds on them. [no Q] | /ai-lab:plan (Build dependencies contract) |
| 2 | major | S5 | The Config keys contract puts `DB_OWNER_PASSWORD` in the app's `application.yml`, while design § Secrets and keys reserves the owner password for `migrate` and `ops`; the item does not say which process binds owner credentials or that the runtime app never receives them (same gap in WI-002 #5). [no Q] | /ai-lab:plan |
| 3 | major | AC-3 | Verify ("CI log shows the Trivy steps") passes even with a misconfigured severity gate; prove a fixable critical/high fails the build (flags `--severity CRITICAL,HIGH --ignore-unfixed --exit-code 1`, or a negative run with a known-vulnerable pinned dependency). [no Q] | /ai-lab:plan |
| 4 | minor | AC-2 | Verify covers only the CI half; nothing proves the pre-commit hook refuses the commit; use a string gitleaks matches but GitHub push protection does not. [no Q] | /ai-lab:plan |
| 5 | minor | AC-1 | No migration shipped; say whether a test-only migration in `src/test/resources` gives Flyway something to migrate and `rd_app` a table to query. [no Q] | /ai-lab:plan |
| 6 | minor | S3 | `backend/mvnw` and `backend/.mvn/wrapper/` are not listed. [no Q] | /ai-lab:plan |
| 7 | minor | AC-4 | Files say `.env.example` has "no values", but the contract gives defaults (`MAIL_RATE_PER_SECOND` 5, `*_ENABLED` true). [no Q] | /ai-lab:plan |
| 8 | minor | S5 | `backlog.md` (Shared contracts) and `quality.md` are draft link targets; approved at GATE-4. [no Q] | /ai-lab:plan (GATE-4) |

Invented decisions: PostgreSQL major version (Q-108 open); Java and Spring Boot versions; base image and runtime user; which process gets `DB_OWNER_PASSWORD`; test-only sample migration.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
