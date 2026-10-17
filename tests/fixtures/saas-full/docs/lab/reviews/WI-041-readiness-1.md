---
id: WI-041-readiness-1
type: review
subject: WI-041
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0007@1.0, ADR-0012@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-041#b419aed6]
date: 2026-10-17
---

# readiness review — WI-041

## Verdict
CONCERNS — deliverable, but the exported value formats, which go back to the brokerage, are not specified.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 / AC-1 | Values of `statut`, `statut e-mail`, `état`, `motif de retrait`: raw codes or French labels (D18; item-state labels exist only in the frontend); meaning of `lot` unstated; AC-1 cannot catch a wrong choice. [no Q] | /ai-lab:plan |
| 2 | minor | AC-2 | Missing `--request` not among the refusals, though ADR-0012 makes it part of the command. [no Q] | /ai-lab:plan |
| 3 | minor | S3 | Streamed upload of unknown length depends on WI-008's `ObjectStorage` supporting streaming or multipart put; else the adapter file is outside files; `<run-id>` format unstated. [no Q] | /ai-lab:plan |
| 4 | minor | S4 | Depends on WI-037 only for `CliRunner`, and WI-037 waits on Q-118 and C-12 (due 2026-10-30); if C-12 slips, move the CLI runner into its own item (WI-045 reuses it). [Q-118] | /ai-lab:plan |

Invented decisions: CSV value formats for enum columns; meaning of `lot`; `run-id` format.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
