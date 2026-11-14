---
name: onboard
description: Onboard an existing codebase into AI LAB (brownfield intake) - scoped to the owner's next intended change, have the codebase-analyst agent survey build/test/run, stack, divergent conventions, pitfalls and the current behaviour of the target areas; verify the commands; confirm the inferred product intent with the owner; write the onboarding record, draft conventions and a baseline brief; choose the lifecycle entry point (planning for a small clear change, definition for a new capability) and run GATE-0. Use right after /ai-lab:start detected existing code (state mode brownfield, phase 0-intake). Do not use on an empty repository (start runs greenfield intake) or once GATE-0 passed (use /ai-lab:change-request).
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git log *) Bash(git status *)
---

# AI LAB — onboard (Phase 0, brownfield)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | `mode: brownfield`, `phase: 0-intake` |
| `docs/lab/00-intake/intake.md` | `draft` |

Otherwise stop with the `BLOCKED` report. Read tier and profiles from `state.md`.

## Procedure

### 1. Open or resume
`LAB summary`. If `00-intake/onboarding.md` exists, resume at its first empty section.

### 2. Target areas
Onboarding is scoped to the **next intended change** — never the whole codebase. Use the intake if it states the change; otherwise ask one free-text question: "What is the next change you want to make, and where in the product does it live?" Then one decision question if needed: is it *a small, clear change to existing behaviour* or *a new capability*? (It decides the entry point in step 6; the owner confirms there.)

### 3. Survey
Invoke **`ai-lab:codebase-analyst`** (`subagent_type: "ai-lab:codebase-analyst"`):
> Mode: onboard. Repository root: . Target areas: <owner's words + the paths you can already see>. Profiles: <list>. Return your report in your fixed output format.

### 4. Verify the commands
Run the analyst's install/build and test commands once (the owner approves each command when prompted; never run deploy, publish, migration or data-changing commands). Record per command: verified yes/no and the one-line outcome (e.g. "41 passed, 2 skipped", "fails: missing env var X"). A failing test suite is a fact to record, not to fix.

### 5. Confirm intent and facts
Ask, under `interaction.md` (one round, ≤ 5 questions): the inferred product intent (state it, let the owner confirm or correct), the analyst's questions for the owner, and any behaviour in the target areas whose correctness is unclear ("is this current behaviour intended?"). Record answers as `Q-nnn` rows.

### 6. Write the baseline
- `LAB render onboarding … --out docs/lab/00-intake/onboarding.md` — every section from the survey, the verified commands, and the owner's answers. Links to existing docs, never copies.
- `LAB render conventions … --out docs/lab/05-enablement/conventions.md` — commands (verified), divergent conventions, pitfalls. Stays `draft` until GATE-5.
- `LAB render brief … --out docs/lab/02-definition/brief.md` — a **baseline brief**: Problem and value and Users from the confirmed intent; Goals and Requirements for the next change only (`R-nnn`, each citing a goal); behaviour that must not change becomes constraints (`C-nn: existing behaviour <X> stays as it is — evidence <file>`); Scope = the next change; Non-goals = everything else in the product. Lite: Quality bar and Risks from the pitfalls. Standard/Full: render `risks.md` too, with the risky areas as `RISK-nnn`.
- Fill the intake's classification evidence (paths found, commit count).

### 7. Entry point and GATE-0
Ask: "Where should this change enter the lifecycle?"
Offer only the entry points `tiers.json` allows for the tier (`brownfield_skippable`; `lab_check.py gate` refuses other skips): at **Full**, discovery may be skipped but definition and design may not — enter at *Definition*, so the NFRs, compliance and the threat model of the touched areas are written.
- *Planning (Recommended for a small, clear change; Lite and Standard)* — the baseline brief is approved now; discovery, definition and design are skipped (design can be kept if the change touches structure: offer it as a third option *Design, then planning*).
- *Definition* — for a new capability: discovery is skipped (the product exists), `/ai-lab:define` completes the brief, NFRs and risks.
Then follow `gate-procedure.md`: `LAB check`; no reviewer agents; gate summary `docs/lab/reviews/gate-0-intake-1.md` (target areas, verified commands, confirmed intent, entry point, what is skipped and why). Ask: "Approve GATE-0 — <artifacts>, entering at <phase>?" — Approve · Approve with changes · Reject.
Record — the GATE-0 row quotes the gate answer; each `skipped` row quotes the owner's **entry-point** answer (the one that chose to skip):
- **Planning:** `LAB open-gate GATE-0 --artifacts intake,onboarding,brief[,risks]`, then `LAB gate GATE-0 --decision approved --artifacts intake,onboarding,brief[,risks] --words "…" --next-phase 1-discovery`, then `LAB gate GATE-1 --decision skipped --words "…" --next-phase 2-definition`, `LAB gate GATE-2 --decision skipped --words "…" --next-phase 3-design`, and either `LAB gate GATE-3 --decision skipped --words "…" --next-phase 4-planning --next-action "/ai-lab:plan — slice the change into items"` or, with design kept, `--next-action "/ai-lab:design — design the touched areas"` on the GATE-2 row.
- **Definition:** `LAB open-gate GATE-0 --artifacts intake,onboarding`, `LAB gate GATE-0 --decision approved --artifacts intake,onboarding --words "…" --next-phase 1-discovery`, then `LAB gate GATE-1 --decision skipped --words "…" --next-phase 2-definition --next-action "/ai-lab:define — complete the brief, NFRs and risks for the new capability"`.

### 8. Report
At most 6 lines: target areas, verified commands (pass/fail), entry point, next command.

## Output contract
| File | Status after GATE-0 |
|---|---|
| `docs/lab/00-intake/intake.md`, `onboarding.md` | `approved` |
| `docs/lab/02-definition/brief.md` (+ `risks.md` Standard/Full) | `approved` (planning entry) / `draft` (definition entry) |
| `docs/lab/05-enablement/conventions.md` | `draft` (approved at GATE-5) |
| `docs/lab/reviews/gate-0-intake-1.md` | record |
| `docs/lab/state.md` | gate rows, phase `4-planning`, `3-design` or `2-definition` |

## Stop conditions
- Not brownfield, or GATE-0 already passed → `BLOCKED`.
- The owner cannot name a next change → write nothing beyond the intake; `next_action: "/ai-lab:onboard — name the next change first"`; stop. (Onboarding the whole codebase "for later" is out of scope by design.)
- Owner rejects GATE-0 → `LAB gate GATE-0 --decision rejected …`, stop.
