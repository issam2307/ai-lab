---
name: change-request
description: Change something already approved in an AI LAB project - capture the change, find every impacted artifact and work item through IDs, get the owner's decision on scope and on work in flight, reopen the impacted artifacts (major version bump), apply the edits, re-check readiness of changed items, audit, and approve the change at its own gate. Also changes the tier or the profiles. Use when the owner wants to change scope, a requirement, an NFR, the design, a delivered item, the tier or profiles after the corresponding gate passed. Do not use for drafts still in their own phase (the phase skill edits them) or to deliver new work (use /<slug>-deliver).
disable-model-invocation: true
argument-hint: "[what to change]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — change-request

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `status-rules.md`, `artifact-contract.md` (§8).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | exists |
| At least one artifact | `approved` (otherwise the phase skill edits its own drafts — no CR needed) |
| No other CR | open (`open_gates` has no `CR-nnn`) — finish it first |

## Procedure

### 1. Capture
`LAB summary`. Get the change from `$ARGUMENTS`, or ask one free-text question: what should change, and why now. First Glob `docs/lab/changes/CR-*.md`: a `draft` CR that already describes this change (written by `design` or another phase) is used as is — no new ID. Otherwise `LAB next-id CR`; `LAB render change-request --tier <tier> --profiles <list> --out docs/lab/changes/CR-nnn-<slug>.md`. Fill **Change** and **Kind**.

**Check correction (light path).** When the change only corrects a verification command or a DoD/conventions check that is mechanically wrong — it cannot pass, or checks the wrong thing — and **what is verified stays the same** (same NFR, same threshold, same behaviour): Kind `check-correction`. Skip the impact walk-through and the audit: run `LAB impact <ID>` to list the items that cite the check, then ask one question — "Correct <check> to <new command> (same intent: <one line>)?" — *Correct it (Recommended)* · *Full change request* · *Drop*. On *Correct it*: `LAB reopen` the artifact (and nothing else), edit the one line, close the deferred row that reported it, and run step 5 with the CR and that artifact only. Items citing the old command pick it up through their just-in-time check. Anything that changes what is verified is a normal CR.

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
- **Tier or profile change:** record the owner's decision first — `LAB gate CR-nnn --decision tier-change --words "<owner's answer>"` — then `LAB set docs/lab/state.md tier=<tier>` (or `profiles=[a, b]`). The phase does not move back. Every artifact the new tier or profile requires (`tiers.json`) in a phase already passed is produced **inside this CR**: render it, write it as its phase skill would (that skill's drafting step, its producing agent in draft mode), and add it to the CR gate's artifacts. Approved artifacts stay approved unless the CR also changes them. Going down a tier removes nothing: extra artifacts stay approved.
- Then readiness on every new or changed item: follow `${CLAUDE_PLUGIN_ROOT}/skills/check-readiness/SKILL.md` steps 1–4 in plan mode.

### 5. CR gate
Follow `gate-procedure.md` with gate name `CR-nnn`:
- `LAB check` at 0 errors (warnings `reopened` disappear when the gate approves).
- `LAB open-gate CR-nnn --artifacts CR-nnn,<reopened ids>,<new items>`; gate summary `docs/lab/reviews/gate-CR-nnn-1.md`.
- Ask: "Approve CR-nnn and these artifacts?" — Approve · Approve with changes · Reject. Risk-flagged new items: one question each, recorded first with `LAB approve-items --items <WI> --gate CR-nnn --words "…"`.
- Record: `LAB gate CR-nnn --decision approved --artifacts <ids> --words "…" --next-action "<command — reason>"` (no `--next-phase`; a tier/profile change was logged as its own `tier-change` row in step 4 and is approved here like any other CR).
Items not changed by the CR but linked to a reopened artifact become stale; their just-in-time check re-reviews them before they start.

### 6. Report
At most 6 lines: what changed, artifacts and versions, items added/superseded, work in flight decisions, next command.

## Stop conditions
- No approved artifact → tell the owner to edit the drafts through the current phase skill; stop.
- The owner drops the CR → CR superseded, nothing else changes.
- Owner rejects at the CR gate → `LAB gate CR-nnn --decision rejected …`; the reopened artifacts stay draft at the new version until the CR is fixed or a new CR restores them.
