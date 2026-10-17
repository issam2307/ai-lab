---
id: gate-5-enablement-1
type: review
subject: GATE-5
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---
<!-- budget: 50 -->

# GATE-5 — Execution enablement

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| conventions | 0.2 (→ 1.0) | [conventions](../05-enablement/conventions.md) |

Generated with it (not versioned lab artifacts):
| File | What | Tools | Items routed |
|---|---|---|---|
| `.claude/agents/salesbook-pipeline-engineer.md` | Lite single implementer, also verifies; 7 project steps (baseline, cents/3.10+ rules, KDP fixture folders, M-01 + golden asserts, double CLI run, diff checks) | Read, Glob, Grep, Edit, Write, Bash (no `Agent`) | WI-001, WI-002, WI-003 (processing-pipeline), WI-004 (automation) |
| `.claude/skills/salesbook-deliver/SKILL.md` | `/salesbook-deliver [WI-nnn]`: check-readiness start → agent → review-acceptance → commit; no verifier step (Lite); keep block: commit stages explicit paths + `docs/lab/` (Q-017) | — | — |
| `CLAUDE.md` | AI LAB block: state pointer, deliver only via `/salesbook-deliver`, no hand edits of `docs/lab/`, conventions link | — | — |

## Decisions made in this phase
- Team (Lite): one agent, `pipeline-engineer` (the profile used by 3 of 4 items); the risk-flag "Never" line kept (WI-001, WI-003 `wide-footprint`).
- Conventions v0.2 from the codebase-analyst survey: two onboarding rows corrected (`parse` may return `Excluded`; unmatched CSV goes to `skipped`), render byte-identity, frozen `Sale`, CSV encoding/line numbers, CLI stdout/stderr, test import traps, ADR-0001/2/3 rules.
- Q-016 — owner's `.pyc` chore commit (`.gitignore` + untrack) before WI-001.
- Q-017 — one docs commit after GATE-5, then `docs/lab/` with each item's commit; never `git add -A`.
- Q-018 — Python 3.10+ (owner runs 3.12); no 3.11+ APIs.
- Generated files were staged and copied into `.claude/` by the owner: the harness blocks edits under `.claude/` in this session.

## Open questions
- None blocking.

## Check and review results
lab_check: errors 0, warnings 0 · `LAB team`: 1 agent, 0 errors · `open-gate GATE-5`: 0 errors · no reviewer agents at this gate.

## Owner decision
2026-10-17 — approved: "1. Approve." conventions@1.0. Phase → 6-execution; next: `/salesbook-deliver` — start WI-001.
