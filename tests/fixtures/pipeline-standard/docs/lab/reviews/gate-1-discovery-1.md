---
id: gate-1-discovery-1
type: review
subject: GATE-1
kind: gate
verdict: go-with-conditions
reviewer: owner
date: 2026-10-17
---

# GATE-1 — Discovery (go / no-go)

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| discovery | 0.1 (becomes 1.0 on approval) | [discovery](../01-discovery/discovery.md) |
| challenge | 0.1 (becomes 1.0 on approval) | [challenge](../01-discovery/challenge.md) |

## Decisions made in this phase
- The first release is the **per-episode pipeline**: French transcript, ID3 chapters plus a pasteable chapter list, show notes, and an engraving-style cover. Target: working within 4 weeks at about 6 h a week (Q-006, Q-011). The owner reviews every transcript and set of show notes, with a target of 30 min or less (Q-004).
- **Quarterly PDF, EPUB and KDP A5 paperback** stay in scope but are **gated**. They are built only after the Volume 1 demand test reaches 20 sign-ups (KC-04, Q-017), the extracts audit is done (Q-009) and the KDP Select / free-transcript choice is made (Q-016). This is the owner accepting the challenger's verdict (C2).
- Booklet text = the reviewed weekly transcripts with fillers removed and no rewriting (Q-013).
- **Hard rule:** no paid API, no cloud, everything local. A failing output is dropped or cut back, never outsourced (Q-018). All tools count as already installed, and versions and hashes are recorded at first run (A-005).
- All 11 challenge findings were answered "test it first" (A1–A5, B1–B5, C1). Kill criteria **KC-01 to KC-04 are kept**.
- Proposed conditions if you choose "Go with conditions" (they become `C-nn` candidates for the brief):
  1. Before any build, the owner times one manual proofread of an existing transcript. If it takes more than 30 min, the review target is reset with the owner (A2).
  2. No cover work until the BnF reuse reply is recorded, or the references are replaced (A4).
  3. No quarterly-output build until KC-04 passes, the Q-009 extracts audit is done and the KDP Select / free-transcript choice is made (C2).
  4. KC-01 to KC-04 are binding on their check dates.

## Open questions
<!-- optional -->
- Q-005: downloads per episode, not tracked. Not blocking; it feeds the demand test.
- Q-009: copyrighted extracts in episodes. Blocks the first booklet only.
- Q-014: eBook and paperback price. Blocks the paperback margin check (RISK-010) only.
- Q-015: past Shopify sales to listeners. Not blocking; checked under A1.

## Risks to accept
<!-- optional -->
- None. No finding was accepted as a risk. RISK-001 to RISK-011 are seeded in [risks](../risks.md) as `mitigate` by the owner's chosen tests, and the register stays in draft until GATE-2.

## Check and review results
lab_check: 0 errors, 0 warnings · idea-challenger: **go-with-conditions** ([challenge](../01-discovery/challenge.md)) · no other reviewers at GATE-1 (Standard).

## Owner decision
Go with conditions, 2026-10-17. Owner's words: "1 (Go with conditions)." · discovery@1.0, challenge@1.0 · the four conditions are recorded in [discovery](../01-discovery/discovery.md#go--no-go) · next phase 2-definition.
