---
name: status
description: Show where an AI LAB project stands - current phase, tier and profiles, last gate, integrity errors, blocked work items, open blocking questions - and recommend the one next command. Read-only. Use when the owner asks where we are, what is next, what is blocked, or to resume work on a project that has docs/lab/. Do not use to start the lab (use /ai-lab:start) or to fix anything it reports (it names the skill that does).
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — status

Rules: `${CLAUDE_PLUGIN_ROOT}/rules/interaction.md` (message header, plain language).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

Read-only. Never write or edit a file, never change a status, never update `next_action` — even when it is stale.

## Current state (injected when the skill loaded)

!`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py summary`

## Procedure
1. If the state shows `NO_LAB`: reply "AI LAB is not set up in this project — run `/ai-lab:start`." and stop.
2. Compute the **one** next action from the injected state, using the first rule that matches:
   | Situation | Next action |
   |---|---|
   | `phase_status: done` and the last gate row is `no-go` | none — project stopped; `/ai-lab:change-request` to restart |
   | `phase_status: done` otherwise | none — project delivered; `/ai-lab:change-request` for a new change |
   | `lab_check` errors in artifacts of a completed phase | `/ai-lab:change-request` (an approved artifact is broken) |
   | `lab_check` errors in artifacts of the current phase | the current phase's skill (from `${CLAUDE_PLUGIN_ROOT}/rules/tiers.json` → `skill`) |
   | `phase_status: awaiting-gate` | rerun the current phase's skill to finish its gate |
   | phase `6-execution`, an item is `in-progress` | `/<project>-deliver <WI>` (resumes it) |
   | phase `6-execution`, an item is `delivered` | `/ai-lab:review-acceptance <WI>` |
   | phase `6-execution`, an item is startable | `/<project>-deliver <WI>` |
   | phase `6-execution`, nothing startable and items remain | `/ai-lab:check-readiness` on the next items in order |
   | phase `6-execution`, every non-superseded item `accepted` (or a milestone's, at Full) | `/ai-lab:release-readiness` |
   | phase `7-delivery`, the last `GATE-7` row is approved and no `RETRO-n` row follows it | `/ai-lab:retrospective` |
   | otherwise | the current phase's skill |
   If your computed action differs from the state's `next_action`, show both and recommend yours with a one-line reason.
3. Read only what you need to explain a blocker (for example the open `Q-nnn` rows that block). Do not read whole artifacts.
4. **Reply in at most 15 lines**, in this layout:
   ```
   <project> · tier <tier> · profiles <list> · phase <phase> (<phase_status>)
   Last gate: <row summary>
   Integrity: <n> errors, <n> warnings — <top 3 errors, one line each>
   Work items: <n> total · <n> accepted · <n> startable · <n> blocked (<ids>)        (omit before planning)
   Blocking questions: <Q-nnn — one line each>                                       (omit if none)
   Next: <command> — <reason>
   ```
