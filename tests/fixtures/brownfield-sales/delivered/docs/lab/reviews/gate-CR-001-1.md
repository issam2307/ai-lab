---
id: gate-CR-001-1
type: review
subject: CR-001
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---
<!-- budget: 50 -->

# CR-001 — Count refunded KDP units as negative units

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| CR-001 | 0.1 → 1.0 | [CR-001](../changes/CR-001-kdp-refunds-negative-units.md) |
| brief | 2.0 | [brief](../02-definition/brief.md) — R-002, M-01 |
| design | 2.0 | [design](../03-design/design.md) — § Sale, § KDP importer, § Convert, § Summarize and render, § Verification strategy |
| backlog | 2.0 | [backlog](../04-plan/backlog.md) — WI-005 in wave 3, coverage R-002, 6.25 h |
| WI-005 (new, `wide-footprint`) | 1.0 | [WI-005](../04-plan/items/WI-005-kdp-refunded-units.md) |
| WI-003 (`wide-footprint`) | 2.0 | [WI-003](../04-plan/items/WI-003-kdp-in-summary.md) |

## Decisions made in this phase
- Refunded KDP units shown as negative integers in their own `refunded units` column, before `royalty (not in revenue)`; units and TOTAL stay net — Q-019.
- Revenue unchanged: offer price × net units; refunds never change revenue or royalty — Q-020.
- Backlog 5.0 h → 6.25 h, past the 5 h of Q-012 (C-07), accepted — Q-021.
- `Sale.refunded: int = 0` (≤ 0, never converted); KDP `REQUIRED` gains `Units Refunded`.
- WI-002 stays accepted; its rework is the new WI-005. WI-004 unchanged (stale; re-checked just in time).
- Etsy/Shopify-only months keep the 0.3.0 output byte for byte (WI-003 AC-4).

## Open questions
- None blocking.

## Risks to accept
- None new. Minor readiness concerns on WI-003 (outside CR-001): `UnknownRows` message format not fixed; golden-text trailing newline not stated; quality D16 still uses the `.pyc` form that always lists deleted files (deferred row) — candidates for a later change request.

## Check and review results
lab_check: 0 errors, 2 warnings (`stale-readiness` WI-004 — expected, JIT re-review; `reopened` backlog — cleared by this gate) · readiness: [WI-005-readiness-2](WI-005-readiness-2.md) PASS · [WI-003-readiness-3](WI-003-readiness-3.md) CONCERNS (3 minor; findings 1–3 of [WI-003-readiness-2](WI-003-readiness-2.md) fixed) · gap-auditor: not required at Lite.

## Owner decision
Approved, 2026-10-17. WI-005: "1. Approve WI-005." · WI-003 2.0: "2. Approve WI-003 2.0." · CR-001, brief 2.0, design 2.0, backlog 2.0: "3. Approve CR-001."
