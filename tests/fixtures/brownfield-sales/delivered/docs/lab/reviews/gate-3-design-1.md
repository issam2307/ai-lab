---
id: gate-3-design-1
type: review
subject: GATE-3
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# GATE-3 — Design

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| design | 0.1 (→ 1.0) | [design](../03-design/design.md) |
| ADR-0001 rates file | 0.1 (→ 1.0) | [ADR-0001](../decisions/ADR-0001-rates-file.md) |
| ADR-0002 currency and royalty conversion | 0.1 (→ 1.0) | [ADR-0002](../decisions/ADR-0002-currency-royalty-conversion.md) |
| ADR-0003 unknown KDP rows | 0.1 (→ 1.0) | [ADR-0003](../decisions/ADR-0003-unknown-kdp-rows.md) |

Approving an ADR means its decision is accepted.

## Decisions made in this phase
- Shape: new `importers/kdp.py` (native currency + royalty on `Sale`), new `rates.py` `convert` step after the month filter, `render` appends `royalty (not in revenue)` only when the month has KDP sales; Etsy/Shopify-only months print byte-identical 0.3.0 output (golden test) — [design](../03-design/design.md#overview).
- Rates file `rates.csv` in the export folder, skipped by `load` by exact name, optional unless a non-EUR sale is in the month — ADR-0001, owner Q-009.
- Rate direction `units_per_eur` (as the ECB publishes; the tool divides) — ADR-0001, owner Q-010.
- `Sale` gains defaulted `currency` and `royalty`; per-sale `ROUND_HALF_UP` to whole cents, independent of Q-006 grouping — ADR-0002, owner Q-011.
- Unknown KDP rows travel as `Excluded`; `load` raises if no collector is passed; the Q-007 policy is a few lines in the CLI — ADR-0003, owner Q-011.
- Verification: M-01/NFR-001 hand-computed for the sample at test rates USD 1.25, GBP 0.80 → 13 units, revenue 7647 cents, royalty 3116 cents (re-checked against `samples/kdp-royalties-2026-09.csv`).
- No `Supersedes:` line: no approved decision is changed.

## Open questions
<!-- optional -->
- Q-006 — KDP grouping (`channel_of` / `product_key` seams) — blocking: no (owner, at `/ai-lab:plan`).
- Q-007 — unknown KDP row types: fail or report outside totals — blocking: no (owner, at `/ai-lab:plan`; ADR-0003 supports both).

## Risks to accept
<!-- optional -->
- None new. Residual noted in ADR-0001: a rates file saved under another name is skipped silently, but with USD/GBP sales the run still fails through R-006, so totals are never silently wrong. RISK-002 is mitigated by ADR-0001; RISK-003 and RISK-005 remain as in the [brief](../02-definition/brief.md#risks).

## Check and review results
lab_check: errors 0, warnings 0 · `open-gate GATE-3`: 0 errors · reviewers: none at GATE-3 (Lite).

## Owner decision
2026-10-17 — approved: "1. Approve." design@1.0, ADR-0001@1.0, ADR-0002@1.0, ADR-0003@1.0 approved; phase → 4-planning.
