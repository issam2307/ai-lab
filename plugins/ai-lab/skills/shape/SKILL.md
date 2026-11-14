---
name: shape
description: Step 1 (Shape) - turn the idea, or the next change of an ongoing project, into a brief - problem, who it is for, the first version, what is not in it, constraints, quality requirements from the project type's checklist, risks, and stop-if signs for a new idea - then one challenge and the owner's approval. Use after /lab has set up the project, when docs/lab/state.md is at step 1-shape, or when the owner asks to shape, scope, define or challenge the idea. Not for designing or splitting the work (use /lab:plan) or changing an approved brief (use /lab:change).
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git log *)
---

# Lab — Shape (step 1 of 4)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/interaction.md` governs every message. The step ends with `step-procedure.md`. Also `failure-behavior.md`, `artifact-contract.md` (§8).
Shell: one command per Bash call — never `&&`, `;`, `|`, loops or `sed -i`; list and read files with Glob / Grep / Read, change them with Edit / Write. Compound commands are refused and cost a retry.
Profile: `docs/lab/state.md` → `types`, `stage`. Read `${CLAUDE_PLUGIN_ROOT}/profiles/<type>.md` for each type, and the stage's section of `profiles/stages.md`. Use the profile's `user_word` in messages.

## Requires
`docs/lab/state.md` at `step: 1-shape`. Otherwise stop with the `BLOCKED` report: no lab → `/lab`; a later step → `/lab:change`.

## Procedure

### 1. Open or resume
`LAB summary`. Render the brief if it is missing: `LAB render brief --types <list> --stage <stage> --out docs/lab/brief.md`.
If the brief is a draft and `challenges.md` already holds open step-1 objections, the message was sent and this run is the owner's reply: go to `step-procedure.md` step 6.

### 2. Gather evidence
Fill one **Evidence** row per source, and answer each of the profile's **Shape prompts** from these sources or with an assumption. Shape prompts are never asked as a list.
- **The description** — copied verbatim into **Starting point**, with the types and stage setup assumed.
- **The repository** — README, docs, TODOs; for an ongoing project, `conventions.md` and the survey.
- **Outside facts** the checklist needs (platform terms, fees, licences, laws) — looked up on the official source with WebSearch / WebFetch and cited. When a lookup fails, the fact goes in as an **unverified** row in `assumptions.md`, with "check before Plan" or the item it would block.

**Extension point — new evidence sources.** A future source (user research, for example) plugs in here as one more bullet: it adds rows to **Evidence** and may add assumptions. Nothing else in this skill changes. No other source exists yet.

### 3. Draft the whole brief before asking anything
Use `LAB next-id <PREFIX> [<PREFIX> …]` for every new ID.
- **Problem and value**; **Goals** (1–4 outcomes, each with a measure and a target).
- **Who it is for.**
- **First version** — requirements, one behaviour each, written as what and not how, must or should, each citing a goal. For an ongoing project: the next change only.
- **Not now** — everything left out, with the reason.
- **Constraints** — budget, deadline, platforms already chosen, the owner's hours per week.
- **Quality requirements** — walk every line of every active type's **Checklist**. Each line becomes a measurable requirement, a constraint, a risk, or one "not relevant — <reason>" line.
- **Risks**, each with a response.
- **Stop if** (new idea) — 2–3 measurable, dated signs. **Must not change** (ongoing project) — from the survey, each with file evidence.

Every value no source gives is an assumption, cited inline as `(A-nnn)` and logged.

### 4. Questions
At most 3, counting the setup question if one was asked (`interaction.md` §3).
1. **Always first — existing material:** "What existing material goes into this — content, data, code, images or other assets, accounts — and who owns each piece, including anything made by someone else? — default: <what the description says, or: only material you made yourself>". Each piece the owner names becomes an Evidence row; any third-party piece becomes a risk with its terms looked up (or logged as unverified) before the item that uses it.
2. **Always second — stop rule:** "What would make you stop? — default: <the stop-if sign you propose>". The owner's answer goes into **Stop if** in their own words, ahead of the signs you proposed. For an ongoing project: "What would make you drop or roll back this change?"
3. **A third question only if it passes `interaction.md` §3.2**: only the owner knows it, and a wrong guess creates legal, money or irreversible risk. Never ask what the description implies (the language, the audience, the platforms it names) or what can be looked up.

### 5. Challenge — once
Invoke `lab:challenger` (Agent tool, foreground):
> Mode: shape. Files: docs/lab/brief.md, docs/lab/assumptions.md, docs/lab/challenges.md<, docs/lab/conventions.md for an ongoing project>. Types: <list>. Stage: <stage>. Return your report in your fixed output format.

If the challenger recommends not building, objection 1 says so, and its fix is the narrowest version that tests the riskiest assumption. Add a line before the closing line: `Reply "stop" to end the project here.`

### 6. End the step
Follow `step-procedure.md` steps 3–8.
- Files approved: `brief`.
- Closing line: `Reply "ok" to accept the defaults, apply the fixes, approve the brief and start planning. Reply "ok, stop here" to approve without starting.`
- `--next "/lab:plan — design the solution and split it into items"`.

## Stop conditions
- The owner says stop or redo → `step-procedure.md` step 8.
- `LAB approve` refuses the brief (a placeholder or a check error) → fix it and approve again; never edit a status by hand.
