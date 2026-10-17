---
id: WI-012-readiness-1
type: review
subject: WI-012
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-012

## Verdict
CONCERNS — the item reuses `writer.py` printing and `clipboard.py` parsing but lists only `cli.py`. It also inherits the "newest draft" gap from WI-011.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | minor | S3 | `drafter/writer.py` and `drafter/clipboard.py` probably need changes but are not in `files` | /ai-lab:plan |
| 2 | minor | S5 | Whether `show` loads the config is not stated | /ai-lab:plan |
| 3 | minor | S5 | Inherits WI-011 findings 1–2 | resolved with WI-011 |

## Owner decision
Plan mode — approval at GATE-4.
