---
id: WI-011-readiness-1
type: review
subject: WI-011
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [brief@1.0, design@1.0, quality@0.1]
date: 2026-10-17
---

# readiness review — WI-011

## Verdict
CONCERNS — "newest draft" is not defined well enough. Dry-run drafts made from fixture content are eligible, and plain name sorting picks the wrong file on a name clash.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5, AC-1 | The ordering for "newest" is not defined; a plain name sort mis-orders the `-2` suffix. Add a clash case | /ai-lab:plan |
| 2 | major | S5 | `-dryrun` drafts (fixture text) are eligible for copy. Exclude them through a Supersedes line, or record that they are included on purpose | /ai-lab:plan (Supersedes) |
| 3 | minor | AC-3 | The exit code on a clipboard failure is not stated (should be 1) | /ai-lab:plan |
| 4 | minor | S5 | The confirmation text for title and description, and trailing-newline handling, are not stated | /ai-lab:plan |
| 5 | minor | S5, DoR R2 | Whether Etsy splits a comma-separated tag paste depends on the R2 reading, which is not linked | /ai-lab:plan |
| 6 | minor | S5 | An invalid field argument should exit 1 (a usage error); this is not stated or tested | /ai-lab:plan |

## Owner decision
Plan mode — approval at GATE-4.
