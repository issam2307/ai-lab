---
id: WI-006-readiness-1
type: review
subject: WI-006
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0002@1.0, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-006

## Verdict
FAIL — AC-2 still carries the open effort question. The question is settled in the backlog, but the item does not link it. AC-4's tests can pass while the real spend-limit errors are mapped wrongly.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, AC-2 | The effort marker remains: use `output_config.effort` when it is set, cite the inference row, and add a test case with effort set | /ai-lab:plan |
| 2 | major | AC-4 | Where the spend-limit strings appear in the SDK error is not recorded, so the stubs only encode a guess | /ai-lab:plan (source) or /ai-lab:design |
| 3 | minor | S5, AC-4 | The messages for refusal, `max_tokens` and bad JSON are not stated | /ai-lab:plan |
| 4 | minor | AC-5 | "No key set" does not prove there was no network access. Block sockets in the test | /ai-lab:plan |
| 5 | minor | S5 | Which style file a dry run uses is not stated (the fixture headings and the real file differ) | /ai-lab:plan |
| 6 | minor | S1 | The item is at the top of M. Consider splitting `prompt.py` off | /ai-lab:plan |
| 7 | minor | risk | Needs the owner's explicit approval of this item | owner at GATE-4 |

## Owner decision
Plan mode — approval at GATE-4.
