---
id: gate-2-definition-1
type: review
subject: GATE-2
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-16
---

# GATE-2 — Definition

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| brief | 0.1 | [brief](../02-definition/brief.md) |

## Decisions made in this phase
- **GATE-1 conditions are met.** KC-01: a saved Claude Project took 19 and 23 min, so the build goes ahead (Q-017). KC-02: the non-text steps take 7 min, so the target for the text steps is now ≤ 3 min (Q-018, M-02). KC-03: Etsy disclosure covers AI-made *items*, not listing text, so the criterion is not triggered (Q-016, Q-020, NFR-001).
- **KC-04 passed in the pre-test**: 8 of 13 AI tags matched Etsy autocomplete on 3 listings, so tags stay "must" (Q-019, R-004).
- **Goals**: G-01, a listing in ≤ 10 min end to end; G-02, no drop in quality (voice and tags).
- **Requirements**: 6 must (R-001 to R-006), 2 should (R-007, R-008), 1 could (R-009); the cut was confirmed (Q-023). The AI-disclosure line was dropped because all products are the owner's own Canva designs (Q-021).
- **Quality bar**: Etsy terms re-checked at release (NFR-001), ≤ €20 a month (NFR-002), a draft in ≤ 60 s (NFR-003, Q-022), API key kept out of git (NFR-004), clean failure (NFR-005).

## Open questions
<!-- optional -->
- None blocking. All of Q-016 to Q-023 are answered.

## Risks to accept
<!-- optional -->
- RISK-005: running cost above €20 a month; already accepted at GATE-1, measured on the first 3 runs.
- RISK-006: no "why now", so the build may stall; already accepted at GATE-1.
- Top open risk (mitigated, not accepted): RISK-001, the 3-minute text budget may be out of reach; KC-05 stops the project if so.

## Check and review results
`lab_check`: 0 errors, 1 warning. The brief is 90 lines against a 70-line budget; it keeps the full answer log and source links. Reviewers: none at Lite for definition (`tiers.json`).

## Owner decision
Approved, 2026-10-16: "Good brief." brief → approved 1.0.
Design phase skipped (Lite, skippable): "It is one small script, no design doc needed." GATE-3 logged as `skipped`; next is `/ai-lab:plan`.
