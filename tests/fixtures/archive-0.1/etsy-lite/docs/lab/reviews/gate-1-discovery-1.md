---
id: gate-1-discovery-1
type: review
subject: GATE-1
kind: gate
verdict: go-with-conditions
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
- Problem: about 45 min per listing, at about 10 new products a month (Q-001). Most of the time goes on keywords, the title and the 13 tags (Q-003). Success means a review of **10 min or less** per listing (Q-005).
- v1 drafts **text only**: title, 13 tags and description. You keep ordering mockup images by hand (Q-006).
- Tag and keyword ideas come from notes.txt and past listings only, with no keyword data (Q-007). Running cost is capped at about **€20/month** (Q-008). The tool is a terminal tool on Windows with WSL (Q-009). The style reference is 3–5 of your best listings plus the description template (Q-010).
- **Building is conditional.** A no-build chat project with the style file runs first, on 3 real listings. 10 min is the only threshold, and the timer covers text review only. A miss above 10 min allows a build only if the main edit cause is on the script-fixable list written *before* the baseline ([Problem](../01-discovery/discovery.md#problem)).
- Tests to run before any build:
  - the tag pilot on 3 published products that are not in the style file;
  - one baseline listing drafted with the PDF attached, to compare against notes.txt alone (A-004);
  - you read Etsy's Creativity Standards and its AI policy (A-006);
  - a one-off timing of image ordering, to split the 45-min baseline.
- Kill criteria, all kept by you on 2026-10-16:
  - **KC-01** tag pilot: stop if fewer than 7 of 13 drafted tags are kept unchanged. Check by 2026-10-23.
  - **KC-02** build gate. Check by 2026-10-30.
  - **KC-03** tool value, only if built. Check by 2026-12-18.
  - **KC-04** running cost above €20 in any month.
- Challenger verdict, both passes: **go-with-conditions**. Its most likely outcome is that nothing gets built, either because the chat project is enough or because tags fail on both paths.

## Open questions
<!-- optional -->
- Q-012: have you tried Etsy's Writing Assistant? Not blocking; handled in /ai-lab:define.
- Q-013: target volume and "why now"? Not blocking; handled in /ai-lab:define.
- Q-014: should the tool accept a pasted keyword list if tags are weak? Not blocking; handled in /ai-lab:define, and only matters if KC-01 is borderline.

## Risks to accept
<!-- optional -->
- **Payback, accepted by you on 2026-10-16.** About 6 h/month saved against a build of unknown size. You accepted this because KC-02 decides whether anything gets built. Lite has no risk register, so /ai-lab:define carries this into the brief.
- **Low-confidence assumptions still open:**
  - A-002: tags without keyword data. Tested by KC-01.
  - A-006: Etsy's AI rules. You check them before the baseline.
  - A-009: a miss is script-fixable. Tested by KC-02.

## Check and review results
lab_check: errors 0, warnings 0 · reviewers: ai-lab:idea-challenger, two passes, both **go-with-conditions**. Its report is the [Challenge](../01-discovery/discovery.md#challenge) section of discovery.md.

## Owner decision
Go with conditions on 2026-10-16. In the owner's words: "Agreed — I run the tests first." The four conditions are recorded in [Go / no-go](../01-discovery/discovery.md#go--no-go). Discovery is approved at version 1.0 and the project moves to the definition phase.
