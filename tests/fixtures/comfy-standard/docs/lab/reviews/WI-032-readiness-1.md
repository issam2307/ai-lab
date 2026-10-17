---
id: WI-032-readiness-1
type: review
subject: WI-032
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, ADR-0004@1.0, ADR-0005@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-032#8b6ca5c2]
date: 2026-10-17
---

# readiness review — WI-032

## Verdict
CONCERNS — deliverable, but the register refusals need a RUNBOOK anchor in a file the item does not list, and the `cli.py` invocation is unrecorded.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S3 / AC-2 | Every AC-2 refusal needs a `Recovery:` anchor (enforced by the AC-3 anchor test); WI-031's RUNBOOK has only "Setup", "Data root", "Launch ComfyUI", and `pipeline/RUNBOOK.md` is not in `files`. | `/ai-lab:plan`: add RUNBOOK with a "License register" section |
| 2 | major | S5 | How `wclab.bat` starts `cli.py` (script or `-m wclab.cli`, `sys.path`) unrecorded; the portable's embedded Python likely runs isolated via `._pth`; `queue.py` and `secrets.py` shadow stdlib modules if `wclab/` is on `sys.path`. Every later item inherits this. | `/ai-lab:plan`: pick package-style invocation now |
| 3 | minor | S5 | Validation semantics open: mandatory fields for `code` rows; when `owner_ok` is required (NFR-017 > 12 months); ComfyUI core row `file` and whether `sha256_or_commit` is the `.7z` hash or release commit; `snapshot` path and date formats; where "Attachment A noted" goes. | `/ai-lab:plan` |
| 4 | minor | AC-3 | "Any command" exits without `local.toml`: unclear whether `test` and `register` (no `data_root` needed) are included. | `/ai-lab:plan` |

Invented decisions: CLI invocation and import path; `owner_ok` rule; core-row `file` and hash semantics; the refusal anchor's name.

## Owner decision
—
