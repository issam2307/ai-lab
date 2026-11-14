---
id: WI-015-readiness-1
type: review
subject: WI-015
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0003@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-015#bd0d3b2e]
date: 2026-10-17
---

# readiness review — WI-015

## Verdict
FAIL — the Operator half cannot be built from what the item links: the sole Admin's user ID and the brokerage phone for the call-back are on no listed endpoint, and no dialog or email text is given.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S3, S5, AC-2, AC-4 | The Operator route needs the sole Admin's `{userId}` and the call-back (T-032) needs `tenant.phone`; WI-011's `GET /operator/tenants/{id}` returns neither; `rd/operator/tenants/` not in files. [no Q] | /ai-lab:plan: record the detail fields (active Admins' id and email, `phone`); add `backend/src/main/java/rd/operator/tenants/` to files (8, within limit) |
| 2 | major | AC-4, S5 | "The French texts show" names no text; ux.md Flow 9 gives only the button label; missing: Admin confirmation dialog, Operator dialog recalling the call-back, subject and body of the "your MFA was reset" email. [no Q] | /ai-lab:plan |
| 3 | minor | S5 | Audit action codes for the two resets not named (WI-016 labels). [no Q] | /ai-lab:plan (WI-016 #1) |
| 4 | minor | S5 | Outcome when the target is `invited` or `removed` (403, 404 or no-op) not given. [no Q] | /ai-lab:plan |

Invented decisions: tenant-detail response fields (Admin ID and email, brokerage phone); both dialog texts; reset email subject and body; audit action codes; handling of invited or removed targets.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
