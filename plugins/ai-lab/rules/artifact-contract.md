# File contract

The format of everything the lab writes in a project. `scripts/lab_check.py` enforces it; skills and agents cite it instead of restating it.

## 1. Layout

```
docs/lab/
├── state.md                 type: state        — step, types, stage, next action, approval log
├── assumptions.md           type: log          — assumptions and unverified outside facts
├── challenges.md            type: log          — every objection raised, and what happened to it
├── deferred.md              type: log          — out-of-scope findings
├── lessons.md               type: log          — lessons from shipping
├── brief.md                 type: brief        — step 1 (Shape)
├── conventions.md           type: conventions  — commands and rules for builders (drafted by /lab for an ongoing project; approved in Plan)
├── plan.md                  type: plan         — step 2: solution, decisions, done rules, shared rules, item order, coverage
├── items/WI-nnn-<slug>.md   type: item
├── builders/<slug>-<role>.md            — the project's builder agents, prepared by Plan, installed into .claude/agents/ by /lab:build (not lab files: no lab front-matter)
├── evidence/WI-nnn-<n>.md   type: evidence     — record: checks run and the acceptance verdict, one per attempt
├── changes/CR-nnn-<slug>.md type: change
└── release-<version>.md     type: release      — step 4 (Ship)
```

Required files per step and stage: `rules/steps.json`.

## 2. Front-matter

Every file starts with a YAML front-matter block. Only this subset is allowed: `key: value`, inline lists `[a, b]`, quoted strings. No nesting, no multi-line values.

**Lifecycle files** (`brief`, `conventions`, `plan`, `item`, `change`, `release`):

| Key | Rule |
|---|---|
| `id` | Stable, unique, never reused: the type name for single files (`brief`, `plan`); a numbered ID for repeated ones (`WI-004`, `CR-001`, `release-1.2.0`). |
| `type` | One of the types in §1. |
| `status` | `draft` → `approved` → `superseded`. See `rules/status-rules.md`. |
| `version` | `MAJOR.MINOR`. Starts `0.1`; becomes `1.0` at first approval; reopening an approved file bumps MAJOR. |
| `depends_on` | IDs this file was derived from. |
| `last_updated` | `YYYY-MM-DD`. |

**Items** add: `type_profile` (one of the project's types), `traces` (≥ 1 `R-nnn` or `Q-nn`), `kind` (`new` · `modify` · `fix`), `execution` (`todo` · `in-progress` · `delivered` · `accepted` · `rejected`), `risk_flags` (subset of `irreversible`, `personal-data`, `money`, `external-party`, `wide-footprint`), `files` (paths), `size` (`S` · `M`), `hours` (estimate).

**Evidence records**: `id`, `type: evidence`, `subject` (the item ID), `verdict` (`pending` · `accepted` · `rejected`), `date`. Append-only, no `status`.

**Logs** (`state` excepted): `type: log` only.

## 3. Inline IDs

| Prefix | Defined in | Must reference |
|---|---|---|
| `G-nn` goal | brief | — |
| `R-nnn` requirement | brief | `G` |
| `Q-nn` quality requirement | brief | `G` or `C` |
| `C-nn` constraint | brief | — |
| `S-nn` stop-if | brief (stage `new`) | — |
| `K-nn` risk | brief | — |
| `D-nn` decision | plan | `R`, `Q` or `C` |
| `DONE-n` done rule | plan | — |
| `A-nnn` assumption | assumptions | — |
| `O-nnn` objection | challenges | — |

A definition is the first cell of a table row (`| R-004 | … |`) or the start of a heading (`### D-02 …`). Everything else is a reference. IDs live in files only: messages to the owner use titles (`interaction.md` §8).

## 4. Links

Cross-file references use IDs or relative Markdown links with anchors (`[data](plan.md#data)`). Anchors follow GitHub slug rules. Every link to a `.md` file inside `docs/lab/` must resolve, anchor included.

## 5. Templates

Templates live in `${CLAUDE_PLUGIN_ROOT}/templates/` and are instantiated only with:

```
python3 "<plugin root>/scripts/lab_check.py" render <template> --types <t1,t2> --stage <new|ongoing> [--out <path>]
```

| Marker | Meaning |
|---|---|
| `<!-- type: saas game -->` … `<!-- /type -->` | Kept only if one of the listed types is active. |
| `<!-- stage: new -->` … `<!-- /stage -->` | Kept only for that stage. |
| `<!-- budget: 80 -->` | Line budget (warning above it). Removed at render. |
| `<!-- optional -->` on the line after a `##` heading | Section may stay empty. Every other `##` section must have content. |
| `{{…}}` | Placeholder. Must be gone before approval. |
| `<!-- … -->` (other) | Writing guidance; ignored by checks. |

## 6. Missing information

There are no "needs clarification" markers. A gap becomes an assumption (`A-nnn` in `assumptions.md`, cited where it is used, e.g. "12 orders a day (A-004)"), or, for an outside fact that could not be verified, an **unverified** row naming the item or step that must check it first (`interaction.md` §4, `failure-behavior.md`).

## 7. State file

```yaml
---
type: state
schema_version: 2
lab_version: 0.2.0
project: <slug>
types: [<type>, …]          # one or two of: saas, game, digital-product, automation, other
stage: new | ongoing
mode: quick
step: 1-shape | 2-plan | 3-build | 4-ship
step_status: in-progress | done
next_action: "<one command — one reason>"
last_updated: YYYY-MM-DD
---
```

Body: `## Approvals`, append-only: `| Step | Date | Decision | Files (id@version) | Owner's words |`. Decision is `approved`, `rejected`, `stopped`, `accepted` (item), `rejected-item`, `reopened` (change) or `changed` (type or stage change). Rows are appended only by `lab_check.py approve`, `accept-item` and `reopen`.

## 8. Working with files

- **Read** with Read / Glob / Grep. **Write and edit** with Write / Edit. Never `cat`, `ls`, `find` or `sed` on lab files.
- **Bash** only for `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py …` (typed unquoted) and read-only `git log` / `git diff` / `git status`. Exceptions, each with the owner's permission prompt: `/lab` runs the project's build and test commands once (ongoing project) and may run `git init`; `/lab:build` runs the verification commands an approved item names, `git add` / `git commit` after an accepted item, and `git tag -a` only on an explicit yes; builder agents run their item's commands.
- **One command per Bash call.** No `;`, `&&`, `|`, `cd …`, loops, heredocs, shell variables or `sed -i`. Run from the project root. Several things to look at → several calls, or Glob / Grep / Read.
- **Read scope.** Only the project and the plugin's files. Never session transcripts, tool-result caches or logs under `~/.claude/`, nor any test-harness log.
- **Only lab agents.** Skills invoke only `lab:<name>` agents and the project's generated `<slug>-<role>` agents. Never `fork`, `general-purpose` or a global agent.
- **Agents run in the foreground**, and the skill waits for each report.
- **Front-matter** changes go through `lab_check.py set`; approval goes through `lab_check.py approve` only.
