---
id: WI-001-readiness-2
type: review
subject: WI-001
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-001#4b5aadd1]
date: 2026-10-17
---

# readiness review — WI-001

## Verdict
CONCERNS — the pass-1 text findings #1 and #3–#6 are fixed. Two owner preconditions (R1, R4) are still open, and the reader's result is not defined in one place.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | DoR R1, R4 | Neither precondition is met yet: Q-027 says the C-10 trial is "Not yet" and Q-029 says the paths are "not known yet". AC-4 cannot run, and a trial result of 9 min or less stops the build | owner runs the trial and names the paths; /ai-lab:plan records Q-027 and Q-029 |
| 2 | minor | S5 | The reader's result has no named type. Here it is five values, WI-002 says `inputs.py` "returns `Facts`", and WI-006 consumes it as `inputs`. The executor picks the shape, and WI-002 may have to rework it | /ai-lab:plan: one result dataclass (notes text, PDF text sent, `pdf_pages`, pages sent, notices) in Shared types; WI-002 adds `facts` to it |
| 3 | minor | S5, AC-2 | The page join (separator) is not stated, nor whether the separator counts toward the cap. That changes n and the measured A-010 character counts | /ai-lab:plan |
| 4 | minor | S5 | No behavior is stated for a PDF that pypdf cannot open (corrupt or encrypted): stop naming the file, or skip it with a notice. Without one, the user gets a raw traceback (NFR-005) | /ai-lab:plan |
| 5 | minor | S5 | notes.txt is matched case-insensitively, but the `*.pdf` match and the name-order sort key are not. A `.PDF` file would be skipped silently | /ai-lab:plan |

Invented decisions: the page separator and how it counts toward the cap; what happens with a corrupt or encrypted PDF; the case of the PDF extension match and the sort key; the name and shape of the reader's result.

## Owner decision
Plan mode — approval at GATE-4.
