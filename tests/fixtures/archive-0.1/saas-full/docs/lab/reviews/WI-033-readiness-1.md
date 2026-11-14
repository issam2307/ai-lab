---
id: WI-033-readiness-1
type: review
subject: WI-033
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, ADR-0005@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-033#9c79d7a5]
date: 2026-10-17
---

# readiness review — WI-033

## Verdict
CONCERNS — the state machine is fully specified, but this is the heaviest item and rests on an unrecorded SMTP-phase detection technique.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | About 12 concerns (claim and outcome transactions, token creation, three-way outcome, backoff and `FAILED`, stale sweep, failed-share alert, rate limiter, holds, batch `DONE`, frontend polling, E2E, Toxiproxy NFR-027 suite); plausibly > ≈500 lines on an irreversible, external-party item. [no Q] | /ai-lab:plan: split out AC-5 (progress polling and E2E sending case) |
| 2 | major | S5 | `REJECTED` vs `AMBIGUOUS` needs knowing whether the connection dropped before or after `DATA`; Spring Mail/JavaMail do not expose the phase; technique unrecorded; AC-2 and AC-3 rest on it. [no Q] | /ai-lab:plan: record the approach or an explicit spike |
| 3 | minor | S3 | Changing `MailTransport.send` to a three-way outcome affects WI-004's `SystemMailer`, not listed. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | How the batch screen finds an `APPROVED` still-sending batch after navigation (`GET /batches/current` returns only the draft). [no Q] | /ai-lab:plan |
| 5 | minor | S5 / AC-1 | Whether one 10 s run drains every due item unstated; "at most N per second" passes with one item per run. [no Q] | /ai-lab:plan |
| 6 | minor | S5 | Stale-sweep transition does not say it sets `sent_at = last_attempt_at` and calls `applyItemState`, though AC-3 expects both. [no Q] | /ai-lab:plan |
| 7 | minor | S5 | Context line "WI-006's open point on alert lifetime applies". [Q-114 resolves: 24 h, `failure_alert_until` on `sending_state`] | apply Q-114 to WI-006 and this line |

Invented decisions: SMTP-phase detection technique; how the progress screen finds the approved batch; per-run drain loop.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
