# Phase 0 findings: platform verification and prior art

Date: 2026-10-16. Sources were read live on that date. Doc pages are under `https://code.claude.com/docs/en/` and are cited by path.

## 1. Claude Code plugin format (verified)

| Topic | Fact | Source |
|---|---|---|
| Manifest | Lives at `.claude-plugin/plugin.json`. Only `name` (kebab-case) is required. Useful optional fields: `version`, `description`, `author{name}`, `repository`, `license`, `keywords`. Names starting `claude-`, `anthropic-` or `cc-plugin-` are reserved. | plugins/manifest-reference |
| Layout | `skills/<name>/SKILL.md`, `agents/*.md`, `hooks/hooks.json`, `.mcp.json`, `bin/`, and `commands/*.md` (legacy; "prefer skills/"). Every component sits at the plugin root, outside `.claude-plugin/`. A `CLAUDE.md` at the plugin root is **not loaded**. | plugins/manifest-reference, plugins/components |
| Skills = commands | Skills and commands are now one mechanism; `skills/x/SKILL.md` creates `/x`. A skill folder can carry supporting files, referenced through `${CLAUDE_SKILL_DIR}`. Keep `SKILL.md` under 500 lines. | skills |
| Path variables | `${CLAUDE_PLUGIN_ROOT}` (the installed version's directory, which changes on every update), `${CLAUDE_PLUGIN_DATA}` (survives updates), `${CLAUDE_PROJECT_DIR}`. They expand in skill and agent bodies and in hook commands, but are **not** set inside Bash-tool commands. | plugins/manifest-reference |
| Marketplace | Lives at `.claude-plugin/marketplace.json` and needs `name`, `owner{name}` and `plugins[]{name, source}`. A source can be a relative path, `github`, a git URL, `git-subdir`, npm, or an archive. One repo can hold both the marketplace and the plugin. | plugins/marketplace-reference |
| Install | `claude plugin marketplace add <owner/repo or path> [--scope user\|project\|local]`, then `claude plugin install ai-lab@<mkt> [-s scope]`. Other commands: `update`, `enable`, `disable`, `uninstall`, `marketplace update`. `/reload-plugins` applies changes without a restart. | plugins/cli-reference |
| Private repo | Uses your own non-interactive git credentials and tries SSH first. Your `gh` is set to SSH, so this works as-is. | plugins/host-marketplace |
| Versioning | `version` in `plugin.json` pins installs: users get new content **only on a version bump**. Without a version, installs track the commit SHA. Set the version in one place only. Auto-update is off by default for third-party marketplaces. | plugins/loading |
| Project sharing | A committed `.claude/settings.json` holds `extraKnownMarketplaces` and `enabledPlugins`. A git-sourced plugin is **not auto-fetched**, so each machine runs `install` once. | plugins/loading, plugins/host-marketplace |
| Namespacing | Plugin skills become `/ai-lab:<skill>` and plugin agents `ai-lab:<agent>`. They never clash with local skills. On agent-name collisions, plugin agents have the **lowest** precedence (managed > CLI > project > user > plugin). | plugins/components, sub-agents |
| Skill frontmatter | `name`, `description`, `when_to_use` (description plus when_to_use is cut at 1,536 chars), `argument-hint`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `model`, `effort`, `context: fork`, `agent`, `paths`, `hooks`. | skills |
| Agent frontmatter | `name` and `description` are required. Optional: `tools`, `disallowedTools`, `model`, `effort`, `maxTurns`, `skills`, `memory`, `color`, `isolation`, `background`. **Plugin agents ignore `permissionMode`, `hooks`, `mcpServers` and `initialPrompt`.** | sub-agents, plugins/components |
| Nesting | Subagents **can** spawn subagents, up to 3 levels by default. | sub-agents |
| Hooks | `hooks/hooks.json` must use the `{"hooks": {...}}` wrapper. Plugin hooks fire whenever the plugin is enabled, in every project. | hooks, plugins/components |
| Dev loop | `claude plugin validate <path> [--strict]`. `claude --plugin-dir ./plugins/ai-lab` loads the plugin for one session. A marketplace added from a local path loads in place, with no version bump needed. | plugins/cli-reference |

Not fully verified: the agent and skill field tables came from truncated page fetches, and I didn't read the Settings page directly. I'll re-check exact field names in Phase 2 by running `claude plugin validate --strict`.

### What this means for AI LAB
1. **Layout:** the repo is the marketplace, and the plugin lives in `plugins/ai-lab/`. Using a source of `"."` would copy `docs/design/` and `tests/fixtures/` into every install.
2. **Shared templates:** templates and profiles sit once at `plugins/ai-lab/templates/` and `profiles/`. Skills and agents reference them as `${CLAUDE_PLUGIN_ROOT}/...`, which expands in their bodies, so nothing is duplicated.
3. **Drop the `lab-` prefix.** The namespace already supplies it: `/ai-lab:start` and `/ai-lab:status`, not `/ai-lab:lab-start`.
4. **No commands folder, skills only.** Skills with side effects or gates (start, change-request, release-readiness) get `disable-model-invocation: true`, so they only run when you call them explicitly. That also saves description budget.
5. **Reviewers stay read-only through `tools:`.** That is the only enforcement available to plugin agents, because `permissionMode` and `hooks` are ignored.
6. **Generated execution agents go into the target project's `.claude/agents/`.** Project agents outrank plugin agents, which is what we want.
7. **No plugin hooks in 0.1.0.** A hook would fire in every project where the plugin is enabled. The integrity check (see 3.3) runs from skills instead.
8. **`${CLAUDE_PLUGIN_ROOT}` is unavailable inside Bash.** So a skill that runs a script passes it the expanded path from the skill body.
9. **Updates need a version bump in `plugin.json`.** That matches the brief's "updated by version bump".

## 2. Prior art (BMAD v6.12.4, Spec Kit v1.2.0, OpenSpec v1.14.2, Kiro)

| Framework | Core idea | Main criticism |
|---|---|---|
| BMAD-METHOD | Persona agents (moving to skills), four planning paths sized by scope, a Build of about 500 LOC, a readiness gate returning PASS/CONCERNS/FAIL, `correct-course`, and a minimal project context for brownfield | Ceremony and onboarding cost (#555), token cost of re-reading files (#511), install churn between versions |
| Spec Kit | constitution, specify, clarify, plan, tasks, analyze, implement; `[NEEDS CLARIFICATION]` markers; checklists as "unit tests for English" | "Illusion of work" (#75), markdown overload (Böckeler, martinfowler.com), alignment by grep breaking traceability (#4164), specs hard to update (#1191) |
| OpenSpec | Living `specs/` plus per-change delta proposals (ADDED/MODIFIED/REMOVED), merged when archived; brownfield-first | No check between review and implementation (#783, #381) |
| Kiro | EARS requirements, design, tasks; bugfix specs record current, expected and unchanged behavior | Heavy process for small changes ("a sledgehammer to crack a nut") |

### Borrow
- **Clarify discipline (Spec Kit):** at most 5 questions per round, one at a time, multiple choice with a recommended option and a "why it matters" line, ranked by impact × uncertainty. Unresolved points become `[NEEDS CLARIFICATION]` markers that block the gate. This becomes the rule set for `discovery-interview`.
- **Readiness test (BMAD):** "Could an executor implement this without inventing a decision nothing records?" The verdict is PASS, CONCERNS or FAIL, and every finding names the skill that fixes it.
- **A concrete size limit (BMAD):** about 500 changed lines and a handful of files per work item, plus a profile equivalent for work that isn't code.
- **Per-item routing (BMAD):** intent gaps, irreversible actions and footprint escalate a single item's rigor, so a Lite project can still contain one risky item that gets Full treatment.
- **Requirement-quality checklist (Spec Kit):** applied to the brief and NFRs before design starts.
- **Current, expected and unchanged behavior (Kiro):** the template for brownfield and bugfix work items. The "unchanged" part doubles as a regression contract.
- **Humans close items; agents never do.** Findings outside an item's scope go to a deferred log instead of being fixed on the spot.

### Avoid
- **Named personas and menus.** They add ceremony without changing the output. Agents are named by job.
- **One artifact set for every size.** This is the most common complaint across all four frameworks. Lite must stay a single file plus the state file, and every template gets a line budget.
- **Documenting what the code already says.** BMAD dropped `document-project` after finding about +20% cost with no measurable gain.
- **Traceability by grep or by LLM recall.** Stable IDs in front-matter, checked by a script.
- **A new branch or new spec for every edit.** Change requests edit the live artifacts and bump their versions.

### Where AI LAB differs deliberately
1. **Not code-only.** The definition of done depends on the profile. Gen-AI items are done when a pinned seed, workflow JSON and model hashes re-run and reproduce the result. E-commerce items are done when the listing, policy and fulfillment checks pass. None of the four frameworks handles this.
2. **A mandatory evidence-based acceptance gate.** Every Given/When/Then maps to evidence: a test, a run log or an artifact. This answers the OpenSpec #381 and #783 gap.
3. **A mechanical integrity check.** A small script validates front-matter, IDs, `depends_on`, orphans, unresolved markers and the status rules. Spec Kit's `analyze` only sees what the model happened to load.
4. **A one-page gate summary per phase.** You review decisions, open questions and risks, with links to the detail, instead of a pile of markdown.
5. **Lean generated agents.** They carry only intent, conventions, real pitfalls and the DoR/DoD, never repository tours. They are pruned at retrospectives.

## 3. Where I disagree with the brief

1. **Brownfield onboarding should not reverse-engineer the whole codebase into artifacts.** Prior art shows that costs a lot and pays off little. Instead, onboarding should capture intent (an inferred brief, confirmed by you), conventions, observed pitfalls, and a current-behavior baseline **only for the areas the next work items touch**. This narrows item 8 of "What AI LAB must do".
2. **The component list overlaps.** Here is a preview of what I'll argue in Phase 1 (not decided yet):
   - `write-brief` and `define-nfr-and-risks` overlap on scope and constraints, so they are candidates to merge into one `define` skill with an NFR and risk section that grows with the tier.
   - `ux-designer` may fold into `solution-architect` as a profile-triggered section.
   - `check-readiness` likely belongs inside `plan-backlog` and also runs on its own before each item.
   - The likely target is 5 agents and about 11 skills.
3. **A script for the integrity check.** The brief doesn't mention scripts, but without one the "hard rules checked by a reviewer" depend on LLM attention. See Q2.
4. **Change requests:** OpenSpec's delta-and-merge model is elegant but adds a second artifact tree. I recommend editing artifacts in place: bump `version`, set the affected items back to `in-review`, and keep a CR file that lists the impacted IDs.

## 4. Open questions

- **Q1. Coexistence with your global agents.** `~/.claude/agents/` already defines `challenger`, `architect`, `planner`, `reviewer`, `tester` and an `orchestrator`. They overlap with AI LAB's agents, and auto-routing could pick the wrong one.
  - **Recommended:** AI LAB skills always invoke their agents by full name (`ai-lab:idea-challenger`), and you keep the global ones for projects without AI LAB.
  - The alternative is that AI LAB replaces them over time.
  - Separately, your `~/.claude/AGENTS.md` says subagents can't call subagents. That is outdated now (3 levels by default); I can fix that line if you want.
- **Q2. Runtime for the integrity script.**
  - **Recommended: Python 3, standard library only, plus a tiny YAML front-matter parser.** It's available on almost every machine.
  - Other options are Node, or no script with LLM-only checks.
- **Q3.** Do you accept the narrower brownfield scope from 3.1?
- **Q4.** Is the layout in 1.1 fine? The repo becomes the marketplace `ai-lab`, the plugin sits at `plugins/ai-lab/`, and you install it with `claude plugin marketplace add issam2307/ai-lab`.

## 5. Owner decisions (2026-10-16)

- Q1: AI LAB skills invoke their agents by full name (`ai-lab:<agent>`); global agents stay for non-AI-LAB projects. Additional rule from the owner: **only the main-thread orchestrator spawns agents** — no AI LAB agent and no generated execution agent gets the `Agent` tool.
- Q2: integrity script in Python 3, stdlib only.
- Q3: narrow brownfield scope accepted.
- Q4: layout accepted — repo is marketplace `ai-lab`, plugin in `plugins/ai-lab/`.

## 6. Verified by experiment (2026-10-16, Claude Code 2.1.301)

- `${CLAUDE_PLUGIN_ROOT}` is substituted in a plugin skill's body, inside `` !`…` `` injection commands, **and in `allowed-tools`**.
- An `allowed-tools` Bash rule matches only if the command is written exactly the same way: `Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/x.py *)` matches the unquoted `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/x.py args`, but not the quoted `python3 "${CLAUDE_PLUGIN_ROOT}/…"`. AI LAB therefore calls the checker unquoted, which assumes no spaces in the plugin cache path.
- An `` !`…` `` injection that isn't permitted makes the skill fail to load.
- In headless `claude -p`, a slash command such as `/plugin:skill` is handled locally and the model doesn't run. Dry runs invoke skills in natural language, with `--allowedTools "Skill" … --` (the `--` is required, or the flag swallows the prompt).
