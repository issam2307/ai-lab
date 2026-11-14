# Changelog

All notable changes to AI LAB. Versions follow `plugins/ai-lab/.claude-plugin/plugin.json`; installed copies update only when that version changes. Artifact-format changes carry a **Migration** section.

## [0.2.0] — unreleased

A usability rework from [AUDIT.md](AUDIT.md): the same rigour in the files, far fewer questions in the conversation. Quick mode only; deep mode is deferred ([docs/deferred.md](docs/deferred.md)).

### Changed
- **One interaction rule file** (`rules/interaction.md`), loaded by every skill and agent:
  - every message starts with `Step <n> of 4 · <step> · Deciding: …`;
  - at most 3 questions per step, asked together, each with a default; "ok" accepts them all;
  - missing information becomes an assumption logged in `docs/lab/assumptions.md`;
  - outside facts (prices, laws, licence and platform terms, API limits) are looked up or logged as unverified, never assumed;
  - one challenge per step, with at most 3 ranked objections; the rest are logged, never dropped;
  - "noted, continue" closes a point for good;
  - the default for anything that cannot be taken back is "no";
  - plain words, and no IDs in messages.
  It replaces `question-protocol.md`, including the question budgets, round limits and one-answer-per-finding rule.
- **13 commands become 5**:
  - `/lab` replaces start, status and onboard;
  - `/lab:shape` replaces discover and define;
  - `/lab:plan` replaces design, plan, check-readiness and generate-team;
  - `/lab:build` replaces the generated `/<project>-deliver` skill and review-acceptance, and ends with Ship (release-readiness and a short retrospective);
  - `/lab:change` replaces change-request.
