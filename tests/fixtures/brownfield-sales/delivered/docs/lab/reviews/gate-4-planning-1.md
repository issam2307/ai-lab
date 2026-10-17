---
id: gate-4-planning-1
type: review
subject: GATE-4
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# GATE-4 — Planning

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Size | Readiness | Flags | Link |
|---|---|---|---|---|---|
| quality (DoR + DoD) | 0.1 (→ 1.0) | — | — | — | [quality](../04-plan/quality.md) |
| backlog | 0.1 (→ 1.0) | 5.0 h | — | — | [backlog](../04-plan/backlog.md) |
| WI-001 `Sale` currency/royalty, rates file, EUR conversion | 0.2 (→ 1.0) | M · 1.5 h | PASS ([pass 2](WI-001-readiness-2.md)) | wide-footprint — approved alone | [WI-001](../04-plan/items/WI-001-sale-currency-rates-conversion.md) |
| WI-002 KDP importer | 0.1 (→ 1.0) | S · 1.0 h | PASS ([record](WI-002-readiness-1.md)) | — | [WI-002](../04-plan/items/WI-002-kdp-importer.md) |
| WI-003 KDP in the summary, royalty column, golden test | 0.1 (→ 1.0) | M · 1.5 h | PASS ([record](WI-003-readiness-1.md)) | wide-footprint — approved alone | [WI-003](../04-plan/items/WI-003-kdp-in-summary.md) |
| WI-004 CLI wiring, failures on stderr, Q-007 = fail | 0.1 (→ 1.0) | M · 1.0 h | PASS ([record](WI-004-readiness-1.md)) | — | [WI-004](../04-plan/items/WI-004-cli-wiring.md) |

Delivery order: WI-001 → WI-002 → WI-003 → WI-004 (one per wave). First item: WI-001.

## Decisions made in this phase
- Q-006 — channel `kdp`; products keyed by `ASIN/ISBN` (paperback and ebook separate).
- Q-007 — unknown KDP row type in the month fails the run (stderr names type, file, line; exit 1; empty stdout).
- Q-012 — owner has 5 h or more; plan totals 5.0 h (C-07 fits). Q-013 — items written as outlined.
- Q-014 — no `money` flag on WI-001.
- WI-001 CONCERNS not accepted → revised (line numbering of `rates.csv` errors, encoding/whitespace, git checks vs `v0.3.0`) → PASS on pass 2.
- DoR additions R1/R2: grouping and unknown-row items start only after Q-006/Q-007 (met).
- DoD additions: profile lines adapted to a read-only local CLI (D5–D12: reproducible run, reference totals 13 / 7647 / 3116, sample stdout, stdlib only, idempotent re-run, failure path → exit 1 + stderr); NFR-001 exact cents with half-up (D13); NFR-002 tests incl. the 4 existing unchanged (D14); 0.3.0 byte-identical golden test (D15); no `.pyc` committed (D16).
- No `Supersedes:` line: no approved decision is changed.

## Coverage
R-001 … R-007 each delivered by ≥ 1 item; nothing deferred.

## Open questions
<!-- optional -->
- None blocking. Logged in [deferred](../deferred.md): approved brief/onboarding/design still show Q-006/Q-007 as open, and the design's Decisions table labels the ADRs "draft".

## Risks to accept
<!-- optional -->
- Accepted CONCERNS: none (all items PASS).
- Minor readiness findings left as is (PASS items): WI-001 short `rates.csv` row untested; WI-002/WI-003/WI-004 `git diff` checks against the working tree; WI-003 expected TSV without explicit tabs and trailing-newline form unstated; WI-004 out-of-month unknown-row case without exact stdout.

## Check and review results
lab_check: errors 0, warnings 0 · `open-gate GATE-4`: 0 errors · readiness-reviewer: 4 PASS (WI-001 after one revise pass) · no other reviewer at Lite.

## Owner decision
2026-10-17 — approved: "1. Approve." quality@1.0, backlog@1.0, WI-002@1.0, WI-004@1.0. Risk-flagged items approved alone: WI-001@1.0 ("2. Approve WI-001."), WI-003@1.0 ("3. Approve WI-003."). Phase → 5-enablement.
