---
id: WI-017-readiness-1
type: review
subject: WI-017
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0005@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-017#f4170642]
date: 2026-10-17
---

# readiness review — WI-017

## Verdict
FAIL — as written the lead-time range is undefined (lab_check WI-017:33), so AC-2 cannot be verified; Q-115 resolves it; two other gaps could cause rework.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | AC-2 | "Outside the allowed range" has no bounds. [Q-115 resolves: 30–120 days, default 90] | /ai-lab:plan revise: apply Q-115, add bound cases (29 and 121 refused, 30 and 120 accepted) |
| 2 | major | S5 | Field rules not recorded: which fields may be empty on `PUT`, max lengths, postcode format, tenant postal address structure (client has line 1, line 2, postcode, city). [no Q] | /ai-lab:plan |
| 3 | major | S5 | Signature block layout in the preview (order, labels such as "ORIAS n°") invented here; WI-028 later renders the signed-off signature, so they can differ. [Q-106 partial: link the signature part of `legal/first-send/` or define one shared renderer] | /ai-lab:plan |
| 4 | minor | S5 | Reply-to "syntax check" rule not stated; WI-020's `EmailValidator` does not exist yet, so two rules could ship. [no Q] | /ai-lab:plan |
| 5 | minor | S3 | Settings-change action needs a label in `action-labels.ts`, not in files. [no Q] | /ai-lab:plan (WI-016 #1) |
| 6 | minor | risk | `intent-gap` flag can be dropped once Q-115 is applied. [Q-115] | /ai-lab:plan |

Invented decisions: required fields, lengths and address structure; signature-block layout; reply-to syntax rule; lead-time range (until Q-115 is applied).

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
