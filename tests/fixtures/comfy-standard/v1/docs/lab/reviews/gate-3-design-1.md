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
| design | 0.2 | [03-design/design.md](../03-design/design.md) |
| ADR-0001 — SDXL base 1.0 as the base model | 0.1 | [ADR-0001](../decisions/ADR-0001-base-model.md) |
| ADR-0002 — clean pinned ComfyUI portable, core nodes only; old install retired | 0.2 | [ADR-0002](../decisions/ADR-0002-comfyui-runtime.md) |
| ADR-0003 — kohya-ss sd-scripts, same pinned config locally and in the cloud | 0.2 | [ADR-0003](../decisions/ADR-0003-lora-training-tool.md) |
| ADR-0004 — tiled hires pass + Real-ESRGAN ×4 + script export for A3 masters | 0.2 | [ADR-0004](../decisions/ADR-0004-a3-upscale-export.md) |
| ADR-0005 — file-based run records and logs under one data root, written by `wclab` | 0.2 | [ADR-0005](../decisions/ADR-0005-run-records-storage.md) |
| ADR-0006 — RunPod Secure Cloud RTX 4090, prepaid, no network volume, training fallback only | 0.1 | [ADR-0006](../decisions/ADR-0006-cloud-training-host.md) |
| ADR-0007 — Stage 2 character LoRA bootstrapped from owner-curated pipeline images | 0.2 | [ADR-0007](../decisions/ADR-0007-stage2-character-input.md) |

Approving an ADR accepts its decision.

## Decisions made in this phase
- Runtime: new pinned ComfyUI Windows portable, localhost only, Manager off, core nodes only in Stage 1; `wclab doctor` blocks the session on any drift or unregistered model/node (ADR-0002, R-009); old install retired (Q-037).
- Models: SDXL base 1.0 (Open RAIL++-M) + style LoRA; Real-ESRGAN x4plus (BSD-3) for A3; FLUX.1 [dev] excluded (ADR-0001, ADR-0004, C-04).
- Training: kohya-ss sd-scripts at a pinned commit, hash-checked manifest of the 42 scans, checkpoints every 25 % with `--save_state`/`--resume`; local first, RunPod Secure Cloud fallback, prepaid by normal card, no network volume (ADR-0003, ADR-0006, Q-038).
- Workflows: W1 candidates (848×1200, one image per queue item); W2a/W2b final A3 with fixed-tile VAE nodes and a twice-run, pixel-identical upscale check; atomic master export (temp → verify → rename → hash) (audit #2, #5).
- Records and storage: plain files under one data root; code, workflows, register and env lock in git with a private GitHub remote (Q-035) and a weekly `git bundle` to USB (audit #1); one design ID typed into the Shopify SKU.
- Operator: copy-paste commands with a `Recovery:` line per failure (Q-032); Windows edition checked at setup (Q-034); recurring operations ≈ 35 min/week.
- Shop test: KC-05 = **mean** 8-week units of the 15 AI-assisted listings vs. the comparator (Q-041, matches KC-05 wording — no supersede); comparator go-live = first order date (A-016, Q-039); orders export kept outside the data root and repo, counts only, deleted after use (Q-045).
- NFR-009 reading accepted: "20-image candidate batch" = a queue of 20 images, one per seed (Q-044).
- Stage 2: starts only after KC-03 **and** KC-01 pass (audit #6); character input = option A, pipeline images curated by the owner (Q-036, C-05).
- No `Supersedes:` lines — no approved decision is changed by this design.

## Open questions
<!-- optional -->
- **NFR-002 change request** — required by ADR-0007 option A before the first character training (`/ai-lab:change-request`); blocks Stage 2 character training only, not this gate.
- Q-040 — publishers' pixel sizes, asked in the KC-01 letter; blocks the first Stage 2 export only.
- Q-014, Q-015, Q-016, Q-017 — unchanged from GATE-2.

## Risks to accept
<!-- optional -->
- A-016 proxy bias — untested; KC-05 may lean toward "do not scale" — owner accepted 2026-10-17 (Q-043). risks.md is approved, so the entry waits in [deferred.md](../deferred.md) for the next change request to risks.md.
- Owner time at full volume: ~35 min/week of routine operations leaves no slack at M-10's 22-design ceiling — watched by RISK-010's existing trigger; nothing approved changes.

## Check and review results
lab_check: errors 0, warnings 1 (design.md 234 lines > 220-line budget) · open-gate: 0 errors · reviewers: ai-lab:gap-auditor — **CONCERNS**, 0 blockers, 6 majors + 11 minors: 5 majors and all minors fixed in one architect revise pass, 1 major (#4) accepted by the owner (Q-043) — [design-audit-1](design-audit-1.md). No second pass (no FAIL, no blockers).

## Owner decision
<!-- Filled after the owner answers. -->
Approved on 2026-10-17 — owner's words: "1. Approve (Recommended)." design and ADR-0001 … ADR-0007 become v1.0; ADR decisions accepted; next phase 4-planning.
