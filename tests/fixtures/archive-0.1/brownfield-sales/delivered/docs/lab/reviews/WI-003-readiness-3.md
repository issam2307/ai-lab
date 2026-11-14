---
id: WI-003-readiness-3
type: review
subject: WI-003
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0002@1.0, ADR-0003@1.0, brief@2.0, design@2.0, onboarding@1.0, quality@1.0, WI-003#baf49f95]
date: 2026-10-17
---

# readiness review — WI-003

## Verdict
CONCERNS — WI-003-readiness-2 findings 1–3 are fixed and the CR-001 figures check against code and fixture (B0FAKE0001 5 / 3856 / 876 / 0; B0FAKE0002 8 / 3791 / 2240 / −1; TOTAL `TOTAL\t\t13\t76.47\t\t-1\t31.16`; mixed `PLAN-W` split matches `fmt`); deliverable in one session, with three minor open points.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | WI-003 Context (`UnknownRows`) | Message content (type, file, line) recorded, format not; if WI-004 asserts the text, one item is reworked (carried from WI-003-readiness-2 #4, outside CR-001) | `/ai-lab:change-request` |
| 2 | minor | WI-003 AC-4 | Golden text is CLI stdout (trailing newline from `print`); `render(...)` has none; whether the literal keeps it is not stated (also WI-003-readiness-1 #2) | `/ai-lab:change-request` |
| 3 | minor | quality D16 | Verification 2 uses `git ls-files '*.pyc'` (deferred row on D16); quality D16 still prescribes the form that always lists the deleted files, so D16 evidence may be challenged at acceptance | `/ai-lab:change-request` (quality D16, triage the deferred row) |

Invented decisions: the exact `UnknownRows` message format (carried); whether the golden literal includes the trailing newline.

## Owner decision
Presented at the CR-001 gate.
