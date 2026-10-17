# AI LAB

AI LAB is a Claude Code plugin. It takes a project from a raw description to delivery through phases that you approve one by one. Along the way it writes Markdown artifacts into the project's repo (`docs/lab/`) and generates the project's own execution agents.

It works for SaaS products, processing pipelines (gen-AI generation such as ComfyUI or LLM batch jobs, data/ETL, media and document processing), digital products (printables, templates, e-books and print-on-demand books), business automations (for example an online shop run across Etsy, Amazon/KDP, Shopify or other channels) and existing codebases. The core stays the same for all of them. What changes is the **profile**, which sets vocabulary, required artifacts and quality criteria, and the **rigor tier** (Lite / Standard / Full), which sets how many artifacts are needed and how deep they go.

> **Status: `0.1.1`.** The whole lifecycle works, from `start` to `retrospective`, including brownfield onboarding, the generated team, delivery, change requests and release. It was dry-run end to end on an existing codebase (`tests/fixtures/brownfield-sales`). A Standard local multi-stage pipeline (speech-to-text, local LLM, image generation, PDF/EPUB) was dry-run through design, and the Full SaaS fixture through planning. See the [CHANGELOG](CHANGELOG.md) for known limitations. The design is in [docs/design/ai-lab-design.md](docs/design/ai-lab-design.md), and the dry-run reports are in [docs/notes/](docs/notes/).

---

## Prerequisites

| Need | Check |
|---|---|
| Claude Code 2.1.29x or later | `claude --version` |
| Git access to the private repo `issam2307/ai-lab` (SSH key on GitHub, or `gh auth login` followed by `gh auth setup-git`) | `git ls-remote git@github.com:issam2307/ai-lab.git` |
| Python 3.9 or later (used by the integrity checker) | `python3 --version` |
| The project is a git repository (acceptance diffs each work item against the commit it started from; `/ai-lab:start` offers `git init` if it is not) | `git status` |

---

## 1. Install in a new project

From the project's root folder:

```bash
# 1. Register the AI LAB marketplace for this project (written to .claude/settings.json)
claude plugin marketplace add issam2307/ai-lab --scope project

# 2. Install the plugin for this project
claude plugin install ai-lab@ai-lab --scope project

# 3. Commit the settings so the project remembers its plugin
git add .claude/settings.json && git commit -m "chore: enable AI LAB"
```

If git answers `The following paths are ignored by one of your .gitignore files: .claude/settings.json`, **do not use `git add -f`**. Projects usually ignore that file because it holds secrets, such as an MCP server's access token. Look at what it contains first:

- **You work alone on one machine:** skip step 3. Steps 1 and 2 already enabled AI LAB in your local copy of the file, and it works without being committed.
- **Collaborators or other machines should get AI LAB too:** move the secrets out first. For an MCP server, re-add it with `claude mcp add <name> --scope local -- <command…>`, which stores it in `~/.claude.json` outside the repo, then delete its block from `.claude/settings.json`. Once only `extraKnownMarketplaces` and `enabledPlugins` are left, remove the `.claude/settings.json` line from `.gitignore` and commit both files.

Then start Claude Code in the project and run:

```
/ai-lab:start
```

`start` asks a few questions: what you are building, which profile, which tier. It then creates `docs/lab/` and tells you the next command to run.

## 2. Install in an existing project

The commands are the same as in section 1. The difference is what `/ai-lab:start` does next. When it finds existing code, it switches to **onboarding** (`/ai-lab:onboard`):

1. You describe the next change you want to make.
2. AI LAB surveys the code, but only the areas that change touches. It records how to build, test and run the project, the conventions that differ from defaults, and the pitfalls it observed.
3. It shows you what it thinks the product does, and you confirm or correct it.
4. It writes a baseline (`onboarding.md`, `conventions.md`, a draft brief) and joins the normal lifecycle at Definition (for new capabilities) or at Planning (for small, clear changes).

It does not document the whole codebase.

## 3. On another machine, or for a collaborator

If `.claude/settings.json` is committed, it already declares the marketplace, but Claude Code does not download git-hosted plugins by itself. After cloning the project, run this once:

```bash
claude plugin install ai-lab@ai-lab --scope project
```

If the file is gitignored (see step 3 above), the clone doesn't include the marketplace, so run both commands from section 1: `marketplace add`, then `install`.

## 4. Optional: automatic lesson promotion

`/ai-lab:retrospective` can append lessons that concern AI LAB itself to `docs/lessons/inbox.md` in your local clone of this repo. To turn that on, tell the plugin where the clone is. The easiest way is during install, as part of step 2 of section 1:

```bash
claude plugin install ai-lab@ai-lab --scope project --config lab_repo_path=/home/issam/dev/AI-Lab
```

If the plugin is already installed, use this instead:

```bash
echo '{"lab_repo_path": "/home/issam/dev/AI-Lab"}' | claude plugin configure ai-lab@ai-lab --values-stdin
```

You can also set it in Claude Code with `/plugin configure ai-lab@ai-lab`.

Good to know:
- The value is saved in your **user** settings (`~/.claude/settings.json` → `pluginConfigs`), so you set it once per machine and every project uses it.
- `configure` only works while the plugin is installed in at least one place.
- Uninstalling the plugin from its **last** project erases the value, so set it again on the next install.
- Leave it empty if you prefer to copy lessons by hand.

---

## 5. Update

A new AI LAB release is published by bumping `version` in `plugins/ai-lab/.claude-plugin/plugin.json` and pushing. Installed copies don't change until the version changes.

In each project:

