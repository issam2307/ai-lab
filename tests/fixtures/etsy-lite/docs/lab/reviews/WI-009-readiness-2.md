---
id: WI-009-readiness-2
type: review
subject: WI-009
kind: readiness
verdict: PASS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, brief@1.0, design@1.0, quality@0.1, WI-009#82c33781]
date: 2026-10-17
---

# readiness review — WI-009

## Verdict
PASS — all 7 pass-1 findings are fixed: the signature comes through `facts.notes_text` and `rules.brands`, the case rule and its tests, the messages, the "(notes: …)" rendering, the WI-002 AC-3 citation, `etsy_rules.py` in `files`, and the rule order.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S5 | "Tags are checked one by one" and "one flag per rule per field" can be read against each other. No test has two offending tags, so one merged `tags` flag and one flag per tag would both pass | /ai-lab:plan (say the findings merge; add a two-tag case) |
| 2 | minor | S5 | "made with AI" matches both `\bAI\b` and the phrase pattern. The listed message text (both matches, or the longest) is not stated, and AC-1 does not assert it | /ai-lab:plan |

Invented decisions: the listed text when AI patterns overlap (message only, no change in behavior).

## Owner decision
Plan mode — approval at GATE-4.
