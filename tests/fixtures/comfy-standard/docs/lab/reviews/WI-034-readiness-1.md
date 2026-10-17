---
id: WI-034-readiness-1
type: review
subject: WI-034
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-034#560e9cca]
date: 2026-10-17
---

# readiness review — WI-034

## Verdict
CONCERNS — commands well specified, but the rights-note source is undefined (one AC-2 refusal ambiguous) and owner-authored inputs sit on the session's critical path.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 / AC-2 | "A missing rights note" cannot happen if the note is a constant written by the code; its source (per-scan file, `init-scans` column, or validation of the manifest object before rename) must be decided for the refusal to mean anything. | `/ai-lab:plan` |
| 2 | major | S5 | `--subset <file>` has no format; WI-035 defines `subset.txt` as reason on line 1 then names, while this command takes `--reason` separately — interfaces do not match. | `/ai-lab:plan` |
| 3 | minor | S5 | Unrecorded: `scans.sha256` format; whether `--init-scans` sets `attrib +R`; whether captions with different first words (trigger) are refused; whether the `--lora` rewrite uses temp + rename (D13). | `/ai-lab:plan` |
| 4 | minor | S1 | AC-1 and AC-4 need the owner's 42 scans, 42 captions and trigger word ready before the session; state as a precondition. | `/ai-lab:plan` |

Invented decisions: rights-note source; subset file format; `scans.sha256` format; trigger-consistency rule.

## Owner decision
—
