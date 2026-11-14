---
id: WI-004-readiness-1
type: review
subject: WI-004
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0005@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, WI-004#2adb646d]
date: 2026-10-17
---

# readiness review — WI-004

## Verdict
CONCERNS — deliverable, but the `MailTransport` port WI-033 reuses is unspecified and after-commit send failure handling is unrecorded; Q-105 (sending subdomain) does not block (value from the environment).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | No Shared contracts row defines `MailTransport`; WI-033 needs custom headers (`List-Unsubscribe`, `List-Unsubscribe-Post`, `X-RD-Item`, `X-Mailin-custom`), From display name and Reply-To (ADR-0005), a returned message ID, and distinguishable failures (timeout, cut after DATA → ADR-0004 `UNKNOWN`). [no Q] | /ai-lab:plan |
| 2 | major | S5 | After-commit send failure not recorded: sync or async, retry or not, what is logged and sent to Sentry; an invitation (R-002) or reset (R-003) email can be lost silently. [no Q] | /ai-lab:plan; /ai-lab:design if the design must state it |
| 3 | minor | S5 | System-email From display name and base layout French header/footer text not given (D18). [no Q] | /ai-lab:plan |
| 4 | minor | AC-1/AC-2 | Not said whether GreenMail ITs run with STARTTLS required; record any test-profile override explicitly. [no Q] | /ai-lab:plan |

Invented decisions: `MailTransport` signature (headers, return value, error kinds); sync or async sending and failure handling; From display name; layout text.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
