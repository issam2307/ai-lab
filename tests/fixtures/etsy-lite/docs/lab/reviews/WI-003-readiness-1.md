---
id: WI-003-readiness-1
type: review
subject: WI-003
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-003

## Verdict
CONCERNS — the loader is well bounded. Two behaviors on real files are not stated: a missing style file, and an encoding other than UTF-8.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5, AC-2 | A missing style file and its encoding (BOM, cp1252) are not specified. Copy the notes.txt rule | /ai-lab:plan |
| 2 | minor | S5 | Whitespace on marker and heading lines, and a second template block, are not specified | /ai-lab:plan |

## Owner decision
Plan mode — approval at GATE-4.
