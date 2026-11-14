---
id: WI-006-readiness-2
type: review
subject: WI-006
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0002@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-006#1af58e49]
date: 2026-10-17
---

# readiness review — WI-006

## Verdict
CONCERNS — pass-1 findings 1–6 are fixed (effort linked and tested, the spend-limit match, the message table, the socket block, the dry-run style, the WI-015 split). Finding 7 (owner approval) is still open, and a conflict with DoD D9 could cause rework at acceptance.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | DoR (D9), AC-3 | AC-3 lets the tests import `httpx` and limits the D9 grep to `drafter/`, but quality.md D9 runs `git grep -niE "…requests\|httpx\|urllib"` with no path. Run as written at acceptance, it matches `tests/test_model_client.py`. The pattern is also case-insensitive and unanchored, so the word "requests" in any comment in `drafter/` fails it | /ai-lab:plan (scope D9 to `-- drafter/` and match `import` lines) |
| 2 | minor | AC-2 | The source of the request ID is not named: the final message's `_request_id` or the stream object. The stub test passes either way; WI-013 AC-1 would only find a mismatch live | /ai-lab:plan (name the attribute, cite the SDK page) |
| 3 | minor | S5, AC-4 | The bad-JSON rule checks only the `title`/`tags`/`sections` types. It does not say whether a section with no `content`, or a non-string `heading`, is invalid draft JSON or left to the Assembler | /ai-lab:plan |
| 4 | minor | S5, AC-1 | AC-1 does not fix the complete set of request kwargs. A-011 budgets for adaptive thinking, but nothing says whether a `thinking` parameter is sent | /ai-lab:plan |
| 5 | minor | risk | `money`, `external-party`: the owner still needs to approve this item explicitly (pass-1 #7) | owner at GATE-4 |

Invented decisions: whether a section missing `content` is a provider error; the request-ID source attribute; whether `thinking` is sent.

## Owner decision
Plan mode — approval at GATE-4.
