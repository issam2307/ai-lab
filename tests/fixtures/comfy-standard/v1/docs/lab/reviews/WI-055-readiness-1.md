---
id: WI-055-readiness-1
type: review
subject: WI-055
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, ADR-0006@1.0, brief@1.0, design@1.0, nfr@1.0, quality@0.1, WI-055#17ff770c]
date: 2026-10-17
---

# readiness review — WI-055

## Verdict
CONCERNS — deliverable by following ADR-0006, but the pod environment is unspecified and one AC clause has no proof.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 / D5 | No pod template or container image, nor how Python, PyTorch and sd-scripts get onto the pod; the "web interface" upload path depends on the template. Not reproducible as D5 requires. | `/ai-lab:plan`: name the template, install from the env lock `training` section, record the image tag and `pip freeze` in `training/TA-01/` |
| 2 | major | AC-2 | "No API key exists in the account" is not proven by "pod terminal output + config diff". | `/ai-lab:plan`: add a screenshot of the RunPod API-keys page to Verify |
| 3 | minor | AC-1 | ADR-0006's $10 new-user minimum top-up is the real lower bound, not "estimate × 1.5" (≈ $4); the estimate figure is stated nowhere. | `/ai-lab:plan` |
| 4 | minor | risk | `money` + `external-party` → Full treatment, but no step for the owner's explicit approval at readiness; no rule for a pod training failure midway (re-run inside the cap, or stop). | `/ai-lab:plan` |
| 5 | minor | cross-item | WI-055 (wave 7) runs before WI-044 (wave 12), but WI-044 says it creates `cost.csv`; WI-044 should read "create if absent". | `/ai-lab:plan` (WI-044 text) |

Invented decisions: pod template/image and how the training environment is installed on it.

## Owner decision
—
