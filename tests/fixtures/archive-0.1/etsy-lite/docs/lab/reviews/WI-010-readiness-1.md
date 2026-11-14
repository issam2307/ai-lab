---
id: WI-010-readiness-1
type: review
subject: WI-010
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-010

## Verdict
CONCERNS — the largest item: it combines the writer, the pipeline and the CLI wiring. It also creates the draft-file format that WI-011 and WI-012 parse, without recording that format.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | The header format and FLAGS line format are not recorded, and WI-011 and WI-012 parse them | /ai-lab:plan |
| 2 | major | S1 | Two concerns (the writer, the pipeline orchestration), about 12 test scenarios. Consider splitting | /ai-lab:plan |
| 3 | minor | S5 | The suffix order for a dry run that clashes with an existing name is open | /ai-lab:plan |
| 4 | minor | S5 | How NOTICE flags and field-less notices print is not stated | /ai-lab:plan |
| 5 | minor | AC-5 | The key-leak check covers only a completed run; also check the error-path output and log row | /ai-lab:plan |
| 6 | minor | AC-4 | The `draft_file` and `blocking_flags` values in a provider-error row are not stated | /ai-lab:plan |
| 7 | minor | risk | Needs the owner's explicit approval of this item | owner at GATE-4 |

## Owner decision
Plan mode — approval at GATE-4.
