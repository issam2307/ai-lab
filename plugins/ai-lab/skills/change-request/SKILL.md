---
name: change-request
description: Change something already approved in an AI LAB project - capture the change, find every impacted artifact and work item through IDs, get the owner's decision on scope and on work in flight, reopen the impacted artifacts (major version bump), apply the edits, re-check readiness of changed items, audit, and approve the change at its own gate. Also changes the tier or the profiles. Use when the owner wants to change scope, a requirement, an NFR, the design, a delivered item, the tier or profiles after the corresponding gate passed.
disable-model-invocation: true
argument-hint: "[what to change]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — change-request

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — `question-protocol.md`, `failure-behavior.md`, `gate-procedure.md`, `status-rules.md`, `artifact-contract.md` (§8).

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | exists |
| At least one artifact | `approved` (otherwise the phase skill edits its own drafts — no CR needed) |
| No other CR | open (`open_gates` has no `CR-nnn`) — finish it first |

## Procedure

### 1. Capture
`LAB summary`. Get the change from `$ARGUMENTS`, or ask one free-text question: what should change, and why now. `LAB next-id CR`; `LAB render change-request --tier <tier> --profiles <list> --out docs/lab/changes/CR-nnn-<slug>.md`. Fill **Change** and **Kind**.

### 2. Impact
Name the IDs the change touches directly (requirements, NFRs, constraints, design sections, ADRs, items) — state your reading and let the owner correct it. Then `LAB impact <ID> [<ID> …]` for the transitive list. Fill **Impact**: one row per impacted artifact or ID with the action — *edit* · *supersede* (replaced; file kept, `status: superseded`) · *no change (why)*.
**Work in flight:** every impacted item that is `in-progress` or `delivered` gets an owner decision: continue · pause · rework. Accepted items stay accepted — rework becomes new items.
**Gates to re-run:** the gates whose artifacts are reopened. **Cost of change:** items added/removed, effort, new risks.

### 3. Scope decision
Standard/Full: invoke **`ai-lab:gap-auditor`** with `Scope: CR-nnn. Artifacts: <the CR file and the impacted artifacts>. Tier, profiles, lab_check output.` Save as `docs/lab/reviews/CR-nnn-audit-<n>.md`.
Ask the owner: "Apply CR-nnn as scoped?" — *Apply* · *Narrow it (say how)* · *Drop it*. On *Drop*: `LAB set` the CR to `status: superseded`, stop.
On *Apply*: `LAB reopen --cr CR-nnn --artifacts <approved impacted ids> --words "<owner's answer>"`. Reopened artifacts are `draft` at the next MAJOR version.

### 4. Apply
- `brief`, `nfr`, `risks`, `quality`, `backlog`: edit them yourself, exactly as the CR says; record the CR ID next to each changed row.
- `design`, `ux`, `threat-model`, ADRs: invoke `ai-lab:solution-architect` in **revise** mode with the CR as the change list.
- Items: invoke `ai-lab:backlog-planner` in **revise** mode — new items for new or reworked behaviour, `status: superseded` for replaced items (never delete, never reuse an ID); approved items whose text must change were reopened in step 3.
- **Tier or profile change:** `LAB set docs/lab/state.md tier=<tier>` (or `profiles=[a, b]`). The phases whose required artifact set grew (`tiers.json`) must now produce their new artifacts: set `phase` back to the earliest of them (`LAB set docs/lab/state.md phase=<phase>`) and tell the owner which phase skill to run next; approved artifacts stay approved.
- Then readiness on every new or changed item: follow `${CLAUDE_PLUGIN_ROOT}/skills/check-readiness/SKILL.md` steps 1–4 in plan mode.

### 5. CR gate
Follow `gate-procedure.md` with gate name `CR-nnn`:
- `LAB check` at 0 errors (warnings `reopened` disappear when the gate approves).
- `LAB open-gate CR-nnn --artifacts CR-nnn,<reopened ids>,<new items>`; gate summary `docs/lab/reviews/gate-CR-nnn-1.md`.
- Ask: "Approve CR-nnn and these artifacts?" — Approve · Approve with changes · Reject. Risk-flagged new items: one question each, recorded first with `LAB approve-items --items <WI> --gate CR-nnn --words "…"`.
- Record: `LAB gate CR-nnn --decision approved --artifacts <ids> --words "…" --next-action "<command — reason>"` (no `--next-phase` unless step 4 moved the phase; for a tier/profile change use `--decision tier-change`).
Items not changed by the CR but linked to a reopened artifact become stale; their just-in-time check re-reviews them before they start.

### 6. Report
At most 6 lines: what changed, artifacts and versions, items added/superseded, work in flight decisions, next command.

## Stop conditions
- No approved artifact → tell the owner to edit the drafts through the current phase skill; stop.
- The owner drops the CR → CR superseded, nothing else changes.
- Owner rejects at the CR gate → `LAB gate CR-nnn --decision rejected …`; the reopened artifacts stay draft at the new version until the CR is fixed or a new CR restores them.
