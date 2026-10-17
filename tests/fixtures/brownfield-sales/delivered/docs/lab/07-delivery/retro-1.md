---
id: retro-1
type: retro
status: approved
version: 1.0
depends_on: [release-0.4.0]
last_updated: 2026-10-17
---

# Retrospective 1 — salesbook

## Period and scope
Release 0.4.0 (KDP as a third channel, rates file and EUR conversion), 2026-10-17: from GATE-0 (brownfield intake of salesbook 0.3.0, commit 4864a40) to GATE-7 (release-0.4.0@1.0). Items covered: WI-001, WI-002, WI-005 (CR-001), WI-003, WI-004 — commits 851d7bf … 330b6a7.

## Facts
| Measure | Count | Evidence |
|---|---|---|
| Items planned / accepted / rejected at least once | 5 (4 at GATE-4, +1 WI-005 by CR-001) / 5 / 0; 1 acceptance attempt each (no `evidence/<WI>-2.md`) | [backlog](../04-plan/backlog.md); gate log ACCEPT rows; `evidence/WI-00n-1.md` |
| Readiness reviews: count / FAIL / CONCERNS | 10 for 5 items (WI-001 ×2, WI-002 ×1, WI-003 ×3, WI-004 ×2, WI-005 ×2) / 0 FAIL / 4 CONCERNS (WI-001-1, WI-003-2, WI-003-3, WI-004-2); 1 item revised before approval (WI-001: line numbering of `rates.csv` errors undecided) | [WI-001-readiness-1](../reviews/WI-001-readiness-1.md) |
| Readiness findings carried unfixed | WI-004 AC-3 (second case's folder and stdout unnamed) and the WI-004 git-check commands: raised in readiness-1, carried to readiness-2, delivered as written | [WI-004-readiness-2](../reviews/WI-004-readiness-2.md) |
| Change requests | 1 — CR-001 (refunded KDP units as a negative column), owner request after WI-002 accepted; reopened brief, design, backlog, WI-003 to 2.0; +1.25 h, backlog 5.0 h → ~6.25 h past Q-012 (Q-021) | [CR-001](../changes/CR-001-kdp-refunds-negative-units.md) |
| Deferred findings | 12 — 5 from onboarding, 1 from planning, 6 during delivery; triage at release: 11 later, 1 dropped (Q-025) | [deferred](../deferred.md) |
| Recurring DoD defect | D16's literal command (`git diff --name-only v0.3.0 HEAD -- '*.pyc'`) can never pass after chore 5a4ea5d; worked around in WI-001 acceptance, WI-003-readiness-3, WI-004-readiness-2, WI-005-readiness-2; deferred "before the next item starts" (Q-028) but no CR was run, then "Later" at release | [deferred](../deferred.md) row WI-001; [WI-001-acceptance-1](../reviews/WI-001-acceptance-1.md) |
| Stale approved artifacts | Q-006 / Q-007 still shown open and ADR-0001–0003 shown "draft" in approved brief, onboarding and design (Q-027, later) | [deferred](../deferred.md) row plan |
| Release gap | No item covered the `__version__` bump; 0.4.0 shipped reporting `0.3.0` (Q-037) | [release-0.4.0](release-0.4.0.md) |
| Gates rejected / approved with changes; `BLOCKED: undecided` | 0 / 0; 0 `BLOCKED` in `evidence/`; GATE-4 split into 3 rows (WI-001 and WI-003 approved individually as `wide-footprint`) | [state](../state.md) gate log |
| Owner answers "I don't know" | 2 — Q-005 (KDP row types in other months → Q-007), Q-006 (KDP grouping, "leave it for planning"); both answered at planning | [onboarding](../00-intake/onboarding.md) |

## Owner round
| ID | Question | Answer | Date |
|---|---|---|---|
| Q-038 | D16 stayed broken across 4 items although deferred "before the next item starts" — cause? | "A — the check was clearly harmless, so a change request didn't seem worth it." | 2026-10-17 |
| Q-039 | CR-001 arrived after WI-002 was accepted — where did the change come from? | "A — a new idea that came after seeing the delivered KDP importer." | 2026-10-17 |
| Q-040 | No item bumped `__version__` — why? | "B — I expected the bump at release, then didn't want to edit code outside an item." | 2026-10-17 |
| Q-041 | What worked best? (multiSelect) | "A, C, D." | 2026-10-17 |
| Q-042 | What cost the most time? | "C — the number of questions, especially triaging 12 deferred findings at release." | 2026-10-17 |
| Q-043 | Keep which project lessons? (multiSelect) | "Keep L-001 and L-002." | 2026-10-17 |
| Q-044 | Keep which lab lessons? (multiSelect) | "Keep L-003, L-004, L-005, L-006." | 2026-10-17 |
| Q-045 | Remove "never stage `__pycache__/*.pyc`" from the deliver skill's keep block? | "A — yes, remove the clause and re-run LAB team." | 2026-10-17 |
| Q-046 | Which rules whose cause is gone go into the change request? (multiSelect) | "A, B, C, D." | 2026-10-17 |
| Q-047 | Promote which kept lab lessons? (multiSelect) | "Promote L-003, L-004, L-005, L-006." | 2026-10-17 |

## What worked
- Readiness reviews that hand-check expected figures against the sample: 5/5 items accepted on the first attempt, 0 rework — every readiness review records the checked cents (e.g. WI-001-readiness-2: 2158, 490, 1995, 1213; WI-003-readiness-3: 3856 / 876 / 0, 3791 / 2240 / −1) (Q-041).
- The deferred-findings log kept 12 out-of-scope findings out of the items; all triaged at release ([deferred](../deferred.md), Q-041).
- Brownfield onboarding with a golden test: Etsy/Shopify output stayed byte-identical to 0.3.0 throughout (quality D15; WI-003, WI-004 acceptance) (Q-041).
- The change-request path absorbed a late idea cheaply: CR-001 came from seeing the delivered importer (Q-039), added one S item and touched no accepted item.

## What hurt
- Owner-question volume, above all the release triage: 12 deferred findings asked one by one (Q-022 to Q-033), 11 answered "Later" — the largest time cost (Q-042; [release-0.4.0](release-0.4.0.md)).
- The D16 command can never pass after 5a4ea5d; a change request felt too heavy for a harmless check (Q-038), so the same workaround was argued in WI-001-acceptance-1, WI-003-readiness-3, WI-004-readiness-2 and WI-005-readiness-2.
- 0.4.0 shipped reporting `0.3.0`: conventions say "bump and tag happen at release", but nothing at release edits code and the owner rightly would not edit it outside an item (Q-040, Q-037).
- Approved artifacts drift from later answers: Q-006 / Q-007 still shown open and ADRs shown "draft" (deferred row plan, Q-027).

## Lessons
| Lesson | Scope (project/lab) | Proposed change | Applied? |
|---|---|---|---|
| L-001 D16 and the conventions `.pyc` command can never pass since 5a4ea5d; the workaround was re-argued in 4 reviews | project | Via change request: D16 and conventions Commands use `git ls-files '*.pyc'` (prints nothing) | kept (Q-043) — pending `/ai-lab:change-request` |
| L-002 The conventions `__version__` rule ("bump and tag happen at release") leaves the bump to no item, so it never happens | project | Via change request: the version bump is a backlog item in each release; the next backlog carries the 0.4.0 → next bump (Q-037) | kept (Q-043) — pending `/ai-lab:change-request` |
| L-003 Planning slices requirements only; release chores the design names (Operability: version bump, tag) get no item and surface only at GATE-7 | lab | `plan` / backlog-planner: add a release-chores item when design Operability names a version bump or other code-touching release step; `release-readiness` checks it is in the backlog | kept (Q-044), promoted (Q-047) — manual entry |
| L-004 Release triage asks every deferred finding as its own question (12 questions, 11 "Later") — the owner's largest time cost | lab | `release-readiness`: triage deferred findings in one multiSelect batch with a default ("later — next release"); ask individually only findings touching release scope or open risks | kept (Q-044), promoted (Q-047) — manual entry |
| L-005 A mechanical defect in a DoD verification command has no light fix path, so it is tolerated and re-raised by every reviewer | lab | `change-request`: a light path for mechanical corrections of verification commands (no impact analysis, one owner question); reviewers cite the existing deferred row instead of re-raising it | kept (Q-044), promoted (Q-047) — manual entry |
| L-006 Answers given at a later phase (Q-006 / Q-007 at planning) and ADR approvals do not reach the approved artifacts that show them open or "draft" | lab | `lab_check`: warn when an approved artifact lists a Q-id as open that another artifact records as answered, or an ADR status label that differs from the ADR's own status; gate recording refreshes design's Decisions labels | kept (Q-044), promoted (Q-047) — manual entry |

## Via change request and promotion
One change request carries L-001, L-002 and the four Team-pruning rows approved in Q-046 (quality D16, R1, R2; conventions Commands, `__version__` rule, two pitfalls, one sentence):
`/ai-lab:change-request Retro-1 lessons: D16 and the conventions .pyc command use git ls-files '*.pyc' (L-001); the version bump is a backlog item each release (L-002); prune conventions pitfalls (tracked .pyc, kdp without non-EUR guard), the "Registering kdp is WI-003's job" sentence and quality DoR R1/R2`
Promoted L-003 to L-006: `lab_repo_path` is not configured, so the entries are printed for the owner to paste under `## Pending` in the AI LAB repository's `docs/lessons/inbox.md` (README § 4 "Optional: automatic lesson promotion").

## Team pruning
| Rule | Where | Cause gone because | Removal |
|---|---|---|---|
| "never stage `__pycache__/*.pyc`" | deliver skill keep block | `.gitignore` (5a4ea5d) ignores them; `git ls-files '*.pyc'` empty | owner approved (Q-045); **not applied** — the edit to `.claude/skills/salesbook-deliver/SKILL.md` was denied by this session's permissions; `LAB team` 0 errors on the unchanged file |
| Pitfall "Tracked `__pycache__/*.pyc` … `docs/` is untracked" | conventions Pitfalls | fixed by 5a4ea5d and 1711a62 | owner approved (Q-046) — via `/ai-lab:change-request` |
| "Registering `kdp` is WI-003's job, not WI-002's" | conventions Rules (Adding a channel) | both items accepted; `kdp` registered | owner approved (Q-046) — via `/ai-lab:change-request` |
| Pitfall "Registering `kdp` without the non-EUR guard sums cents silently" | conventions Pitfalls | guard delivered and enforced by `test_summarize_rejects_unconverted_sales` | owner approved (Q-046) — via `/ai-lab:change-request` |
| DoR R1 (Q-006) and R2 (Q-007) | quality DoR | both answered in backlog Planning decisions; no future item waits on them | owner approved (Q-046) — via `/ai-lab:change-request` |
