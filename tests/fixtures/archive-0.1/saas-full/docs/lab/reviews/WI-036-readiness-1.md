---
id: WI-036-readiness-1
type: review
subject: WI-036
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0005@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-036#4215835e]
date: 2026-10-17
---

# readiness review — WI-036

## Verdict
FAIL — the re-pause rule is still an open clarification as written; Q-117 settles it but adds a schema change the item does not plan for; a zero-denominator case is undefined.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | Re-pause after a lift still a clarification marker in the item. [Q-117 resolves: count only events after the last lift, `lifted_at` on `sending_state`; the lift sets `lifted_at`; the 7-day window and `GET /operator/sending` counts start from it] | /ai-lab:plan (apply Q-117) |
| 2 | major | S3 / risk | Q-117 adds `lifted_at` but files have no migration and Rollback says "no schema change"; a migration makes 9 files (> 8); put the column in WI-006's `sending_state` migration (next to Q-114's `failure_alert_until`) or split; fix Rollback and D8. [consequence of Q-117, no Q] | /ai-lab:plan |
| 3 | major | S5 | Rates with zero or tiny denominators undefined (no minimum for complaints or the account-wide rule); after a lift or in a week with no reminders, "sent" can be 0 while a late complaint or unmatched bounce arrives. [no Q] | /ai-lab:plan (owner question) |
| 4 | major | S1 | Two rule engines, a new Operator API, a batch screen change, a new Operator screen and an E2E; split (a) evaluator, per-tenant rule, `clientsToFix` with batch screen; (b) account-wide rule plus `GET/POST /operator/sending` and its screen; also absorbs #2. [no Q] | /ai-lab:plan |
| 5 | minor | S5 | `POST {paused, reason}`: which `reason` values an Operator may send, and whether the evaluator may change a `MANUAL` pause to `RATES` or alert during it. [no Q] | /ai-lab:plan |

Invented decisions: re-pause rule (Q-117, not yet applied); where `lifted_at` lives and its migration; rate when "sent" is 0 or small; accepted Operator `reason` values; manual vs rate-based pause interaction.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
