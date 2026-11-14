---
name: generate-team
description: Run AI LAB Phase 5 (execution enablement) - write the project's conventions (only what an executor would get wrong by default), generate the project's own execution agents from the profile roles and the approved plan, generate its /<slug>-deliver skill and a CLAUDE.md pointer, then run GATE-5. Regenerates idempotently, keeping manual additions in keep blocks. Use when docs/lab/state.md is at phase 5-enablement, or the owner asks to generate, regenerate or update the execution team or delivery skill. Do not use before the plan is approved (use /ai-lab:plan) or to deliver an item (use /<slug>-deliver).
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — generate-team (Phase 5: execution enablement)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | `phase: 5-enablement` — or any later phase for a **regeneration** (no gate then, see step 7) |
| `docs/lab/04-plan/quality.md`, `backlog.md` | `approved` |
| Work items | ≥ 1 `approved` |
| `docs/lab/03-design/design.md` | `approved`, or GATE-3 `skipped` |

Otherwise stop with the `BLOCKED` report. Read tier, profiles and project slug from `state.md`; each active profile's front-matter (`executor_roles`, `verifier_role`) and its **Executor roles** and **DoD additions** sections.

## Procedure

### 1. Open
`LAB summary`. Read `quality.md`, the backlog's delivery order, the approved items' front-matter (`profile`, `files`, `risk_flags`), the design's **Verification strategy** and **Operability** (or the brief, when design was skipped), and `05-enablement/conventions.md` if onboarding wrote one.

### 2. Conventions (`docs/lab/05-enablement/conventions.md`)
Render it if missing (`LAB render conventions --tier <tier> --profiles <list> --out …`).
- **Code exists** (brownfield, or source files outside `docs/` and `.claude/`): invoke **`ai-lab:codebase-analyst`** (`subagent_type: "ai-lab:codebase-analyst"`):
  > Mode: conventions. Repository root: . Target areas: <the files and components the approved items list>. Profiles: <list>. Return your report in your fixed output format.
- **Commands:** build, test, run, lint, and the profile's verification tools — from the analyst, or (greenfield) from the design's verification strategy and the stack ADR. A command that cannot run yet (no code) says which item creates it: "available after WI-001".
- **Rules:** only what an executor following common defaults would get wrong — each with its trigger and evidence. Add the project-wide rules from approved ADRs that every item must respect (one line each, citing the ADR). Never restate the DoD or the design.
- **Pitfalls observed:** from the analyst and from the profile's Known pitfalls that apply here.

### 3. Choose the team
| Tier | Agents |
|---|---|
| Lite | one implementer: the first `executor_roles` entry of the profile most items use; it also verifies |
| Standard | each implementer role at least one approved item routes to, + each profile's `verifier_role` |
| Full | as Standard; the verifier also checks the threat-model DoD line and every item touching an NFR |

Route items to roles with the profile's **Executor roles** lines (by item `profile` and `files`). Do not generate a role no item routes to. State the team and routing in ≤ 8 lines; ask the owner only if a routing is ambiguous.

### 4. Generate the agents
For each role: `LAB render generated/agent --tier <tier> --profiles <profile>` (no `--out`: it prints the template). Compose the filled file, then write it **once** with Write to `.claude/agents/<slug>-<role>.md` — never leave a raw template there (an agent named `{{slug}}-{{role}}` would load). When regenerating, Read the existing file first and put its `<!-- keep -->` block back unchanged. Writes under `.claude/` need the owner's permission: if one is refused, stop and tell the owner which files to allow — never write them another way. Fill every placeholder:
- `description`: which items it takes (from the routing).
- `tools`: implementers `Read, Glob, Grep, Edit, Write, Bash`; verifiers the same (they add tests). Never `Agent`.
- **How you work:** 4–7 steps specific to this project — the conventions' commands, the profile's DoD additions, the design's verification strategy for this kind of item. Concrete commands, no generic advice.
- The Full-tier / risk-flag line: keep it when the tier is Full or any routed item has `risk_flags`; delete it otherwise.

### 5. Generate the deliver skill
`LAB render generated/deliver-skill --tier <tier> --profiles <list>` (prints it), compose, then Write `.claude/skills/<slug>-deliver/SKILL.md` once (same keep-block and permission rules). Fill the routing table from step 3; keep step 3b only at Standard/Full with the verifier's name; remove every `{{…}}`.

### 6. CLAUDE.md pointer
In the project's `CLAUDE.md` (create it if missing), write or replace only the block between `<!-- ai-lab:begin -->` and `<!-- ai-lab:end -->`:
```
<!-- ai-lab:begin -->
## AI LAB
This project is run with AI LAB. State and next step: `docs/lab/state.md` (or `/ai-lab:status`).
- Deliver work items with `/<slug>-deliver [WI-nnn]`; never implement an item outside it.
- Never edit `docs/lab/` by hand. Approved artifacts change only through `/ai-lab:change-request`.
- Conventions every change follows: `docs/lab/05-enablement/conventions.md`.
<!-- ai-lab:end -->
```

### 7. Check and GATE-5
- `LAB team` — validates the generated agents and deliver skill (front-matter, no `Agent` tool, no placeholders, keep blocks, routing names exist). Fix until it reports 0 errors. Then `LAB check`.
- **Regeneration** (phase after 5): if `conventions` changed, it goes through `/ai-lab:change-request`; otherwise report the regenerated files and stop — no gate.
- Gate (`gate-procedure.md`): no reviewer agents. `LAB open-gate GATE-5 --artifacts conventions`. Gate summary `docs/lab/reviews/gate-5-enablement-<n>.md` lists the agents (role, tools, items routed), the deliver skill, the CLAUDE.md block, and the conventions.
- Ask: "Approve GATE-5 — conventions and the generated team?" — Approve · Approve with changes · Reject.
- Record: `LAB gate GATE-5 --decision approved --artifacts conventions --words "…" --next-phase 6-execution --next-action "/<slug>-deliver — start <first item>"`.

### 8. Report
At most 6 lines: agents and routing, deliver command, first item. Claude Code picks up new files in existing `.claude/agents/` and `.claude/skills/` directories within the session; if this run **created** either directory, tell the owner to restart the session (agents) or run `/reload-skills` (skills) before `/<slug>-deliver`.

## Output contract
| File | Status |
|---|---|
| `docs/lab/05-enablement/conventions.md` | `approved` at GATE-5 |
| `.claude/agents/<slug>-<role>.md` (1 at Lite, ≥ 2 otherwise) | generated |
| `.claude/skills/<slug>-deliver/SKILL.md` | generated |
| `CLAUDE.md` AI LAB block | generated |
| `docs/lab/reviews/gate-5-enablement-<n>.md` | record |

## Stop conditions
- Required inputs missing or wrong phase → `BLOCKED`, nothing written.
- `LAB team` errors you cannot fix → report, do not open the gate.
- Owner rejects GATE-5 → `LAB gate GATE-5 --decision rejected …`, stop.
