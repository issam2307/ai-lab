---
id: WI-049-readiness-1
type: review
subject: WI-049
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0003@1.0, backlog@0.1, design@1.0, nfr@1.0, quality@0.1, WI-049#6eead538]
date: 2026-10-17
---

# readiness review — WI-049

## Verdict
FAIL — the drill machine is undecided: Q-056 rules out both options the item and its Rollback assume, and Q-059 is open.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, risk (irreversible, wide-footprint) | Q-056: one PC, no spare SSD, a second Windows account — neither of the item's options. On a second account, Python 3.10, Git and the driver are already system-wide, so "no download" proves nothing; the design's machine-wide paths (`C:\wclab\data`, `C:\wclab\ComfyUI_portable`, `C:\wclab\sd-scripts`) would be restored over the live install; other paths change the env lock and trip `doctor`'s path check. | Owner answers Q-059; a second account needs `/ai-lab:change-request` on NFR-020's "clean Windows 11 install"; then `/ai-lab:plan` |
| 2 | blocker | risk (Rollback) | Rollback covers only the spare-drive and reset cases, both ruled out. | `/ai-lab:plan`, after Q-059 |
| 3 | minor | AC-2 | One `ipconfig` snapshot does not show the PC stayed offline for the whole drill. | `/ai-lab:plan`: snapshots at start and end, adapter disabled |

Invented decisions: drill machine and install paths (Q-059); rollback for that option.

## Owner decision
—
