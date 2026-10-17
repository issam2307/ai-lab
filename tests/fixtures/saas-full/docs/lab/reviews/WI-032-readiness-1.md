---
id: WI-032-readiness-1
type: review
subject: WI-032
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0005@1.0, ADR-0007@1.0, ADR-0009@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-032#c9200425]
date: 2026-10-17
---

# readiness review — WI-032

## Verdict
CONCERNS — behaviour fully specified, but the listed files omit code the item has to change.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S3 | "Sets `objected_at` on its client at commit" needs WI-024's commit writer (`rd/importing/commit/`), not in files; a `RowCheck` only flags rows; breaks D3. [no Q] | /ai-lab:plan: add it (7 → 8 files) or describe a hook needing no commit change |
| 2 | major | S3 | `/o/**` outside CSRF and authentication requires editing `rd/identity/SecurityConfig.java` (WI-009) and possibly WI-003's SPA forwarding in `rd/platform/web/`; neither listed. [no Q] | /ai-lab:plan |
| 3 | minor | S5 | Audit `actor_id` for actor `client` unstated. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | Journal "email HMAC": the suppression hash (with `tenant_id`) or a separate HMAC. [no Q] | /ai-lab:plan: "the suppression hash and its key ID" |

Invented decisions: `actor_id` value; which HMAC goes in the journal entry.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
