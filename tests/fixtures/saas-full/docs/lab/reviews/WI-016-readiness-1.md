---
id: WI-016-readiness-1
type: review
subject: WI-016
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-016#5619a790]
date: 2026-10-17
---

# readiness review — WI-016

## Verdict
CONCERNS — endpoints and access rules are clear, but the executor would write the French labels for every action so far and decide how target and meta are displayed.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5, AC-4 | WI-007 to WI-015 name no action codes; their French labels are recorded nowhere (the "Late audit actions" row covers only WI-039 to WI-042); WI-017 and WI-018 add audited actions without listing `action-labels.ts`, WI-018 already at 8 files. [no Q] | /ai-lab:plan: backlog contract row with every code and label for WI-009 to WI-038, all written by WI-016 |
| 2 | major | AC-4, S5 | Display of `target` and `meta` undefined; UX-15 linked but no AC checks reason or dates appear. [no Q] | /ai-lab:plan: display rule plus an AC case with an Operator event carrying dates |
| 3 | minor | S5 | No actor label for a user whose email was wiped; Q-109 makes this real but does not define the label. [Q-109 partial] | /ai-lab:plan |

Invented decisions: French labels for every action code before WI-039; target and meta display; label for erased users; API field name for the "Operator event" flag.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