```bash
claude plugin marketplace update ai-lab
claude plugin update ai-lab@ai-lab --scope project
```

Restart Claude Code, or run `/reload-plugins` in an open session. If an update changes the artifact format, the CHANGELOG has a **Migration** section, and `/ai-lab:status` reports any artifact that no longer conforms. Approved artifacts are never failed for a section a newer template added (a `template-drift` warning only); they pick it up at their next change request.

If the CHANGELOG says the generated team changed, regenerate it in each project with `/ai-lab:generate-team` — it rewrites `.claude/agents/<project>-*.md` and the deliver skill and keeps your additions inside their `<!-- keep -->` blocks.

---

## 6. Daily usage

Each command below is a phase. Every phase ends with a **gate**: a one-page summary followed by a question you answer with Approve / Approve with changes / Reject. Nothing moves to the next phase without your approval, and agents never mark anything approved themselves.

| When | Command | What happens |
|---|---|---|
| Any time you're unsure | `/ai-lab:status` | Shows the current phase, what is blocked, integrity problems, and the one next command. |
| Start of a project | `/ai-lab:start` | Intake: mode, profiles and tier, then creates `docs/lab/`. |
| Is it worth building? | `/ai-lab:discover` | Short interview rounds, an adversarial challenge, kill criteria, and a go / no-go gate. |
| What exactly? | `/ai-lab:define` | Brief (goals, requirements, scope, non-goals, metrics), NFRs, compliance, cost and risks, followed by an audit. |
| How? | `/ai-lab:design` | Architecture, pipeline or process design, UX flows when relevant, ADRs, and a threat model at Full tier. |
| In what pieces? | `/ai-lab:plan` | Definition of Ready / Definition of Done, epics, and work items small enough for one agent session, each checked for readiness. |
| Is this item ready? | `/ai-lab:check-readiness [WI-nnn … \| jit WI-nnn \| start WI-nnn]` | Readiness review of items added or changed after planning, your approval, and the pre-start check (approved, nothing it relies on changed, dependencies accepted). |
| Who builds? | `/ai-lab:generate-team` | Writes the project's execution agents and a `/<project>-deliver` skill. |
| Build | `/<project>-deliver [WI-nnn]` | One item per run: just-in-time readiness check, the executor agent implements it (and, at Standard/Full, a verifier checks it), then an acceptance review that runs the item's checks and records evidence, then your accept/reject decision and an offer to commit. An interrupted item resumes; a rejected item is reworked from the acceptance findings. |
| Something changed | `/ai-lab:change-request` | Finds every affected artifact through IDs, edits them in place, and re-opens the right gates. |
| Accept | `/ai-lab:review-acceptance WI-nnn` | Called by the deliver skill; runs on its own to re-review a delivered item. |
| Ship | `/ai-lab:release-readiness [version] [MS-nn]` | Checks the scope is accepted with evidence and every requirement delivered or deferred, triages leftovers, writes the release note, runs the release gate and offers the git tag (never pushes). |
| Learn | `/ai-lab:retrospective` | Lessons, pruning of the generated agents, and promotion of lab-level lessons. |

A Lite project produces about seven files plus its work items. A Full project adds NFRs, a risk register, a design document, ADRs, a threat model and a release audit. The phase sequence is the same either way.

**Where things are** in your project:

- `docs/lab/state.md` holds the current phase and the gate log, which records every approval.
- `docs/lab/04-plan/items/` holds the work items. Each one is self-contained, with links to exactly the context its executor needs.
- `docs/lab/reviews/` and `docs/lab/evidence/` record reviews and the evidence produced at acceptance.

---

## 7. Uninstall

From the project's root:

```bash
claude plugin uninstall ai-lab@ai-lab --scope project
claude plugin marketplace remove ai-lab        # also removes it from .claude/settings.json
git commit -am "chore: remove AI LAB"
```

`docs/lab/` stays in your repo, because it is your project documentation. Delete it yourself if you don't want it.

The generated team also stays, and it calls `/ai-lab:*` skills that are no longer installed. Remove it unless you reinstall later:

```bash
rm .claude/agents/<project>-*.md
rm -r .claude/skills/<project>-deliver
# and delete the block between <!-- ai-lab:begin --> and <!-- ai-lab:end --> in CLAUDE.md
```

---

## Working on AI LAB itself

```bash
# Load the working copy in a session, no install needed
claude --plugin-dir ./plugins/ai-lab

# Validate manifests (marketplace + plugin)
claude plugin validate . --strict

# Integrity checker tests
python3 -m unittest discover -s tests/checker -v

# Checker on any project
python3 plugins/ai-lab/scripts/lab_check.py check            # run from the project root
python3 plugins/ai-lab/scripts/lab_check.py render brief --tier lite --profiles automation
```

Repository layout:

```
.claude-plugin/marketplace.json   marketplace "ai-lab" → ./plugins/ai-lab
plugins/ai-lab/                   the plugin (only this folder is installed)
  .claude-plugin/plugin.json
  agents/  skills/                13 skills, 7 agents
  templates/                      one per artifact type, with tier/profile blocks
  profiles/                       saas, processing-pipeline, digital-product, automation
  rules/                          artifact contract, tiers.json, gate procedure, sizing, questions, status, failures
  scripts/lab_check.py            integrity checker / renderer
docs/design/                      design document
docs/notes/                       research notes
docs/lessons/inbox.md             lessons promoted from projects
tests/                            checker tests, dry-run harness and fixtures (etsy-lite, saas-full, pipeline-standard, brownfield-sales; comfy-standard/v1 archived)
```
