# Changelog

All notable changes to AI LAB. Versions follow `plugins/ai-lab/.claude-plugin/plugin.json`; installed copies update only on a version bump.

## [Unreleased] — 0.1.0-dev

### Added
- Marketplace `ai-lab` (`.claude-plugin/marketplace.json`) and plugin manifest with `userConfig.lab_repo_path`.
- Artifact contract (`rules/artifact-contract.md`), tier requirements (`rules/tiers.json`), gate procedure, sizing rules, question protocol, status rules, failure behavior.
- Templates for every artifact type (24), with tier and profile blocks.
- Profiles: `saas`, `genai-pipeline`, `digital-product`, `automation`.
- `scripts/lab_check.py`: `check`, `render`, `items`, `impact`, `next-id`; 31 mutation tests.

### Planned
- Phase 3: `start`, `status`, `discover`, `define`; agents `idea-challenger`, `gap-auditor`.
- Phase 4: `design`, `plan`, `check-readiness`; agents `solution-architect`, `backlog-planner`, `readiness-reviewer`.
- Phase 5: `generate-team`, `review-acceptance`, `change-request`, `onboard`; agents `acceptance-reviewer`, `codebase-analyst`.
- Phase 6: `release-readiness`, `retrospective`; release 0.1.0.
