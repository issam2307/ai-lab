# Changelog

All notable changes to AI LAB. Versions follow `plugins/ai-lab/.claude-plugin/plugin.json`; installed copies update only when that version changes. Artifact-format changes carry a **Migration** section.

## [Unreleased] — 0.1.0-dev

### Added
- **Phase 4: design and planning.**
  - Skills: `design` (GATE-3), `plan` (GATE-4), `check-readiness` (review mode, standalone approval, just-in-time mode).
  - Agents: `solution-architect` (design, UX, ADRs, threat model; writes drafts only), `backlog-planner` (epics, milestones, sized work items, delivery order, coverage), `readiness-reviewer` (per-item PASS / CONCERNS / FAIL; writes nothing).
  - `lab_check.py`:
    - New commands: `approve-items` (work items approved outside a phase gate; a risk-flagged item alone), `basis` (what an item relies on, with a fingerprint of its own text) and `jit` (may this item start now?).
    - New checks: backlog delivery order against dependencies; requirement coverage with explicit `deferred` rows; readiness required before an item is approved; risk-flagged items approved in their own gate-log row; stale readiness after an item or a linked artifact changes; ADRs and milestones must trace.
  - 52 checker tests.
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

### Migration
- No released version exists yet. A project created with a 0.1.0-dev build that uses `genai-pipeline` must replace it with `processing-pipeline` in `docs/lab/state.md` (`profiles`) and in every work item's `profile`.

### Pending
- Phase 5: `generate-team`, `review-acceptance`, `change-request`, `onboard`; agents `acceptance-reviewer`, `codebase-analyst`.
- Phase 6: `release-readiness`, `retrospective`; release 0.1.0.
