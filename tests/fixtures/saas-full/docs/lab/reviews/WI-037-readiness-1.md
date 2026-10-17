---
id: WI-037-readiness-1
type: review
subject: WI-037
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, ADR-0005@1.0, ADR-0009@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-037#4b365acb]
date: 2026-10-17
---

# readiness review — WI-037

## Verdict
FAIL — the log-source adapter (third-party API or file format) is undecided, and NOT_FOUND → `QUEUED` can re-send an email already sent when the restore window exceeds the log retention, breaking NFR-027.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | Log source still a clarification marker. [Q-118 partial: rule (API if C-12 shows search by message ID or `X-RD-Item`, else `--log <file>`) and a DoR line on the C-12 result; still needed per branch: Brevo search endpoint, auth, paging and status mapping, or export columns and status values (failure-behavior rule 4)] | /ai-lab:plan (apply Q-118; add C-12 facts once recorded) |
| 2 | major | S5 / AC-3 | ADR-0009 window "since the backup" can exceed A-026's 7-day log retention (weekly dump up to 7 days old, snapshots 30 days); an item sent before the horizon comes back NOT_FOUND → `QUEUED` and is sent twice; A-026 fallback is "unproven stays `UNKNOWN`"; rule needed (NOT_FOUND treated as UNAVAILABLE when `--since` is older than retention, or refuse) plus a `ReconcileSendsIT` case. [no Q] | /ai-lab:plan |
| 3 | major | S5 | Found-bounced → `BOUNCED` does not say the client becomes `bounced` (design: "item `BOUNCED`, client `bounced`") or whether an `email_event` is written for WI-036's rates; otherwise the address goes into the next batch. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | `sent_at` defined only for found → `SENT`; not for `DELIVERED`/`BOUNCED` or `QUEUED` → `UNKNOWN` on UNAVAILABLE (no attempt, so the unknown-resolver's 24 h may never start). [no Q] | /ai-lab:plan |
| 5 | major | risk | A real run cannot be undone and a wrong NOT_FOUND emails a client; add `irreversible`; Rollback should require a reviewed `--dry-run` first (or point to WI-045's runbook step). [no Q] | /ai-lab:plan |
| 6 | minor | S1 | Sized S, but a Brevo API client (auth, paging, rate limits) could exceed S; re-check once Q-118 is applied. [Q-118] | /ai-lab:plan |

Invented decisions: Brevo log adapter (API contract or export format); NOT_FOUND outside log retention; side effects of a reconciled `BOUNCED`; `sent_at` for reconciled `DELIVERED`/`BOUNCED`/`UNKNOWN`.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
