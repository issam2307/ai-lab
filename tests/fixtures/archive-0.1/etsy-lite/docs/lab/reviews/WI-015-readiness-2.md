---
id: WI-015-readiness-2
type: review
subject: WI-015
kind: readiness
verdict: PASS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, brief@1.0, design@1.0, quality@0.1, WI-015#f05edc23]
date: 2026-10-17
---

# readiness review — WI-015

## Verdict
PASS — pass-1 findings #1–#2 are fixed. The limits are imported from `etsy_rules.py` with a fixed sentence, WI-008 is in `depends_on` with the waves reordered, and the inputs are typed as `FolderInput`. The signatures match WI-006 AC-1.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | AC-1 | The item does not say where the monkeypatch is applied. Patching `drafter.prompt.TAG_COUNT` would also pass if `prompt.py` kept its own copies, breaking ADR-0002's single authority without a test failure | patch `drafter.etsy_rules` and read it at call time, or assert `prompt.TAG_COUNT is etsy_rules.TAG_COUNT` |

Invented decisions: none.

## Owner decision
Plan mode — approval at GATE-4.