- **7 agents become 5.** `challenger` merges idea-challenger, gap-auditor and readiness-reviewer, and runs once per step with no second pass. `solution-architect`, `backlog-planner`, `acceptance-reviewer` and `codebase-analyst` stay, rewired to the new files.
- **Project profile** = type (`saas`, `game`, `digital-product`, `automation`, `other`; one or two) + stage (`new`, `ongoing`), set by `/lab`. It replaces profiles + tiers + greenfield/brownfield. The `processing-pipeline` profile is folded into `automation`. `game` and `other` are new.
- **Files**: `brief.md` · `plan.md` (solution, decisions, done rules, shared rules, item order with hours, coverage) · `items/` · `evidence/` (checks run and the acceptance verdict, in one record) · `assumptions.md` · `challenges.md` · `changes/` · `release-<v>.md`. Gate summaries, review records, discovery, challenge, NFR, risks, design, UX, threat-model, ADR, quality and backlog files are gone. `rules/step-procedure.md` and `rules/steps.json` replace `gate-procedure.md` and `tiers.json`.
- The plugin is renamed `ai-lab` → `lab` (the marketplace keeps its name `ai-lab`).
- **`lab_check.py`** reworked for the new layout:
  - `approve <step>` replaces `open-gate`, `gate` and `approve-items`: one call per owner reply, which refuses placeholders and check errors and moves the step on. There is no `in-review` status any more.
  - `start-item` picks or resumes the next item, and refuses one that an open change touches or that depends on an unverified outside fact. `basis`, `jit` and the readiness records are removed.
  - `accept-item --with-gaps` records an acceptance after the owner noted every blocking finding.
  - New checks for the logs (objection statuses, noted points need the owner's words) and for item order and coverage in `plan.md`. Clarification markers are now an error.
- **Dry run** ([REPORT.md](REPORT.md)): the `pipeline-standard` idea rerun from `/lab` to Plan approval in `tests/fixtures/pipeline-standard-0.2`: 6 questions instead of 74, $14.67 instead of $29, 57 instead of 111 model-minutes. 36 of the old run's findings caught, 9 logged, 10 missed (3 of them serious; next fixes in REPORT.md §4). The harness now logs time and tokens per turn and takes `--allow`.
- Tests: 53 checker and plugin-structure tests (every skill and agent loads the interaction rules; nothing project-specific in the plugin). The fixture is built by `tests/checker/build_fixture.py`. The 0.1 dry-run fixtures moved, unchanged, to `tests/fixtures/archive-0.1/`.

### Fixes from REPORT-2
- **Category tags.** Every objection carries one category — legal, money, data loss, irreversible, stop rule (the owner's own) or other. The first five are always high; `lab_check` refuses a log row in one of them that is not high. `challenges.md` gains a Category column (older logs without it are still read).
- **Universal list** in the challenger: 12 numbered lines, each with its category, capped at 12 by a test. New: others' intellectual property (characters, trademarks), labelling rules for AI-made content, accessibility law for digital goods, price-setting rules, where data is stored and synced and who can reach it, personal data of buyers or users. Room made by merging performance + availability, legal and compliance + platform terms, running cost + the owner's workload, operations and support + failure and recovery, and folding data retention and backup into the personal-data and data-location lines.
- **`approve` refuses an approval that would create `lab_check` errors** (a draft's warnings that become errors once approved, such as an item missing from the item order). It applies the approval, compares, and restores every file exactly when it refuses.
- **Step header on every message**, nothing before it, also after an approval (`Deciding: nothing — <why>` when there is nothing to decide). `tests/dryrun/headers.py` checks it: `drive.py` flags a broken reply in the log, and the tests run it on the saved dry runs (it finds REPORT-2's two broken Plan replies) and on every sample message in the plugin.
- **Coverage rows.** In Shape and Plan the challenger answers every universal-list line (`U1` …) and every checklist line of each active type (`<type> <n>`; profile checklists are now numbered): `finding`, `covered by <ID>` or `not relevant — <reason>`. The rows go to a new Coverage table in `challenges.md`, never to the owner. `lab_check` reports a missing row as an error and `approve` refuses the step.
- **`money` is narrower:** money spent or lost because of an action, a price or a rule. A business bet that may not pay off (demand, sales) is `other`, high only when it makes the step wrong.
- **Challenger replay** (`tests/dryrun/replay_challenger.py`): runs only the challenger on a fixture's saved files, logs its findings and checks the log. [REPORT-3.md](REPORT-3.md): FAIL — 2 of 3 previously logged and 3 of 6 previously missed serious findings caught; 0 log errors; $6.05 for four replays.
- [REPORT-4.md](REPORT-4.md): FAIL — after coverage rows and the narrower money category, 3 of 3 previously logged and 4 of 6 previously missed serious findings caught; $6.31 for four replays.

### Migration
- Reinstall: `claude plugin uninstall ai-lab@ai-lab --scope project`, then `claude plugin install lab@ai-lab --scope project`.
- A 0.1 lab (`docs/lab/` with `00-intake/` … `07-delivery/`) is not converted automatically. Finish it with 0.1.1, or start a new lab with `/lab` on the next change (stage `ongoing`).
- Delete the old generated `/<project>-deliver` skill; `/lab:plan` regenerates the builder agents.

## [0.1.1] — 2026-10-17

Fixes from two more dry-runs: a Standard local multi-stage pipeline (`tests/fixtures/pipeline-standard`) and the Full SaaS plan (`saas-full`). No artifact-format change; no migration.

### Changed
- `plan`: the owner's backlog answers are applied in one planner revise **before** readiness. Readiness at GATE-4 covers the first slice (first milestone, or ≤ 15 items); later waves are reviewed and approved with `/ai-lab:check-readiness` before they start.
- Risk-flagged items are approved through multiSelect questions — one option per item, one gate-log row per approved item.
- The second review pass at a gate is a verification pass: it checks the first pass's findings and the files the fixes touched, instead of re-auditing everything.
- `discover`: challenge responses that match the recommendation are confirmed in multiSelect groups; risk acceptances are still asked one by one.
- Design template (processing pipelines): one row per stage with its input and output — the contracts between stages.
- Skills invoke only `ai-lab:*` agents (and the project's generated agents), never `fork`, `general-purpose` or global agents.
- Dry-run harness: `drive.py --model`; fixture `comfy-standard` archived as `v1`, replaced by `pipeline-standard`.

## [0.1.0] — 2026-10-17

First release: the whole lifecycle, from intake to retrospective, dry-run on four fixtures (see `docs/notes/phase-3-dryrun-report.md` and `docs/notes/phase-4-6-dryrun-report.md`).

### Added
- **Phases 5–7: execution, delivery and learning.**
  - Skills: `generate-team` (conventions, the project's own executor and verifier agents, a `/<project>-deliver` skill and a `CLAUDE.md` block, GATE-5), `review-acceptance` (runs the item's checks itself, records evidence, acceptance review, the owner's accept/reject), `change-request` (impact through IDs, reopen with a MAJOR bump, CR gate; tier and profile changes; a `check-correction` light path), `onboard` (brownfield: scoped survey, verified commands, baseline brief, entry at Definition or Planning), `release-readiness` (release check, triage, release note, GATE-7, tag offer — never pushes), `retrospective` (facts from the artifacts, lessons, pruning, promotion to this repo's `docs/lessons/inbox.md`).
  - Agents: `acceptance-reviewer`, `codebase-analyst`.
  - Templates for generated agents and the deliver skill, with `<!-- keep -->` blocks that survive regeneration.
  - `lab_check.py` commands: `start-item`, `accept-item`, `reopen`, `team`, `release-check`; `check-readiness start` (pick, check and start the next item, or resume the one in progress).
- **Phase 4: design and planning.**
  - Skills: `design` (GATE-3), `plan` (GATE-4), `check-readiness` (review mode, standalone approval, just-in-time mode).
  - Agents: `solution-architect` (design, UX, ADRs, threat model; writes drafts only), `backlog-planner` (epics, milestones, sized work items, delivery order, coverage), `readiness-reviewer` (per-item PASS / CONCERNS / FAIL; writes nothing).
  - `lab_check.py`:
    - New commands: `approve-items` (work items approved outside a phase gate; a risk-flagged item alone), `basis` (what an item relies on, with a fingerprint of its own text) and `jit` (may this item start now?).
    - New checks: backlog delivery order against dependencies; requirement coverage with explicit `deferred` rows; readiness required before an item is approved; risk-flagged items approved in their own gate-log row; stale readiness after an item or a linked artifact changes; ADRs and milestones must trace.
  - Checker tests: 67.
- **Phase 3: front of the lifecycle.**
  - Skills: `start`, `status`, `discover`, `define`.
  - Agents: `idea-challenger`, `gap-auditor`.
  - `lab_check.py` commands: `summary`, `set`, `open-gate`, `gate` (atomic gate recording with the owner's words).
  - Dry-run harness `tests/dryrun/drive.py` and fixtures `etsy-lite`, `saas-full`.
- **Phase 2: scaffolding.**
  - Marketplace and plugin manifests, with `userConfig.lab_repo_path`.
  - Artifact contract, `tiers.json`, gate procedure, sizing rules, question protocol, status rules and failure behaviour.
  - Templates and profiles, the `lab_check.py` checker, and the README.

### Changed
- The question protocol never counts "not sure", silence or "stated and not contested" as an answer. Each `Supersedes:` line gets its own owner question. A change that weakens an approved requirement goes through `change-request`.
- Profiles are now technology- and channel-neutral:
  - `genai-pipeline` is renamed `processing-pipeline` and covers any processing pipeline: generative AI, LLM batch jobs, data/ETL, media and document processing.
  - `automation` and `digital-product` cover any sales channel: Etsy, Amazon/KDP, eBay, Shopify, WooCommerce, print-on-demand, publishers.
- Lite projects keep a short `backlog.md` (delivery order and coverage only).
- The design line budget depends on the tier (Lite 140, Standard/Full 220).
- Planning writes an **outline first** (hours, cut list, first slice, **shared contracts**) for the owner to approve; items are written from it in batches of ≤ 10, and revised in batches of ≤ 8.
- Approvals carry a fingerprint (`id@ver#hash`): editing an approved artifact is an error, and gates refuse artifacts that have errors.
- Skipping a gate is allowed only where `tiers.json` says so (`skippable`, `brownfield_skippable`); `lab_check.py gate` enforces it.
- Every AI LAB agent runs in the foreground; one shell command per Bash call; sessions never read transcripts or harness logs.
- Risk flags are set only when the item itself does the risky thing.
- `set` refuses status and version changes on approved files (use `reopen`, or `--cr` to supersede).
- Approved artifacts missing a section that a newer template added get a `template-drift` warning, not an error.

### Migration
- A project created with a 0.1.0-dev build that uses `genai-pipeline` must replace it with `processing-pipeline` in `docs/lab/state.md` (`profiles`) and in every work item's `profile`.

### Known limitations
1. **`AskUserQuestion` was not exercised interactively.** All dry-runs were headless (questions printed, answered by a simulated owner). The widget's limits (≤ 4 questions per call, multiSelect) are respected in the skills but untested live. Run one project interactively before relying on it.
2. **Full tier is expensive.** The Full fixture cost ≈ $100 from intake to readiness pass 1 on 49 items (GATE-4 not reached), and 46 of 49 SaaS items carry a risk flag (mostly `personal-data`), each approved by its own selection. Use Full only where the tier rules demand it.
3. **First-pass readiness is weak on large plans.** Comfy (Standard, 27 items reviewed) had 20 FAIL at pass 1. The shared-contracts step that targets the cause was added after that run; it produced 29 contracts on the SaaS outline, but no readiness review has run on it yet. Neither `comfy-standard` nor `saas-full` reached GATE-4 after the fixes (only `etsy-lite` and `brownfield-sales` did).
4. **Writes under `.claude/` need the owner's permission.** Headless sessions cannot write the generated team at all; interactively, expect permission prompts during `generate-team`.
5. **Item length.** 11 of 15 Lite items exceeded the 90-line budget (up to 173 lines); budgets are warnings.
6. **Answers given in later phases do not flow back** into approved artifacts that still show the question open (lesson L-006, pending).
7. **Costs and limits.** Long phases (plan, change-request apply) can reach account session limits mid-turn; every skill resumes from its drafts, but a half-written batch must be finished by rerunning the skill.
8. **Plugin paths with spaces** break the unquoted checker command that permission matching relies on.

### Improvement list (prioritized)
1. One interactive end-to-end run by the owner (validates the question widget and the permission prompts).
2. Measure first-pass readiness with shared contracts on a real project (the SaaS pass 1 still had 17 FAIL of 49, many from open owner questions).
3. `lab_check` warning for questions answered in one artifact but shown open in an approved one (L-006).
4. Tighten item length: planner self-check against the 90-line budget before returning.
5. Full-tier GATE-4 audit, release audit and NFR-evidence checks were not dry-run (the Full fixture stops at readiness pass 1).
