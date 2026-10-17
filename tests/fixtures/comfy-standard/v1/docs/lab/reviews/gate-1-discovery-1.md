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
| discovery | 0.1 | [01-discovery/discovery.md](../01-discovery/discovery.md) |
| challenge | 0.1 | [01-discovery/challenge.md](../01-discovery/challenge.md) |

## Decisions made in this phase
- Training data = the owner's 42 scanned paintings only; Pinterest images excluded — Q-009.
- Print target A3, 300 DPI (3508 × 4961 px); publishers get 300 DPI TIFF/PNG, sRGB — Q-010.
- Budget ≤ €30 per cloud training run, ≤ €50/month; ~6 h/week; working pipeline within 6 weeks — Q-011, Q-012.
- Shop listings say "AI-assisted, generated from my original watercolors" — Q-013.
- Exact re-generation is a hard requirement, proved early — Q-018, challenge finding (11), KC-07.
- Scope order: **shop-only test first**; character consistency and publisher work only after the contracts are cleared in writing — challenge Alternatives.
- Base models: only those whose license explicitly allows commercial use of locally generated outputs, recorded before first use — challenge finding (8).
- Kill criteria KC-01 … KC-07 kept by the owner (KC-02 in the owner's own wording: 3 training attempts, 6 of 10) — [challenge](../01-discovery/challenge.md#kill-criteria).
- Owner chose to continue past the Standard question budget (20) to finish the challenge responses, kill criteria and GATE-1 (2026-10-17).

## Proposed conditions (if "Go with conditions")
1. Publisher-set work waits for KC-01: written confirmation from both publishers (Publisher A: its contractual written approval).
2. Shop sales-per-design baseline (Q-015) exported before any build hours.
3. The first build step is the shop-only test (one style LoRA, A3 upscale, 15 labelled listings).
4. Base-model license and training-set manifest recorded before first commercial use.
5. KC-01 … KC-07 checked on their dates.

## Open questions
- Q-014 — publishers' written confirmation of AI use — blocking for publisher scope only (KC-01), not for the gate.
- Q-015 — shop sales per design — blocking for the first build hour (condition 2), not for the gate.
- Q-016 — ownership of set characters (e.g. "Pip the fox") — blocking for publisher scope only.
- Q-017 — publishers' written acceptance criteria — no (needed in the brief for publisher sets).

## Risks to accept
- RISK-001 — un-retouched shop pieces may lack copyright protection; accepted for the 15-listing test only (risks.md stays draft until GATE-2).

## Check and review results
lab_check: errors 0, warnings 0 · reviewers: idea-challenger — **go-with-conditions** ([challenge](../01-discovery/challenge.md#recommendation)); the challenger's condition "reconsider Q-018" was answered: the owner kept exact re-generation as a hard requirement.

## Owner decision
Go with conditions on 2026-10-17 — owner's words: "Go with conditions (Recommended) — I agree with the five conditions." Conditions recorded in [discovery](../01-discovery/discovery.md#go--no-go); discovery and challenge become v1.0; next phase is 2-definition.
