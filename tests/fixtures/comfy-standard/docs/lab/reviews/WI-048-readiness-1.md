---
id: WI-048-readiness-1
type: review
subject: WI-048
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [backlog@0.1, brief@1.0, design@1.0, quality@0.1, WI-048#1d00046a]
date: 2026-10-17
---

# readiness review — WI-048

## Verdict
FAIL — the owner can only check the alias list after the export is deleted, and the context median has no defined window.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, AC-4, risk (personal-data) | AC-4 prints distinct names "for the owner to check aliases" and deletes the export in the same run; a needed merge requires recomputing from an export that is gone. The executor must choose the flow. | `/ai-lab:plan`: e.g. a `--names` mode that writes and deletes nothing, run before the real run |
| 2 | major | S5 | `context_median` ("same 8 weeks as the AI test") has no window definition and cannot exist at the C-02 baseline run (before any AI listing); no value at baseline, no AC. | `/ai-lab:plan` (or `/ai-lab:design`) |
| 3 | major | AC-2, S5 | Every run writes a `comparator.csv` row; brief line 70 says KC-05 uses the C-02 baseline comparator, but neither the item nor AC-2 says or tests it. | `/ai-lab:plan`: state it; two-row fixture |
| 4 | major | AC-1, pitfall | No behaviour for a missing or differently spelled header among the five; fixtures use the design's spelling (`Canceled at`), so a silent "no cancellations" default passes tests and fails only on the real export, which is then deleted. | `/ai-lab:plan`: refuse on a missing column; AC case |
| 5 | minor | S5 | Column format of `listing-aliases.csv` not given. | `/ai-lab:plan` |

Invented decisions: name check before or after deletion; `context_median` window and baseline value; which comparator row KC-05 uses; missing-header behaviour; alias file format.

## Owner decision
—
