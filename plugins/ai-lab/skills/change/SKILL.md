---
name: change
description: Change something already approved - the brief, the plan, an item, the project type or stage - or restart a stopped project. It writes the change, finds every file and item it touches through IDs, runs one challenge, asks for the owner's approval, then reopens, edits and approves the touched files. A light path corrects a check that cannot pass without changing what it verifies. Use when the owner wants to change scope, a requirement, a decision, an item, the type or the stage after its step was approved. Not for drafts still in their own step (that step's skill edits them) or for building (use /lab:build).
argument-hint: "[what to change]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# Lab — Change

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/interaction.md` governs every message. The change ends with `step-procedure.md`. Also `status-rules.md`, `failure-behavior.md`, `artifact-contract.md` (§8).
Shell: one command per Bash call — never `&&`, `;`, `|`, loops or `sed -i`; list and read files with Glob / Grep / Read, change them with Edit / Write. Compound commands are refused and cost a retry.
Profile: `docs/lab/state.md` → `types`, `stage`, `step`. Header: `Step <current step> of 4 · Change: <what changes, in 5 words> · Deciding: <what>`.

## Requires
`docs/lab/state.md` exists, with at least one approved file. A change already in progress (a `draft` change file) is finished first: resume it.

## Procedure

### 1. Capture
`LAB summary`. Glob `docs/lab/changes/CR-*.md`: a `draft` change that already describes this one (a step may have written it) is used as is. Otherwise take the change from `$ARGUMENTS`, or ask one question and end the turn: "What should change, and why now?" (it counts toward the 3). Then `LAB next-id CR` and `LAB render change --types <list> --stage <stage> --out docs/lab/changes/CR-nnn-<slug>.md`, and fill **Change**.

### 2. Light path — a check that cannot pass
When the change only corrects a Verify command or a done rule that is mechanically wrong — it cannot pass, or it checks the wrong thing — and **what is verified stays the same**, skip the challenge. Send one message whose single question is "Correct <check> to <new check> — same intent: <one line>? — default: yes". On "ok": `LAB reopen --cr CR-nnn --files <that file> --words "…"`, edit the one line, close the deferred row that reported it, and `LAB approve change --files CR-nnn,<that file> --words "…"`. Done.

### 3. Impact
Name the IDs the change touches directly (requirements, quality requirements, constraints, decisions, items). This reading is an assumption shown in the message. `LAB impact <ID> [<ID> …]` gives the rest. Fill **Impact**: one row per touched file or ID with its action (edit · supersede · none and why).
**Work in progress**, by default: touched items in progress → paused; delivered → reworked as new items; accepted items stay accepted, and rework becomes new items.
**Cost**: items added or removed, hours, new risks.
**Type or stage change**: the touched files are every file with type or stage blocks, plus the quality requirements the new type's checklist adds.
**Restart of a stopped project**: the change names the step to restart from.

### 4. Challenge — once
Invoke `lab:challenger` (foreground):
> Mode: change. Files: docs/lab/changes/CR-nnn-<slug>.md and the files it touches, docs/lab/assumptions.md, docs/lab/challenges.md. Types: <list>. Stage: <stage>. Return your report in your fixed output format.

### 5. Message
Follow `step-procedure.md` steps 3–5. Summary: what changes, which files and items, the cost in hours, what happens to work in progress. Questions, at most 3, only those that pass `interaction.md` §3.2. Closing: `Reply "ok" to accept the defaults, apply the fixes and make this change.` Add `Reply "drop" to cancel it.`

### 6. Apply
- "drop" → `LAB set docs/lab/changes/CR-nnn-<slug>.md status=superseded`; nothing else changes.
- "ok" → `LAB reopen --cr CR-nnn --files <every approved touched file> --words "<reply, verbatim>"`, then edit:
  - `brief`, `conventions`, the Done rules, Shared rules and Coverage of `plan`: this skill, exactly as the change says, with the change ID next to each changed row;
  - the Solution and Decisions of `plan`: `lab:solution-architect` in revise mode, with the change as the list;
  - items: `lab:backlog-planner` in revise mode — new items for new or reworked behaviour, `superseded` for replaced items (never deleted, never reused);
  - type or stage: `LAB set docs/lab/state.md types=[…]` or `stage=…`, then re-render the touched sections;
  - restart: `LAB set docs/lab/state.md step=<step> step_status=in-progress`.
- `LAB check` at 0 errors. If the edits went beyond what the message described, send one confirming message (no new questions) and wait for "ok".
- `LAB approve change --files CR-nnn,<reopened files>,<new items> --words "<reply, verbatim>" --next "<command — reason>"`.

Items not changed but linked to a reopened file are checked again by `LAB start-item` before they start.
