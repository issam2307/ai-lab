---
id: gate-0-intake-1
type: review
subject: GATE-0
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# GATE-0 — Intake (brownfield onboarding)

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| intake | 0.1 (→ 1.0) | [intake](../00-intake/intake.md) |
| onboarding | 0.1 (→ 1.0) | [onboarding](../00-intake/onboarding.md) |
| brief (baseline) | 0.1 (→ 1.0) | [brief](../02-definition/brief.md) |

Not in this gate: [conventions](../05-enablement/conventions.md) stays `draft` until GATE-5.

## Decisions made in this phase
- Target area: KDP sales in the monthly summary — importer, summary/render, `Sale` model, money, tests ([onboarding](../00-intake/onboarding.md#target-areas)).
- Verified commands (2026-10-17): install none (stdlib only); `python3 -m unittest discover -s tests` → 4 tests OK; `python3 -m salesbook summary --month 2026-09 tests/data` → works; same on `samples/` → KDP file skipped silently, `TOTAL 0 0.00`.
- Confirmed intent: own monthly overview, gross revenue before fees, EUR, Etsy/Shopify in EUR — Q-001. Tier stays Lite (no buyer data stored or printed).
- KDP rules: rates file, one rate per currency per month, missing rate fails the run — Q-002; gross in revenue, royalty in its own labelled column, never mixed — Q-003; net units — Q-004; single CSV — Q-005.
- Effort budget: a couple of evenings, design kept short — C-07 (Q-008).
- Entry point: **design, then planning** — Q-008. Skipped: GATE-1 discovery (the product exists and the owner uses it), GATE-2 definition (the change is clear and the baseline brief covers it). Kept: GATE-3 design, short, for the shared-structure choices (`Sale` currency/royalty, rates file format and location, royalty column).
- Five out-of-scope findings logged in [deferred](../deferred.md).

## Open questions
<!-- optional -->
- Q-006 — KDP grouping (one column or per marketplace; product key; paperback vs ebook) — blocking: no (settled at planning).
- Q-007 — handling of unknown KDP row types (fail or report outside totals) — blocking: no (settled at planning; R-007 forbids silent handling meanwhile).

## Risks to accept
<!-- optional -->
- None asked. RISK-001…RISK-005 in the [brief](../02-definition/brief.md#risks) all carry mitigations, not acceptance.

## Check and review results
lab_check: errors 0, warnings 0 · `open-gate GATE-0`: 0 errors · reviewers: none at GATE-0 (Lite).

## Owner decision
2026-10-17 — approved: "GATE-0: 1 — Approve." intake@1.0, onboarding@1.0, brief@1.0 approved; GATE-1 and GATE-2 recorded as skipped; phase → 3-design.
