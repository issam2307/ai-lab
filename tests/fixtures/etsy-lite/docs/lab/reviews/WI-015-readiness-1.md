---
id: WI-015-readiness-1
type: review
subject: WI-015
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, brief@1.0, design@1.0, quality@0.1, WI-015#2251b32c]
date: 2026-10-17
---

# readiness review — WI-015

## Verdict
CONCERNS — new item split out of WI-006. It is small and well bounded, but the tag/title-limit instruction leaves its wording and its source open, which conflicts with ADR-0002's single-authority rule.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | "Exactly 13 tags under Etsy's rules, and a title of at most 140 characters" leaves two things open: whether the prompt spells out the per-tag limits (≤ 20 chars, allowed characters, extra title rules from R2), and whether they are hard-coded in `prompt.py` or read from `etsy_rules.py`. ADR-0002 § Consequences makes `etsy_rules.py` the single authority, but WI-008 creates it in the same wave and WI-015 does not depend on WI-008. If R2 changes a limit, a hard-coded prompt drifts from the Checker | /ai-lab:plan (state the instruction and its source; add WI-008 to `depends_on` if the prompt imports the constants) |
| 2 | minor | S5 | The `inputs` link points to WI-001 § Shared types, which does not define the inputs record; its fields appear only in WI-001's Files list | /ai-lab:plan (link WI-001 § Files, or name the type) |

Invented decisions: whether the prompt states the tag length and character rules, and whether it takes them from `etsy_rules.py` or hard-codes them.

## Owner decision
Plan mode — approval at GATE-4.
