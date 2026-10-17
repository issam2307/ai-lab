---
id: gate-0-intake-1
type: review
subject: GATE-0
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---
<!-- budget: 50 -->

# GATE-0 — Intake

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| intake | 0.1 | [00-intake/intake.md](../00-intake/intake.md) |

## Decisions made in this phase
- Mode: **greenfield** — repo holds only `.git/`, no commits, no source or ComfyUI workflow JSON.
- Profile: **processing-pipeline** only — Q-001 (no automatic Shopify posting, no web app).
- Tier: **Standard** — Q-002. Full criteria: none fired (no money handling, no third-party personal data, no scale, no regulated domain, no costly irreversible actions). Lite excluded: likely > 2 weeks of work; outputs licensed commercially to publishers under contract.
- Slug: **watercolor-lora-pipeline** — Q-003.

## What Standard requires next
- Phase 1 discovery: `discovery.md` + `challenge.md` (reviewer: idea-challenger).
- Phase 2 definition: `brief.md`, `nfr.md`, `risks.md` (reviewer: gap-auditor).
- Phase 3 design: `design.md` (reviewer: gap-auditor; not skippable at Standard).
- Phase 4 planning: `quality.md`, `backlog.md` (reviewer: readiness-reviewer).
- Phase 5 enablement: `conventions.md`; then execution and release readiness (gap-auditor).
- The processing-pipeline checklist will cover base-model and LoRA licences for commercial use, rights to the training data, reproducibility (pinned hashes, seeds, workflow JSON), compute cost per illustration, and custom-node dependency risk.

## Open questions
- None blocking.

## Check and review results
lab_check: errors 0, warnings 0 · reviewers: none at GATE-0.

## Owner decision
Approved on 2026-10-17 — owner's words: "1. Approve." Intake is now v1.0; next phase is 1-discovery.
