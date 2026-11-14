---
id: WI-045-readiness-1
type: review
subject: WI-045
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [backlog@0.1, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-045#1920ba9b]
date: 2026-10-17
---

# readiness review — WI-045

## Verdict
CONCERNS — deliverable, but re-run behaviour and the meaning of the owner's label "yes" at AC-3 are open and could distort the shop-test log and the NFR-003 evidence.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | Re-running `listing-check` on a passed design undecided (the RUNBOOK requires a run before publishing, after WI-047, weeks after AC-3): append a second `shop-test.csv` row or update? Duplicates distort the 15-listing KC-05 count (WI-048). Crash between record write and CSV append unhandled. | `/ai-lab:plan` |
| 2 | major | AC-3 | The owner's "yes" is NFR-003 evidence, but no live listing may exist before WI-047; state that AC-3 is answered against an unpublished Shopify draft with the C-11 text, or `label_confirmed` is re-confirmed at publish. | `/ai-lab:plan` |
| 3 | minor | S5 | `comments.csv` header names and the `run_record` value format in `shop-test.csv` not given. | `/ai-lab:plan` |
| 4 | minor | S5 | Run spec says "Pillow for the re-hash" but design § master export re-hashes file bytes against `master.sha256`. | `/ai-lab:plan` |

Invented decisions: `shop-test.csv` re-run behaviour (append or update); `comments.csv` column names.

## Owner decision
—
