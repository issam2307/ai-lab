# Changelog

All notable changes to AI LAB. Versions follow `plugins/ai-lab/.claude-plugin/plugin.json`; installed copies update only when that version changes. Artifact-format changes carry a **Migration** section.

## [Unreleased] — 0.1.0-dev

### Added
- Marketplace manifest (`.claude-plugin/marketplace.json`, marketplace `ai-lab`) and plugin manifest (`plugins/ai-lab/.claude-plugin/plugin.json`) with `userConfig.lab_repo_path`.
- Artifact contract (`rules/artifact-contract.md`), per-tier phase requirements (`rules/tiers.json`), gate procedure, sizing rules, question protocol, status rules, failure behavior.
- 24 artifact templates with tier and profile blocks.
- Profiles: `saas`, `genai-pipeline`, `digital-product`, `automation`.
- `scripts/lab_check.py` (stdlib Python): `check`, `render`, `items`, `impact`, `next-id`; 31 mutation tests in `tests/checker/`.
- README covering install (new and existing projects), update, daily usage, uninstall.

### Pending
- Phase 3: `start`, `status`, `discover`, `define`; agents `idea-challenger`, `gap-auditor`.
- Phase 4: `design`, `plan`, `check-readiness`; agents `solution-architect`, `backlog-planner`, `readiness-reviewer`.
- Phase 5: `generate-team`, `review-acceptance`, `change-request`, `onboard`; agents `acceptance-reviewer`, `codebase-analyst`.
- Phase 6: `release-readiness`, `retrospective`; release 0.1.0.
