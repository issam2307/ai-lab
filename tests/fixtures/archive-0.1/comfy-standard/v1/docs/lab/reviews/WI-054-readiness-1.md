---
id: WI-054-readiness-1
type: review
subject: WI-054
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0004@1.0, ADR-0007@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-054#c673fe9a]
date: 2026-10-17
---

# readiness review — WI-054

## Verdict
FAIL — AC-4 asks for masters at the Q-040 size, which Q-054 moved to a later change request, and the approved design has no way to export a `publisher-set` record.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | AC-4 / S5 | Q-054: WI-054 builds only `--size` and the delivery check, but AC-4 still exports at the Q-040 size and runs the check on the real set; the `[NEEDS CLARIFICATION]` at line 29 is answered by Q-054 but not updated. | `/ai-lab:plan`: drop the Q-040 export from AC-4 (or use a fixture set); replace the marker with Q-054 |
| 2 | blocker | S5 / AC-1 | Export step (1) requires a W2b output with `fallback_check`; a W3 `publisher-set` record has none (848 × 1200 chain). The AC-1 fixture forces the executor to invent publisher-record preconditions — the design gap Q-054 sends to a change request. | `/ai-lab:change-request` (Q-054); meanwhile `/ai-lab:plan` limits AC-1 to argument handling and the step-3 size check |
| 3 | major | S5 | Behaviour when the source pixels are not W × H is unstated (export changes no pixels, resizing is ruled out); `--size` on a `shop` record unstated. | `/ai-lab:plan`: "refuse with `Recovery:` when decoded size ≠ W×H; `--size` on shop records refused" |
| 4 | major | S5 | How `delivery-check` tells Publisher A (disclosure + approval) from Publisher B is undecided: hard-coded name, folder name or config key. | `/ai-lab:plan` |
| 5 | major | S3 | `delivery-check` is a new command; the shared convention is one command table in `cli.py` (WI-032), which is not in `files` → 5 files against `max_files` 4. | `/ai-lab:plan`: add `cli.py`, or split RUNBOOK/tests |
| 6 | major | AC-2 | "Publisher B needs only KC-01 + trace": "trace" undefined; publisher master file name undefined (`_A3` suffix does not fit); record field names for the two `--retouched` hashes and the `disclosure` value format undefined. | `/ai-lab:plan` |
| 7 | minor | AC-4 | "`publisher.csv` gets the set row on sending" depends on the owner sending, which Out of scope excludes; AC cannot close inside the item. | `/ai-lab:plan` |
| 8 | minor | DoR | With the Q-040 export removed, R5 may no longer apply; `depends_on` lacks WI-058 when triggered (only the backlog note says so). | `/ai-lab:plan` |

Invented decisions: preconditions for exporting a `publisher-set` record; size-mismatch behaviour; Publisher A identification; meaning of "trace"; publisher master file name; retouched-hash field names; disclosure reference format.

## Owner decision
—
