---
id: gate-0-intake-1
type: review
subject: GATE-0
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# GATE-0 — Intake

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| intake | 0.1 (becomes 1.0 on approval) | [intake](../00-intake/intake.md) |

## Decisions made in this phase
- Mode: **greenfield** — the repo has one empty commit (`690072c init`) and no files outside `.git/`.
- Profiles: **processing-pipeline, digital-product** — owner chose these and excluded automation (manual upload to Shopify/KDP) and saas.
- Tier: **Standard**. No Full criterion fired (no money handled by the pipeline, no personal data of others, no customers at scale, not regulated, nothing irreversible at high cost). Lite doesn't fit (sold publicly, more than ~two weeks of work). Owner: "I want the history to be right, not the lightest level".
- Slug: **podcast-pipeline**.

## What Standard requires next
- **Phase 1 — discovery:** `discovery.md` + `challenge.md` (idea-challenger review, kill criteria, go/no-go).
- **Phase 2 — definition:** `brief.md`, `nfr.md`, `risks.md`; gap-auditor review.
- **Phase 3 — design:** `design.md` (no UX file, as neither profile has UX); gap-auditor review.
- **Phase 4 — planning:** `quality.md`, `backlog.md`; readiness-reviewer on every item.
- **Phase 5 — enablement:** `conventions.md`. Phases 6–7: per-item acceptance, then release readiness with a gap-auditor review.

## Open questions
<!-- optional -->
- None at intake. Discovery will cover the GPU model/VRAM, the accuracy bar for historical content, rights to images/models/fonts, and KDP AI-content rules.

## Risks to accept
<!-- optional -->
- None at intake.

## Check and review results
lab_check: 0 errors, 0 warnings · no reviewers at GATE-0.

## Owner decision
Approved 2026-10-17 — owner's words: "Approve (Recommended)." · intake@1.0 · next phase 1-discovery.
