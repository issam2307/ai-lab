---
name: retrospective
description: Run an AI LAB retrospective after a release or a milestone - collect facts from the lab (items, rework, readiness failures, change requests, deferred findings), ask the owner what worked and what hurt, write lessons with evidence, apply project lessons (conventions and generated agents through the right path), prune generated agent rules whose cause is gone, and promote lab-level lessons to the AI LAB repository. Use after /ai-lab:release-readiness, at the end of a milestone, or when the owner asks for a retro or lessons learned. Do not use before at least one item is accepted, or to change approved artifacts (it hands those to /ai-lab:change-request).
disable-model-invocation: true
argument-hint: "[release version or MS-nn]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git log *)
---

# AI LAB — retrospective (Phase 7)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.
Lab repository for promoted lessons (plugin option `lab_repo_path`): `${user_config.lab_repo_path}`

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | at least one item `execution: accepted` |
| `docs/lab/lessons.md` | exists (created by `start`) |

## Procedure

### 1. Facts — from the artifacts, before asking anything
`LAB summary`, `git log --oneline` over the period, then count (with Glob/Grep on `docs/lab/`): items planned / accepted / rejected at least once; acceptance attempts per item (`evidence/<WI>-<n>.md`); readiness FAIL records; change requests; `BLOCKED: undecided` cases recorded in evidence notes; deferred findings and their triage; gates rejected or approved with changes; owner questions that were answered "I don't know". `n` = next retro number. `LAB render retro --tier <tier> --profiles <list> --out docs/lab/07-delivery/retro-<n>.md`; fill **Period and scope** and **Facts**.

### 2. Owner round
One round (≤ 5 questions, `interaction.md`). Turn the facts into questions with options — e.g. "WI-004 needed 3 attempts because of <finding>: what was the cause?" — *the item was underspecified* · *the design missed it* · *executor error* · *other*. Ask what worked best and what cost the most time, as choices built from the facts. Record answers under **What worked** / **What hurt**, each with its evidence.

### 3. Lessons
For each pattern with evidence (not opinions), one row in the retro's **Lessons** table and in `docs/lab/lessons.md` (`L-nnn` — the next number after the highest in `lessons.md`, found with Grep; date, scope, lesson, evidence, proposed change, status):
- **scope `project`** — fixes this project's way of working: a conventions rule, a DoD line, a profile-section note for future items, a generated agent's procedure.
- **scope `lab`** — the AI LAB plugin itself caused or missed it (a template, a rule, an agent, a skill), so other projects would hit it too.
Ask the owner to confirm the list in one multiSelect question (keep / drop each). Dropped lessons are recorded with status `dropped`.

### 4. Apply project lessons
- Changes to `conventions.md`, `quality.md` or any approved artifact → list them in the retro as "via change request" and tell the owner the exact command: `/ai-lab:change-request <lesson summary>`. Do not edit approved artifacts here.
- Generated agents and the deliver skill (not lab artifacts): with the owner's yes, edit only inside their `<!-- keep -->` blocks, then `LAB team`.
- **Pruning:** for each rule in the keep blocks and in conventions, ask whether its cause still exists (the pitfall still possible? a tool now enforces it?). Rules whose cause is gone are listed under **Team pruning**; keep-block rules are removed with the owner's yes, conventions rules through the change request.
Set each lesson's status to `applied` when done.

### 5. Promote lab lessons
For each kept `lab` lesson, ask the owner: *Promote (Recommended)* · *Keep in this project only*.
- If the lab repository line at the top of this skill shows a directory path (not empty, not a literal `${…}` placeholder) and `<that path>/docs/lessons/inbox.md` exists (check with Read): append one entry per promoted lesson under its `## Pending` heading — `- <date> · <project slug> · <lesson> · evidence: <artifact paths> · proposed: <change>` — and set the lesson's status to `promoted`.
- Otherwise print the entries in a fenced block for the owner to paste into the AI LAB repository's `docs/lessons/inbox.md`, and say how to set the option to automate it (the README's "Optional: automatic lesson promotion").

### 6. Close
`LAB check` (0 errors), then `LAB open-gate RETRO-<n> --artifacts retro-<n>`; gate summary `docs/lab/reviews/gate-retro-<n>.md` (facts, lessons kept, applied, promoted); ask "Approve retro-<n> and these lessons?" — Approve · Approve with changes.
Record: `LAB gate RETRO-<n> --decision approved --artifacts retro-<n> --words "…" --next-action "<next>"` where next is `/<slug>-deliver` (items or milestones remain — add `--next-phase 6-execution`), or "none — project delivered" (then `LAB set docs/lab/state.md phase_status=done`).

### 7. Report
At most 6 lines: facts in one line, lessons kept (project / lab), applied, promoted, next command.

## Output contract
| File | Written |
|---|---|
| `docs/lab/07-delivery/retro-<n>.md` | `approved` |
| `docs/lab/lessons.md` | appended rows |
| `.claude/agents/<slug>-*.md`, deliver skill | keep-block edits only, with the owner's yes |
| `<lab_repo_path>/docs/lessons/inbox.md` | appended entries (when configured) |
| `docs/lab/state.md` | RETRO row, phase / next action |

## Stop conditions
- No accepted item → nothing to learn from yet; stop.
- The owner keeps no lesson → write the retro with facts only and close it.
