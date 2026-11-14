---
id: WI-046-readiness-1
type: review
subject: WI-046
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0005@1.0, ADR-0008@1.0, ADR-0009@1.0, ADR-0011@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-046#f4008885]
date: 2026-10-17
---

# readiness review — WI-046

## Verdict
FAIL — the domain is unknown (Q-105 open), and the bucket lifecycle rules as specified cannot match the per-tenant object keys.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | Domain clarification marker backed by Q-105 (open): certificates, SPF/DKIM/DMARC, support MX, `SUPPORT_ADDRESS`, `APP_BASE_URL`, Caddy host and Brevo sending domain cannot be set; AC-4 and AC-5 cannot run. [Q-105 open] | owner answer Q-105, then /ai-lab:plan |
| 2 | blocker | AC-2, S5 | S3 lifecycle prefix filters match the key start, so rules on `imports/` and `exports/` never match `tenants/<id>/imports/…` and `tenants/<id>/exports/…` (design § Entities, Object storage keys contract); the NFR-040 backstop silently would not exist; choices (tag at upload in WI-008, WI-023, WI-041, or a rule per tenant) are outside this item; same for WI-002's staging rules; ADR-0009 prefix rules conflict with the key layout. [no Q] | /ai-lab:change-request |
| 3 | major | S1 | Two halves: scripted provisioning, production dispatch, scan retarget (AC-1 to AC-3) vs an owner-driven checklist across six providers with DNS propagation, Brevo verification and a timed outage test (AC-4, AC-5); traces 10 NFRs; split. [no Q] | /ai-lab:plan |
| 4 | major | AC-1, S5 | `check-a017.sh` (WI-005 AC-5) inserts tenants A and B as `rd_owner`; against production it writes test tenants; state the production mode (role checks only, or cross-tenant check in a rolled-back transaction). [no Q] | /ai-lab:plan |
| 5 | major | AC-4, S5 | DMARC policy (`p=`, `rua`, alignment mode) not recorded; "align" does not define the record; owner decision. [no Q] | /ai-lab:plan (or /ai-lab:design if it belongs in ADR-0005) |
| 6 | minor | S5 | A-021 leaves the second region open (nl-ams or pl-waw); who picks and on what basis. [no Q] | /ai-lab:plan |
| 7 | minor | AC-3 | How `scan-deployed.yml` learns the production tag (repository variable, deployment record, SSH query). [no Q] | /ai-lab:plan |
| 8 | minor | AC-5 | Location and format of the "DPA register" (D15) not linked. [no Q] | /ai-lab:plan |

Invented decisions: domain names (Q-105); lifecycle rules for per-tenant keys; production A-017 check; DMARC policy; second region; production tag discovery; DPA register location.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
