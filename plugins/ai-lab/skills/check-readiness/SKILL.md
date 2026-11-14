---
name: check-readiness
description: Check AI LAB work items against the Definition of Ready - run lab_check, have the readiness-reviewer agent judge each item (could an executor deliver it using only what it links, without inventing a decision?), record a readiness verdict per item, and on the owner's explicit approval mark ready items approved. Also the just-in-time check before an item starts (approved, readiness still current, dependencies accepted). Use when the owner asks whether items are ready, to approve work items, or before starting an item. Arguments - WI ids, "all", "jit WI-nnn", or "start [WI-nnn]" (used by the generated deliver skill). Do not use to write or split items (use /ai-lab:plan) or to accept delivered work (use /ai-lab:review-acceptance).
argument-hint: "[WI-nnn … | all | jit WI-nnn | start [WI-nnn]]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — check-readiness

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — `sizing.md`, `interaction.md`, `failure-behavior.md`, `status-rules.md`, `artifact-contract.md` (§8).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | phase `4-planning` or later |
| `docs/lab/04-plan/quality.md` | exists |
| Work items named in `$ARGUMENTS` | exist |

Otherwise stop with the `BLOCKED` report.

**Modes** (from `$ARGUMENTS`):
- `jit WI-nnn` → **JIT mode** (step J).
- `start [WI-nnn]` → **start mode** (step S), used by the project's generated `/<slug>-deliver` skill.
- `WI-nnn …` → review those items. `all` or empty → every item with `status: draft` or `in-review`, plus approved items whose readiness is stale (`stale-readiness` warning).
- **Called from `/ai-lab:plan`** ("plan mode") → steps 1–4 only: no approval question, GATE-4 approves the items.

## Procedure

### 1. Mechanical check
`LAB check`. Item errors (S2–S8, links, traces) are fixed before any agent is spent: in plan mode they go back to the planner; otherwise list them with the fix (`/ai-lab:plan` before GATE-4, `/ai-lab:change-request` after) and drop those items from this run.

### 2. Review
Invoke **`ai-lab:readiness-reviewer`** (Agent tool, `subagent_type: "ai-lab:readiness-reviewer"`) with at most 8 items per call and `run_in_background: false` on every call (for more items, several calls in one message — all in the foreground; wait for every report):
> Tier: <tier>. Profiles: <list>. Items: <paths>. lab_check output: <paste the lines about these items, or "clean">. Judge each item and return your report in your fixed output format.

### 3. Record
For each item: `LAB basis <WI-nnn> [<WI-nnn> …]` (several items in one call), then write `docs/lab/reviews/<WI-nnn>-readiness-<n>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/review.md` (kind `readiness`, `n` = next free number for that item, `reviewer: ai-lab:readiness-reviewer`, `basis:` the list printed for that item, verdict and findings from the report). Cite only IDs that exist in `docs/lab/` now — a finding naming a removed or never-written item is rewritten to name what exists. Run `LAB check` once all records are written and fix any dangling reference in the records of this run before presenting them. After that, records are append-only: a re-review is a new record, never an edit.

### 4. Present
One table: item · verdict · top finding · fix with. Then the summary line. FAIL items cannot be approved; CONCERNS items can, with the concern named in the approval question.

### 5. Approve (standalone mode only)
Ask with `AskUserQuestion`:
- One question for all PASS and CONCERNS items **without** `risk_flags` (multiSelect: the items to approve; CONCERNS items say their concern in the option description).
- **Items with `risk_flags`:** multiSelect questions with one option per item (≤ 4 per question), each option naming the item's flags and its Rollback in one line. Each item is approved only by its own selection and recorded in its own row (`sizing.md`, per-item escalation).
Record only what the owner selected, with their words:
- `LAB approve-items --items <WI-a,WI-b> --words "<owner's answer, verbatim>"` for the multiSelect answer;
- `LAB approve-items --items <WI-x> --words "…"` once per approved risk-flagged item.
Unselected items stay as they are. Never approve an item by inference.

### J. JIT mode (before an item starts)
1. `LAB jit <WI-nnn>`.
2. `READY` → reply in one line and stop. Nothing is written.
3. `NOT READY` only because linked artifacts changed since readiness → run steps 2–4 for this one item. A new PASS/CONCERNS record with the current `basis` clears it (the item stays approved; its text did not change). A FAIL means the item must change → `/ai-lab:change-request`; do not start it.
4. `NOT READY` for any other reason (dependency not accepted, not approved, item errors) → reply with the reasons and the skill that fixes each. Do not start the item.

### S. Start mode
1. `LAB summary`. The item is the one named, or else the first item of the backlog's **Delivery order** whose row in the summary's work-item table is startable (`approved`, `todo` or `rejected`, dependencies accepted).
   **Resume:** if the named item — or, with no name, any item — is already `in-progress`, it is resumed instead: reply `STARTED <WI> <item path>` with "resumed" on the second line, and skip steps 2–4 (it was checked when it started). Only one item is in progress at a time.
2. None startable → reply `NOT STARTED: <reason from the summary>` and the command that unblocks it; stop.
3. **DoR conditions that depend on the world** — read `quality.md` → Definition of Ready additions that apply to this item (sandbox account, backup confirmed, a trial run, the owner re-reading a policy). The script cannot see these: ask the owner to confirm each one now (fact question, the condition quoted). Any not met → `NOT STARTED: DoR <n> not met — <condition>`.
4. `LAB start-item <WI>`. If it prints `NOT READY` only because linked artifacts changed, run step J.3 for that item, then `LAB start-item <WI>` once more.
5. Reply exactly `STARTED <WI> <item path>` on the first line (the deliver skill parses it), then at most 3 lines of context (title, risk flags, base commit). Or `NOT STARTED: <reasons>`.

### 6. Report
At most 6 lines: verdicts, items approved (and by which answer), items still blocked and the fix for each, next command (`LAB summary` → the next startable item, or `/ai-lab:plan` to fix FAIL items).

## Output contract
| File | Written | Notes |
|---|---|---|
| `docs/lab/reviews/<WI>-readiness-<n>.md` | one per reviewed item | record with `basis` |
| item front-matter `status`, `version` | by `LAB approve-items` only | standalone mode, on the owner's answer |
| `docs/lab/state.md` gate log | by `LAB approve-items` | `READY` rows |

## Stop conditions
- No `quality.md` or no items → `BLOCKED`: run `/ai-lab:plan`.
- Reviewer blocked → report what it needs, stop.
- The owner approves nothing → record nothing; report the items left in draft.
