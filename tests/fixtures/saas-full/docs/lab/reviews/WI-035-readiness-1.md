---
id: WI-035-readiness-1
type: review
subject: WI-035
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, ADR-0005@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-035#1f282f22]
date: 2026-10-17
---

# readiness review — WI-035

## Verdict
CONCERNS — the mapping is complete, but the listed files miss the security config and some payload decisions are open.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S3 | A public CSRF-exempt `POST /webhooks/brevo/{secret}` requires editing `rd/identity/SecurityConfig.java` (WI-009), not listed (same as WI-032 #2). [no Q] | /ai-lab:plan: list it (5 files) |
| 2 | minor | S5 | Payload field for `occurred_at` and its time zone unstated (Brevo sends date string and epoch); drives 35-day retention and WI-036 windows. [no Q] | /ai-lab:plan |
| 3 | minor | S5 | Single event per request or Brevo's batched array unstated; WI-046 configures the webhook accordingly. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | Response to an authenticated but unparseable body (`200` and drop, or `400` and retry) open. [no Q] | /ai-lab:plan |
| 5 | minor | S5 | Precedence between `complained` and a later hard bounce (or reverse) unstated. [no Q] | /ai-lab:plan |

Invented decisions: `occurred_at` source; single vs batched payload; malformed-body response; `bounced`/`complained` precedence.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
