---
id: WI-001-readiness-3
type: review
subject: WI-001
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-001#906e6250]
date: 2026-10-17
---

# readiness review — WI-001

## Verdict
CONCERNS — confirming re-check after the owner's "fix now" decision. Pass-2 findings #2–#5 are fixed and consistent with WI-002, WI-006 and WI-015. R1 and R4 are still open, and AC-5 does not prove that `.PDF` is matched.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | DoR R1, R4 | Unchanged from pass 2: Q-027 "Not yet", Q-029 "Paths not known yet". The item cannot start, and AC-4 cannot run | owner runs the trial and names the folders; recorded in the backlog |
| 2 | minor | AC-5 | "`a.PDF` is read first" is not proven: the error names `b.pdf` whether `a.PDF` was read or silently skipped | add a folder holding only `a.PDF` and assert its text (or `pdf_pages` > 0) |
| 3 | minor | AC-5, S5 | With fpdf2 `set_encryption` and only an owner password, the user password is empty, so pypdf opens the file and the "unreadable" case fails for the wrong reason | state `set_encryption(owner_password=password, user_password=password)` |
| 4 | minor | DoD D9 | In quality.md the D9 pattern was written with the table escape `\|`. Copied literally, the search never matches. **Fixed after this review:** the commands moved to quality.md § D9 searches (quality.md is not item text, so this record stays current) | done |

Invented decisions: none.

## Owner decision
Plan mode — approval at GATE-4.
