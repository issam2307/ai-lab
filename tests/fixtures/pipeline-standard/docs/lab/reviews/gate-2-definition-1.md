---
id: gate-2-definition-1
type: review
subject: GATE-2
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# GATE-2 — Definition

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| brief | 0.1 (becomes 1.0 on approval) | [brief](../02-definition/brief.md) |
| nfr | 0.1 (becomes 1.0 on approval) | [nfr](../02-definition/nfr.md) |
| risks | 0.1 (becomes 1.0 on approval) | [risks](../risks.md) |

## Decisions made in this phase
- **Goals:** G-01 review within the review target (30 min unless reset); G-02 no wrong historical fact published; G-03 one cover series; G-04 books earn money if the waitlist shows demand. 10 metrics (M-01–M-10), five of them tied to KC-01–KC-04.
- **Scope:** release 1 = per-episode pipeline, 14 requirements (R-001–R-013, R-018), 9 must and 5 should. Release 2 = books, 5 requirements (R-014–R-017, R-019), priority should, built only once C-06 is met (Q-022). Show notes hold only what the episode says, plus sources from `episodes.csv` (Q-019).
- **Volume 1** = about 12 back-catalogue episodes, built by the pipeline after KC-04 passes; the demand test is a free waitlist, no money taken (C-16, Q-031).
- **Supersedes (please confirm in your answer):**
  1. Q-008: the A5 paperback becomes 5.5 × 8.5 in, because KDP offers A5 only in Japan (C-14, Q-026).
  2. KC-01: its threshold follows the review target as reset under C-04; when it fires, only the show notes are cut (Q-030).
  3. The challenge's adopted "pre-sold, hand-laid-out Volume 1" becomes a free waitlist and a pipeline-built book (Q-031, Q-035).
- **New constraints:**
  - C-13: no fees for any asset; the BnF engravings are replaced by free-for-commercial-use references.
  - C-15: the M-09 target is set after 2 held-out episodes.
  - C-17: manual store setup, plus your own legal checks before the first listing.
- **NFRs:** 35 rows, every profile checklist line covered or justified as not applicable. Every platform term and law is cited from its official page, including KDP, Shopify, the CNIL, Légifrance, the BnF, Apple and the AI Act. Run time ≤ 1 h per episode, fully offline, local backup to a second drive. Operating cost ≈ €0.92 a month of electricity; €0 in APIs or fees.

## Open questions
<!-- optional -->
- Q-024: path of `episodes.csv` and how sources are separated in a cell — not blocking (checked at first run).
- Q-032: podcast host — not blocking (given at first run).
- Q-009, Q-014, Q-005, Q-015: carried from discovery — block release 2 only (C-06, C-12) or nothing.

## Risks to accept
<!-- optional -->
- RISK-012 — the single PC is the only place the pipeline can run; fallback is the manual process. Already accepted by you on 2026-10-17. All 23 other risks are mitigate or avoid. Top three: RISK-002 (review can't fit the target), RISK-003 (invented facts in show notes), RISK-001 (no demand for the book).

## Check and review results
lab_check: 0 errors, 0 warnings · open-gate: 0 errors · gap-auditor pass 1 [definition-audit-1](definition-audit-1.md): FAIL (2 blockers, 9 majors) → all fixed (Q-030–Q-034) · pass 2 [definition-audit-2](definition-audit-2.md): FAIL (1 blocker, 4 majors, 9 minors) → all fixed on your "fix now" (Q-035); no third pass, as the gate procedure allows.

## Owner decision
Approved, 2026-10-17. Owner's words: "Approve (Recommended) - all three Supersedes lines confirmed." · brief@1.0, nfr@1.0, risks@1.0 · the Supersedes lines for Q-008, KC-01 and the challenge's Volume 1 are confirmed · next phase 3-design.
