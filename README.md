# AI LAB

AI LAB is a Claude Code plugin (named `lab`) that takes a project from an idea, or from its next change, to a release in four steps: **Shape → Plan → Build → Ship**. It writes its files into the project's repo (`docs/lab/`) and generates the project's own builder agents.

It is made for a solo founder or a small team. It stays rigorous in the files and brief in the conversation:
- every message starts with where you are: `Step 2 of 4 · Plan · Deciding: …`;
- at most **3 questions per step**, each with a default — reply **"ok"** to accept them all;
- missing information becomes a logged **assumption**, not a question;
- **one challenge per step**: at most 3 objections, ranked, each with a fix — reply **"noted, continue"** to any, and it is never raised again;
- anything touching **legal, money, data loss, something irreversible or your own stop rule** is always rated high and always shown, never only logged (the checker refuses it otherwise);
- the challenger answers every line of its universal checklist and of your type's checklist in the log, so no line is skipped silently;
- nothing that cannot be taken back (spending, publishing, deleting, tagging) happens on a default.

A **project profile**, set by `/lab`, adapts the checklists and the wording: the **type** (`saas`, `game`, `digital-product`, `automation`, `other`, one or two of them) and the **stage** (`new` idea or `ongoing` project).

> **Status: `0.2.0`.** Quick mode only. Deep mode is deferred ([docs/deferred.md](docs/deferred.md)). The usability audit behind this version is [AUDIT.md](AUDIT.md); the [CHANGELOG](CHANGELOG.md) lists what changed from 0.1 and how to migrate.

---

## Prerequisites

| Need | Check |
|---|---|
| Claude Code 2.1.29x or later | `claude --version` |
| Git access to the private repo `issam2307/ai-lab` (SSH key on GitHub, or `gh auth login` then `gh auth setup-git`) | `git ls-remote git@github.com:issam2307/ai-lab.git` |
| Python 3.9 or later (the integrity checker) | `python3 --version` |
| The project is a git repository (`/lab` runs `git init` if not) | `git status` |

## 1. Install in a project

From the project's root folder:

```bash
claude plugin marketplace add issam2307/ai-lab --scope project
claude plugin install lab@ai-lab --scope project
git add .claude/settings.json && git commit -m "chore: enable AI LAB"
```

If git says `.claude/settings.json` is ignored, **do not use `git add -f`**: that file often holds secrets. Working alone on one machine, skip the commit. Otherwise move the secrets out first (for an MCP server: `claude mcp add <name> --scope local -- <command…>`), then un-ignore and commit the file.

Then start Claude Code in the project and run:

```
/lab
```

`/lab` works out whether this is a new idea or an ongoing project, picks the type, and goes straight into Shape. On an ongoing project it first surveys only the code the next change touches and runs the build and tests once.

**On another machine**: after cloning, run `claude plugin install lab@ai-lab --scope project` (plus `marketplace add` if `.claude/settings.json` is not committed).

## 2. Daily use

| Command | Step | What happens |
|---|---|---|
| `/lab` | any | Sets the lab up, or says where you are and continues on "ok". `/lab status` only reports. |
| `/lab:shape` | 1 of 4 | The brief: problem, who it is for, the first version, what is not in it, constraints, quality requirements from the type's checklist, risks, and stop-if signs for a new idea. |
| `/lab:plan` | 2 of 4 | The solution and its decisions, the done rules, items small enough for one builder session (with hours against your time), the conventions and the builder agents. |
| `/lab:build [item \| ship]` | 3 and 4 of 4 | One item at a time: the builder implements it, the lab runs every check itself and records the evidence, the acceptance checker judges it, "ok" accepts and commits, then the next item starts. When all items are accepted: release checks, release notes and lessons. A git tag only on an explicit yes. |
| `/lab:change [what]` | any | Changes something already approved — brief, plan, item, type or stage — through its impact, one challenge and one approval. |

**Where things are**, in `docs/lab/`: `state.md` (step and the approval log with your words), `brief.md`, `plan.md`, `items/`, `evidence/`, `assumptions.md` (everything assumed instead of asked), `challenges.md` (every objection, its category and what you answered, plus the checklist coverage rows), `deferred.md`, `lessons.md`. Plan prepares the project's builder agents in `docs/lab/builders/`; the first `/lab:build` installs them into `.claude/agents/` (allow the write when Claude Code asks).

## 3. Optional: lesson promotion

At Ship, lessons about the lab itself can be appended to `docs/lessons/inbox.md` in your local clone of this repo:

```bash
claude plugin install lab@ai-lab --scope project --config lab_repo_path=/path/to/your/ai-lab/clone
# or, once installed:
echo '{"lab_repo_path": "/path/to/your/ai-lab/clone"}' | claude plugin configure lab@ai-lab --values-stdin
```

The value lives in your user settings (`pluginConfigs`). Leave it empty to copy lessons by hand.

## 4. Update

A release is published by bumping `version` in `plugins/ai-lab/.claude-plugin/plugin.json` and pushing. In each project:

```bash
claude plugin marketplace update ai-lab
claude plugin update lab@ai-lab --scope project
```

Then restart Claude Code or run `/reload-plugins`. **0.1 → 0.2** renames the plugin (`ai-lab` → `lab`) and changes the file layout: see the CHANGELOG's Migration section.

## 5. Uninstall

```bash
claude plugin uninstall lab@ai-lab --scope project
claude plugin marketplace remove ai-lab
```

`docs/lab/` stays: it is your project documentation. Remove the generated builders (`.claude/agents/<project>-*.md`) and the block between `<!-- lab:begin -->` and `<!-- lab:end -->` in `CLAUDE.md` unless you reinstall.

---

## Working on AI LAB itself

```bash
claude --plugin-dir ./plugins/ai-lab                         # load the working copy, no install
claude plugin validate . --strict                            # manifests
python3 -m unittest discover -s tests/checker -v             # checker and plugin-structure tests
python3 tests/checker/build_fixture.py                        # rebuild the checker's valid fixture
python3 plugins/ai-lab/scripts/lab_check.py check            # checker, from a project root
python3 plugins/ai-lab/scripts/lab_check.py render brief --types automation --stage new
python3 tests/dryrun/drive.py --workdir DIR --message-file MSG --log LOG.md     # one turn of a headless dry run
python3 tests/dryrun/headers.py tests/fixtures/<fixture>/dryrun-log.md          # every reply starts with the step header
python3 tests/dryrun/replay_challenger.py --fixture tests/fixtures/<fixture> --mode shape --workdir DIR   # challenger only
```

Dry-run reports: [REPORT.md](REPORT.md) (0.2 vs 0.1), [REPORT-2.md](REPORT-2.md), [REPORT-3.md](REPORT-3.md), [REPORT-4.md](REPORT-4.md).

```
.claude-plugin/marketplace.json   marketplace "ai-lab" → plugin "lab" in ./plugins/ai-lab
plugins/ai-lab/                   the plugin (only this folder is installed)
  skills/                         lab, shape, plan, build, change
  agents/                         challenger, solution-architect, backlog-planner, acceptance-reviewer, codebase-analyst
  rules/                          interaction (every message), step procedure, file contract, steps.json, sizing, status, failures
  profiles/                       saas, game, digital-product, automation, other, stages
  templates/                      one per file type, with type/stage blocks
  scripts/lab_check.py            integrity checker and renderer
docs/                             design notes, dry-run reports, deferred work, lessons inbox
tests/                            checker tests, dry-run harness and fixtures
```
