---
id: gate-retro-1
type: review
subject: RETRO-1
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# RETRO-1 — Retrospective 1: release 0.4.0

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| retro-1 | 0.1 → 1.0 | [retrospective 1](../07-delivery/retro-1.md) — facts, owner round Q-038 to Q-047, lessons, pruning |

## Facts
5 items (WI-005 added by CR-001), 5 accepted on the first attempt, 0 rejected. 10 readiness reviews: 0 FAIL, 4 CONCERNS. 1 CR. 12 deferred findings (11 later, 1 dropped). 0 `BLOCKED: undecided`. The D16 workaround was repeated in 4 reviews. 0.4.0 ships reporting `0.3.0` (Q-037).

## Lessons kept
- Project (2): L-001 fix D16 and the conventions `.pyc` command to `git ls-files '*.pyc'`; L-002 the version bump becomes a backlog item each release.
- Lab (4): L-003 release-chores item at planning; L-004 batch triage of deferred findings at release; L-005 light change-request path for verification-command fixes; L-006 `lab_check` warns on stale Q-id and ADR status labels. [lessons](../lessons.md)
- Dropped: none.

## Applied
- Keep-block pruning (Q-045, approved): **not applied**. The edit to `.claude/skills/salesbook-deliver/SKILL.md` was denied by this session's permissions, so the `.pyc` clause is still there. `LAB team`: 0 errors.
- Via change request (not run here): L-001, L-002 and the pruning approved in Q-046 (two conventions pitfalls, the "Registering kdp is WI-003's job" sentence, quality DoR R1 and R2). Command in [retro-1](../07-delivery/retro-1.md#via-change-request-and-promotion).

## Promoted
L-003 to L-006 (Q-047). `lab_repo_path` isn't set, so the entries were printed for manual paste into the AI LAB `docs/lessons/inbox.md`.

## Check and review results
lab_check: 0 errors, 0 warnings · LAB team: 0 errors · no reviewer agent at a retrospective.

## Owner decision
Approved, 2026-10-17: "1. A — Approve." — retro-1@1.0. Next: none — project delivered.
