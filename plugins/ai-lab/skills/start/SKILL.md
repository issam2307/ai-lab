---
name: start
description: Start AI LAB in the current project - the single entry point. Detects greenfield vs. existing code, chooses the project profile(s) and rigor tier with the owner, and creates docs/lab/ (state file, intake). Use when the owner asks to start, set up, initialize or begin AI LAB, or describes a new project to run through the lab. Do not use when docs/lab/state.md already exists (use /ai-lab:status), to change tier or profiles later (use /ai-lab:change-request), or for brownfield onboarding itself (start hands off to /ai-lab:onboard).
argument-hint: "[project description]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git log *) Bash(git rev-parse *)
---

# AI LAB — start (Phase 0: intake)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — always type this command unquoted, exactly as written, so its pre-approved permission matches.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — follow `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8: read with Read/Glob/Grep, edit with Write/Edit, Bash only for `LAB` and `git log`).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | must **not** exist |
| Project description | `$ARGUMENTS`, or asked in step 2 |

If `docs/lab/state.md` exists: reply "AI LAB is already set up here — run `/ai-lab:status`." and stop. Write nothing.

## Procedure

1. **Detect the mode — do not ask.** Use Glob (`**/*`, ignoring `.git/`) and Read, plus the single Bash command `git log --oneline -n 20`:
   - *Brownfield* if the project contains source code or build manifests outside `docs/` and `.claude/` (e.g. `package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, `*.csproj`, `composer.json`, `src/`, `app/`, ComfyUI workflow `*.json`, automation exports such as n8n/Make JSON).
   - *Greenfield* otherwise (an empty repo, or only README/docs/licence).
   - Note the evidence (paths found, commit count) for the intake.
   - **Not a git repository** (`git log` fails with "not a git repository"): AI LAB needs git — acceptance reviews diff each item against the commit it started from. Ask one decision question: *Initialise git here (Recommended)* · *Stop — I'll set up the repository myself*. On *Initialise*, run `git init` (the owner confirms the command) and continue; on *Stop*, write nothing.
2. **Get the description.** Use `$ARGUMENTS` if given. Otherwise ask one free-text question: "Describe the project in a few sentences: what it is, for whom, and why now." If the description does not say what, for whom, and why, ask for exactly the missing parts in one follow-up.
3. **Infer profiles and tier.** Read the front-matter and first paragraph of every file in `${CLAUDE_PLUGIN_ROOT}/profiles/`. Pick every profile whose scope matches (combinations are allowed). Infer the tier:
   - **Full** if any: handles money (payments, refunds, charges, automated pricing), personal data of people other than the owner, customers at scale (public product, > ~1 000 users), a regulated domain (finance, insurance, health, employment), or irreversible actions with high cost.
   - **Lite** if all: internal or small, reversible, no personal data of others, no money movement, about two weeks of work or less.
   - **Standard** otherwise.
   Write down which criteria fired — the owner sees them.
4. **Confirm with the owner** — one `AskUserQuestion` call, at most 3 questions:
   - Profiles (multiSelect; inferred ones listed first and marked Recommended).
   - Tier (inferred tier first, "(Recommended)", the description cites the criteria that fired; the other tiers say what changes).
   - Project slug (kebab-case; inferred slug first).
   State the mode and its evidence in the question text; ask about it only if the evidence is ambiguous.
5. **Create the lab.** Today's date is the `last_updated` value everywhere.
   ```
   LAB render state --tier <tier> --profiles <p1,p2> --out docs/lab/state.md
   LAB render intake --tier <tier> --profiles <p1,p2> --out docs/lab/00-intake/intake.md
   LAB render deferred --tier <tier> --profiles <p1,p2> --out docs/lab/deferred.md
   LAB render lessons --tier <tier> --profiles <p1,p2> --out docs/lab/lessons.md
   ```
   Fill every placeholder: state front-matter (`project`, `mode`, `tier`, `profiles`, `phase: 0-intake`, `next_action`), intake (description verbatim, classification table with evidence, tier rationale, known constraints the owner mentioned). Remove the `{{project name}}` placeholders in the titles of `deferred.md` and `lessons.md`.
6. **Brownfield branch.** If the mode is brownfield: keep `phase_status: in-progress`, set `next_action: "/ai-lab:onboard — survey the code scoped to your next change"`, run `LAB check`, tell the owner what was created and that onboarding comes next, and stop. GATE-0 runs at the end of onboarding.
7. **GATE-0 (greenfield).** Follow `gate-procedure.md`. There are no reviewers at this gate. The gate summary (`docs/lab/reviews/gate-0-intake-1.md`) lists mode, profiles, tier with the criteria that fired, and what the tier implies (which artifacts the next phases will require — read `${CLAUDE_PLUGIN_ROOT}/rules/tiers.json`).
   Open it with `LAB open-gate GATE-0 --artifacts intake`. Record the answer with `LAB gate GATE-0 … --next-phase 1-discovery --next-action "/ai-lab:discover — interview and challenge the idea"`.
8. **Report** in at most 6 lines: what was created, the tier and why, the next command.

## Output contract
| File | Status after approval |
|---|---|
| `docs/lab/state.md` | phase `1-discovery` (greenfield) or `0-intake` (brownfield) |
| `docs/lab/00-intake/intake.md` | `approved` 1.0 (greenfield) / `draft` (brownfield) |
| `docs/lab/deferred.md`, `docs/lab/lessons.md` | logs, empty tables |
| `docs/lab/reviews/gate-0-intake-1.md` | record (greenfield) |

## Stop conditions
- `state.md` already exists → stop immediately, nothing written.
- The owner rejects GATE-0 → `LAB gate GATE-0 --decision rejected … --next-action "edit docs/lab/00-intake/intake.md, or delete docs/lab/ and rerun /ai-lab:start"`; stop.
- `LAB check` reports errors you cannot fix in the files you own → report them, leave `phase_status: in-progress`; stop.
