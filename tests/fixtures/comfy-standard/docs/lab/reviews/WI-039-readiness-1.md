---
id: WI-039-readiness-1
type: review
subject: WI-039
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0001@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-039#c4a9f8f6]
date: 2026-10-17
---

# readiness review — WI-039

## Verdict
FAIL — no author for the prompts and no exclusion of held-out prompts, and the AC-2 proof relies on the faulty per-segment OOM scan.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | Who writes `timing-20.csv` and `first-batch.csv`, and how many rows, is unstated; AC-3 needs ≥ 3 designs and these prompts are the owner's products. Nothing forbids `heldout_prompts.csv` rows; tuning W1 on them spoils KC-02 (design § evaluation). | `/ai-lab:plan` |
| 2 | blocker | AC-2 | Proof is "record refusal count 0", relying on the per-segment scan that misattributes lines in a 20-item queue (WI-038 #1). | `/ai-lab:plan`: scan the whole log first post → last completion (`findstr /i` both strings); upstream `/ai-lab:change-request` |
| 3 | major | AC-2 / NFR-009 | No memory evidence; Windows NVIDIA drivers can spill into shared memory ("CUDA – Sysmem Fallback Policy"), so "no OOM line" ≠ "within 12 GB". | `/ai-lab:plan` (record dedicated + shared peak); pinning the policy in the env lock → `/ai-lab:change-request` |
| 4 | minor | AC-2 | Whether the cold-start first item (SDXL load) counts against ≤ 60 s is undecided; can flip the result. | `/ai-lab:plan` |
| 5 | minor | S5 | "Trigger word stored in the TA-01 manifest" requires reading WI-034 for the `trigger` field; WI-037's node titles carry weight here — approve together. | `/ai-lab:plan` |

Invented decisions: prompt author, row count and use of held-out prompts; cold start in the ≤ 60 s check.

## Owner decision
—
