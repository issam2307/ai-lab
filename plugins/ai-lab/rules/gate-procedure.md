# Gate procedure

Every phase skill ends with this procedure. `<root>` = the plugin root path given in the skill body.

1. **Mechanical check.** Run `python3 "<root>/scripts/lab_check.py" check`. Fix every error the skill owns; anything owned by another phase → report and stop. Warnings are listed in the gate summary.
2. **Reviews.** Invoke the reviewer agents that `rules/tiers.json` → `reviewers` lists for this phase and tier, by full name (`ai-lab:<agent>`). Save each report as a record in `docs/lab/reviews/` (template `review.md`). Present findings to the owner in priority order; apply the fixes the owner accepts; turn the rest into `Q-nnn`, `RISK-nnn` (accepted) or `[NEEDS CLARIFICATION]`.
3. **In review.** Set every artifact of this phase to `status: in-review`. Re-run `check`; it must pass with zero errors.
4. **Gate summary.** Write `docs/lab/reviews/gate-<phase>-<n>.md` (template `gate-summary.md`): one page — decisions, open questions, accepted risks, artifacts with versions. Show it to the owner.
5. **Ask.** One `AskUserQuestion`: "Approve GATE-n for <id@version, …>?" — options: Approve (Recommended only if zero errors and no blocking question), Approve with changes, Reject.
6. **Record.**
   - Approve → set listed artifacts `status: approved`, `version` to `1.0` if first approval; append the gate-log row (owner's words verbatim); set `phase` to the next phase, `phase_status: in-progress`, `next_action`.
   - Approve with changes → apply the stated changes, re-run steps 1, 3, 4, then record as `approved-with-changes`.
   - Reject → set artifacts back to `draft`, append a `rejected` row with the reason, set `next_action`.
7. **Skip.** A phase listed as `skippable` for the tier may be skipped only by asking the owner explicitly; record a `skipped` row.
