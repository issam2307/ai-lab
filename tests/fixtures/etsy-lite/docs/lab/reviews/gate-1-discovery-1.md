---
id: gate-1-discovery-1
type: review
subject: GATE-1
kind: gate
verdict: approved-with-changes
reviewer: owner
date: 2026-10-16
---

# GATE-1 — Discovery (go / no-go)

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| discovery | 0.1 | [discovery](../01-discovery/discovery.md) |

## Decisions made in this phase
- **The problem is confirmed.** It takes about 45 minutes per listing at about 10 listings a month, roughly 7.5 hours a month (Q-004). Titles and tags are the slowest part, then the description (Q-006).
- **The target is 10 minutes or less per listing**, review and pasting included (Q-009).
- **The tool's input** is the existing product folder: PDF(s), 5–8 mockups and `notes.txt` (Q-005).
- **Keywords** are suggested by AI from `notes.txt` and the best past tags, and the owner edits them (Q-010).
- **Shop style** comes from a local style file filled once, with no Etsy API (Q-011).
- **Scope** is title, tags and description only. Mockup ordering stays manual (Q-015).
- **Budget and time:** up to €20 a month to run (Q-008), and about two weekends to build (Q-012).
- **If Etsy requires disclosure**, the owner discloses and continues. The owner stops only if Etsy restricts or penalises AI-written text (Q-014).
- **Challenger verdict: go-with-conditions.** The owner chose "test it first" on A-003, A-008, A-004 and A-007, and accepted the cost risk (A-005).
- **All five kill criteria are kept:** KC-01 (Claude Project test), KC-02 (timing the manual steps), KC-03 (Etsy policy), KC-04 (tag quality), KC-05 (final time check).

## Proposed conditions (if "Go with conditions")
1. Run KC-01, the Claude Project test on the next 2 listings, by 2026-10-23. If both take 10 minutes or less, don't build.
2. Run KC-02, timing the next listing by sub-step, and restate the 10-minute target for the steps the tool touches.
3. Settle Q-016 / KC-03, Etsy's official policy on AI-written listing text, before the build starts.

## Open questions
<!-- optional -->
- **Q-016:** what Etsy's official rules say about AI-written listing text. It doesn't block GATE-1, but it blocks the build (KC-03).

## Risks to accept
<!-- optional -->
Lite keeps risks in the brief, so `/ai-lab:define` carries these forward:
- **AI running cost under €20 a month** is unmeasured and accepted; it will be measured on the first 3 runs (A-005).
- **A short `notes.txt` may be too thin** to draft from (A-002). This is tested together with KC-01.
- **No "why now"**: the cost is a steady annoyance, not a deadline.

## Check and review results
- **`lab_check`:** 0 errors and 0 warnings.
- **idea-challenger:** go-with-conditions. The report is in the [Challenge section](../01-discovery/discovery.md#challenge).

## Owner decision
Go with conditions, 2026-10-16: "Agreed — I run the tests first." The three proposed conditions are recorded in [Go / no-go](../01-discovery/discovery.md#go--no-go). discovery → approved 1.0.
