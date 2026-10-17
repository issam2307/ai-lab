---
id: WI-002-readiness-1
type: review
subject: WI-002
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-002

## Verdict
CONCERNS — the number rules are well specified. A fixture directory is missing from `files`, and the edge cases of the pair format are left to the executor.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S3 | AC-3 needs a new fixture folder, but `tests/fixtures/folders/` is not in `files` | /ai-lab:plan |
| 2 | minor | AC-3 | It is ambiguous whether "31" sits on a page that is sent or on a page past the cut. Put a sentinel number only past the cut | /ai-lab:plan |
| 3 | minor | S5, AC-2 | `148x210mm`, uppercase `X` and `8.5 in x 11 in` are undecided as fact pairs | /ai-lab:plan |
| 4 | minor | S5 | "the same 3 pilot folders" does not link Q-029 or DoR R4 | /ai-lab:plan |

## Owner decision
Plan mode — approval at GATE-4.
