---
name: plan
description: Step 2 (Plan) - from the approved brief, the architect writes the solution and the decisions; the planner splits the work into items small enough for one builder session, with an order, hours and coverage; the lab writes the done rules, the conventions and the project's builder agents; one challenge (does the design cover the brief, could each item be built without inventing a decision); then the owner approves the plan and its items. Use when docs/lab/state.md is at step 2-plan, or the owner asks to plan, design, choose the stack, estimate or split the work. Not before the brief is approved (use /lab:shape), not to change an approved plan (use /lab:change).
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git log *)
---

# Lab — Plan (step 2 of 4)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/interaction.md` governs every message. The step ends with `step-procedure.md`. Also `sizing.md`, `failure-behavior.md`, `artifact-contract.md` (§8).
Shell: one command per Bash call — never `&&`, `;`, `|`, loops or `sed -i`; list and read files with Glob / Grep / Read, change them with Edit / Write. Compound commands are refused and cost a retry.
Profile: `docs/lab/state.md` → `types`, `stage`. Read each `${CLAUDE_PLUGIN_ROOT}/profiles/<type>.md` (Plan sections, Builder roles, Done additions, Known pitfalls, `item_word`) and the stage's section of `profiles/stages.md`.

## Requires
`docs/lab/state.md` at `step: 2-plan`; `docs/lab/brief.md` `approved`. Otherwise `BLOCKED` → `/lab:shape`.

## Procedure

### 1. Open or resume
`LAB summary`. Render whatever is missing: `LAB render plan --types <list> --stage <stage> --out docs/lab/plan.md`, and `conventions` for a new project. If drafts exist, resume at the first unfinished stage below. If open step-2 objections exist in `challenges.md`, the message was sent: go to `step-procedure.md` step 6.

### 2. Solution and decisions — architect
Invoke `lab:solution-architect` (foreground):
> Mode: draft. Lab root: docs/lab. Types: <list>. Stage: <stage>. Write the Solution, Decisions and "How it is checked" sections of docs/lab/plan.md. Return your report in your fixed output format.

### 3. Done rules — this skill
Fill **Done rules**: the two base lines, each active type's **Done additions**, and one line per quality requirement that items must prove (its threshold and the evidence expected).

### 4. Items — planner
Render the item template once per active type (`LAB render item --types <type> --stage <stage>`, which prints it). Then invoke `lab:backlog-planner` (foreground):
> Mode: draft. Lab root: docs/lab. Types: <list>. Stage: <stage>. Item template per type: <paste each, headed by its type>. Write the items, Shared rules, Item order (with hours), Coverage and, if needed, Not in this version in docs/lab/plan.md. Return your report in your fixed output format.

More than 10 items → several planner calls of at most 10, in order. Before the first one, `LAB set docs/lab/state.md next_action="/lab:plan — resume at items"`. On resume, Glob the items and continue from the first missing ID.
If the total hours do not fit the time available in the brief's constraints, the planner writes the items that fit and lists the rest under **Not in this version**, with the hours each saves. That becomes a candidate question: "Leave out <titles> to fit your <hours> — default: yes".
Only the planner edits items, through a revise pass. The skill fixes only mechanical errors (a broken link, a mistyped ID).

### 5. Conventions and builders
- **Conventions** (`docs/lab/conventions.md`): commands (build, test, run, and the profile's verification tools — from the stack decision for a new project; marked "available after <item title>" when no code exists yet) and only the rules a builder following defaults would get wrong, including one line per project-wide decision. For an ongoing project, extend the survey's draft.
- **Builder agents**: route each item to a role from its type profile's **Builder roles** (by `type_profile` and `files`); generate only the roles some item uses. For each role: `LAB render generated/agent --types <type> --stage <stage>` (prints it), fill every placeholder with project-specific commands, and write it once with Write to **`docs/lab/builders/<slug>-<role>.md`** — never to `.claude/` from this step. `/lab:build` installs them into `.claude/agents/` on its first run, where the owner can allow the write. When regenerating, Read the existing file first and keep its `<!-- keep -->` block.
- **CLAUDE.md**: write or replace only the block between `<!-- lab:begin -->` and `<!-- lab:end -->`: "This project is run with the lab. Where we are: `/lab`. Build items with `/lab:build`; never implement an item outside it. Never edit `docs/lab/` by hand; approved files change only through `/lab:change`. Conventions: `docs/lab/conventions.md`."
- `LAB team` must report 0 errors, then `LAB check`.

### 6. Questions
Keep at most 3, and only those that pass `interaction.md` §3.2 (only the owner knows; a wrong guess creates legal, money or irreversible risk), from:
- the architect's **Questions for the owner** — choices that spend money, lock the project in, or carry licence weight, and that the owner alone can settle; every other decision takes the architect's recommendation as an assumption;
- the cut to fit the time available (step 4);
- **risky items**, all in one question: "<n> items <do what, in plain words: take payments, touch customers' personal data, publish…>; build them with the rollback plans written in each? — default: yes". A "no" leaves those items in draft, out of this approval.

### 7. Challenge — once
Invoke `lab:challenger` (foreground):
> Mode: plan. Files: docs/lab/plan.md, docs/lab/items/, docs/lab/conventions.md, docs/lab/brief.md, docs/lab/assumptions.md, docs/lab/challenges.md. Types: <list>. Stage: <stage>. Return your report in your fixed output format.

### 8. End the step
Follow `step-procedure.md` steps 3–8.
- Summary lines: the solution in two lines, the number of items and hours against the time available, the first item, and the builders prepared.
- Fixes go in one architect revise pass (Solution, Decisions) and one planner revise pass (items, order), with the full list each.
- Files approved: `plan`, `conventions`, and every item (risky ones only if their question was answered yes).
- Closing line: `Reply "ok" to accept the defaults, apply the fixes, approve the plan and its <n> items and start building. Reply "ok, stop here" to approve without starting.`
- `--next "/lab:build — build <first item title>"`.

## Stop conditions
- The brief needs a change to make the plan work → that is an objection fix that reopens the brief (`step-procedure.md` step 6), never a silent edit.
- `LAB team` errors that cannot be fixed → report them in plain words; do not send the approval message.
