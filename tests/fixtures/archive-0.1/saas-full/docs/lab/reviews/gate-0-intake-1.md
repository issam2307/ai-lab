---
id: gate-0-intake-1
type: review
subject: GATE-0
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-16
---

# GATE-0 — Intake

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| intake | 0.1 | [intake](../00-intake/intake.md) |

## Decisions made in this phase
- Mode **greenfield**: empty repo (`.git/` only, zero commits); no onboarding needed.
- Profile **saas** only (Q-001): multi-tenant web app, one brokerage per tenant, per-seat Stripe billing.
- Tier **full** (Q-002). Criteria that fired: handles money (Stripe subscriptions), personal data of others (brokers' clients' contact and policy data), regulated domain (insurance, France), public commercial product.
- Slug **renewaldesk** (Q-003).

### What Full tier implies for the next phases
| Phase | Required artifacts | Reviewers |
|---|---|---|
| 1-discovery | `discovery.md`, `challenge.md` | idea-challenger |
| 2-definition | `brief.md`, `nfr.md`, `risks.md` | gap-auditor, idea-challenger |
| 3-design | `design.md`, `threat-model.md`, `ux.md` (saas has ux) — not skippable | gap-auditor |
| 4-planning | `quality.md`, `backlog.md` | readiness-reviewer, gap-auditor |
| 5-enablement | `conventions.md` | — |
| 7-delivery | release record | gap-auditor |

## Open questions
<!-- optional -->
- None blocking. Scale at 12 months, French-language UI, and email-sending/consent rules are left for discovery.

## Risks to accept
<!-- optional -->
- None at this gate.

## Check and review results
lab_check: 0 errors, 0 warnings · reviewers: none at GATE-0 (per `rules/tiers.json`).

## Owner decision
Approved on 2026-10-16 — intake@1.0. Owner's words: "Correct."
