---
id: WI-009-readiness-1
type: review
subject: WI-009
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-009

## Verdict
CONCERNS — buildable, but three things are not recorded anywhere: how notes text and brands reach `check`, the case rule for the AI patterns, and two of the three flag messages.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | `check(draft, facts, rules)` carries neither the notes text nor the `brands` list. State the signature, and say the WI-008 tests stay unchanged | /ai-lab:plan |
| 2 | major | S5, AC-1 | No case rule is given for `\bAI\b` and "artificial intelligence". Add a lowercase and a title-case test | /ai-lab:plan |
| 3 | minor | S5 | The AI and brand flag messages and the flag granularity are not stated | /ai-lab:plan |
| 4 | minor | AC-3 | The exact rendering of "(notes: …)" from `notes_facts` is not stated | /ai-lab:plan |
| 5 | minor | AC-4 | The past-truncation case is decided upstream in WI-002. Drop it or cite WI-002 AC-3 | /ai-lab:plan |
| 6 | minor | S3 | `drafter/etsy_rules.py` is missing from `files` if the AI patterns become constants | /ai-lab:plan |
| 7 | minor | S5 | The order of content rules and auto-fixes is not stated | /ai-lab:plan |

## Owner decision
Plan mode — approval at GATE-4.
