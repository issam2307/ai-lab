---
name: lab
description: The lab's single entry point. With no lab in the project, it sets one up - detects a new idea or an ongoing project, picks the project type, surveys existing code scoped to the next change - and goes straight into Shape. With a lab, it says where the project stands and continues with the next step on "ok". Use when the owner says lab, start, set up, where are we, what's next, continue or resume, or describes a new project. Not for changing something already approved (use /lab:change).
argument-hint: "[project description | status]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git log *) Bash(git status *) Bash(git rev-parse *)
---

# Lab — entry point

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/interaction.md` governs every message (where we are, ≤ 3 questions with defaults, ≤ 3 objections, "ok", "noted, continue", plain words). Also `failure-behavior.md`, `artifact-contract.md` (§8), `rules/steps.json`.
Shell: one command per Bash call — never `&&`, `;`, `|`, loops or `sed -i`; list and read files with Glob / Grep / Read, change them with Edit / Write. Compound commands are refused and cost a retry.

## A. No lab yet (`docs/lab/state.md` missing) — set up, part of step 1

Setup asks nothing it can infer. Whatever it assumes goes to `assumptions.md` and is shown in Shape's first message.

1. **Detect the stage — do not ask.** Glob `**/*` (skip `.git/`, dependency and build folders) and run `git log --oneline -n 20`.
   - **ongoing** when source code, build manifests, automation exports or a running product's files exist outside `docs/` and `.claude/`;
   - **new** otherwise (empty repository, or only a README, docs or a licence).
   - **Not a git repository:** the lab needs git, because acceptance compares each item against the commit it started from. Run `git init` (the owner's permission prompt applies) and log it as an assumption.
2. **The description.** Use `$ARGUMENTS`. If there is none, send one message and end the turn. That is the one question setup may ask, and it counts toward Shape's 3:
   ```
   Step 1 of 4 · Shape · Deciding: what this project is
   Questions:
     1. In a few sentences: what is it, who is it for, and why now? (For a project that already exists: what is the next change you want?)
   ```
3. **Infer the profile.** Read the front-matter and first paragraph of every file in `${CLAUDE_PLUGIN_ROOT}/profiles/` except `stages.md`.
   - **types**: the one or two types whose description matches best (`saas`, `game`, `digital-product`, `automation`, `other`). Pick `other` only when nothing else fits even partly.
   - **stage**: from step 1.
   - **project slug**: kebab-case, from the description or the folder name.
   Log each one as an assumption with its reason. An ongoing project whose description names no next change: assume the change the README, TODO list or open issues point to, log it, and show it in Shape's assumptions.
4. **Create the lab**, using today's date everywhere:
   ```
   LAB render state --types <t1,t2> --stage <stage> --out docs/lab/state.md
   LAB render assumptions --types <…> --stage <…> --out docs/lab/assumptions.md
   LAB render challenges --types <…> --stage <…> --out docs/lab/challenges.md
   LAB render deferred --types <…> --stage <…> --out docs/lab/deferred.md
   LAB render lessons --types <…> --stage <…> --out docs/lab/lessons.md
   ```
   Fill every placeholder: in the state, `project`, `types`, `stage`, `next_action: "/lab:shape — write the brief"`. Write the setup assumptions into `assumptions.md`, with IDs from `LAB next-id A`.
5. **Ongoing project — survey.** Invoke `lab:codebase-analyst` (Agent tool, foreground) with:
   > Mode: survey. Repository root: . Target areas: <the next change in the owner's words + paths you can already see>. Types: <list>. Return your report in your fixed output format.

   Run each build and test command it derived once, one per Bash call (the owner's permission prompt applies). Never run deploy, publish, migration or data-changing commands. Record pass/fail and one line of outcome per command: a failing suite is a fact to record, not to fix. Render `docs/lab/conventions.md` and fill it from the report and the verified commands. It stays draft and is approved in Plan. Log the analyst's assumptions. Keep its candidate questions for Shape.
6. `LAB check`, then go straight into Shape: invoke the `lab:shape` skill (Skill tool) in the same turn. The first message the owner sees is Shape's.

## B. A lab exists — where we are, and continue

1. `LAB summary`.
2. **The next action** — the first rule that matches:
   | Situation | Next |
   |---|---|
   | Last approval is `stopped` | none — the project is stopped; `/lab:change` restarts it |
   | A change file (`changes/CR-*.md`) is `draft` | `/lab:change` — finish that change |
   | Check errors in approved files | `/lab:change` — an approved file is broken |
   | `step: 1-shape` | `/lab:shape` |
   | `step: 2-plan` | `/lab:plan` |
   | `step: 3-build` and an item is in progress, delivered or startable | `/lab:build` |
   | `step: 3-build` and every item is accepted | `/lab:build ship` |
   | `step: 4-ship`, `step_status: done` | none — shipped; `/lab:change` for the next change |
   If it differs from the state's `next_action`, use yours and say why in one line.
3. **Message** (`interaction.md` §2), with no questions:
   ```
   Step <n> of 4 · <step name> · Deciding: whether to continue with <the next action, in plain words>

   <≤ 5 lines: what is approved, items accepted (k of m), what is open — unverified facts due soon, open objections, integrity problems in plain words>

   Reply "ok" to continue with <the next action, in plain words>.
   ```
   With `$ARGUMENTS` = `status`, leave out the closing line: read-only.
4. On "ok", invoke the next skill (Skill tool). This part writes nothing itself.

## Stop conditions
- `LAB check` reports errors in files setup wrote → fix them; if one cannot be fixed, report it in plain words and stop.
- Survey commands cannot run (a missing tool, environment or secret) → record "not verified — <why>" in conventions and continue.
