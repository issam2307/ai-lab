---
name: design
description: Run AI LAB Phase 3 (design) - have the solution-architect agent draft the solution design (architecture, pipeline or process, data, integrations, verification strategy, operability), the UX flows when the profile needs them, the ADRs and, at Full tier, the threat model; take the owner's decisions on the ADRs; audit with gap-auditor; run GATE-3. Use when docs/lab/state.md is at phase 3-design, or the owner asks to design the solution, choose the architecture or stack, or write ADRs. Resumes existing drafts. Do not use before the definition is approved (use /ai-lab:define), to slice work (use /ai-lab:plan), or to change an approved design (use /ai-lab:change-request).
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — design (Phase 3: design)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — follow `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8: read with Read/Glob/Grep, edit with Write/Edit, Bash only for `LAB` and `git log`).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | `phase: 3-design` |
| `docs/lab/02-definition/brief.md` | `approved` |
| `docs/lab/02-definition/nfr.md`, `docs/lab/risks.md` | `approved` (Standard/Full) |

Otherwise stop with the `BLOCKED` report. Read tier and profiles from `state.md`.

Files by tier (`${CLAUDE_PLUGIN_ROOT}/rules/tiers.json` → `3-design`): **Lite** (only when the owner chose to run design at GATE-2) → `design.md`, ADRs for structural decisions only. **Standard** → `design.md`, `ux.md` when a profile has `ux: true`, ADRs for structural decisions. **Full** → as Standard + `threat-model.md`, an ADR for every significant decision.

## Procedure

### 1. Open or resume
Start with `LAB summary`. Read the artifacts you need with Read — never list or print files with shell commands.
Render the missing files for this tier: `LAB render design --tier <tier> --profiles <list> --out docs/lab/03-design/design.md`, likewise `ux` and `threat-model` when required. If drafts exist, read them and resume at the first incomplete step; tell the owner where you resume.

### 2. Design inputs the artifacts do not answer
Before the architect runs, check whether the brief, NFRs, constraints and discovery answers already fix the things a design hinges on: hosting/runtime, languages and frameworks the owner can maintain, data store, paid services allowed, who operates it. **State what you infer** (with its source) and ask only what is genuinely open and would change the design — at most one round of ≤ 5 questions, decision questions with a recommended option (`interaction.md`). Record answers as `Q-nnn` rows in the **Open design questions** section of `design.md`, with the date.

### 3. Draft (architect, pass 1)
Invoke **`ai-lab:solution-architect`** (Agent tool, `subagent_type: "ai-lab:solution-architect"`) with:
> Mode: draft. Lab root: docs/lab. Tier: <tier>. Profiles: <list>. Rendered for you: <paths>. Owner decisions so far: <Q-nnn — answer, one line each>. Write the design artifacts and ADRs and return your report in your fixed output format.

If it returns `BLOCKED`, fix what it names if it is yours, otherwise stop and report.

### 4. Owner decisions on the ADRs
Present the design summary in ≤ 8 lines. **Every ADR gets an explicit owner answer before the gate.** First one multiSelect question: "Which of these ADRs do you accept as recommended?" — one option per ADR that is *not* in the architect's Decisions for the owner, its description the decision in one line and its cost/licence/lock-in consequence. ADRs the owner leaves unselected, ADRs that spend money or carry licence or legal weight, and ADRs on which the owner stated a preference earlier (discovery, intake) are asked individually like the architect's decisions. Then ask the architect's **Decisions for the owner** with `AskUserQuestion` — one question per decision, the architect's recommendation first as "(Recommended)", each option's consequence (cost, lock-in, effort) in its description. Never pick for the owner. Record each answer as a `Q-nnn` row in **Open design questions** and in the ADR's **Decision** section ("Owner decision Q-nnn, <date>").
For each `[NEEDS CLARIFICATION]` the architect could not verify: ask the owner if it is a fact about their world; otherwise try the named source once yourself (WebFetch); what stays unverified becomes an explicit assumption `A-nnn` in the design or a `RISK-nnn` the owner accepts.

If any answer differs from the recommendation, or changes more than the ADR itself, invoke the architect again:
> Mode: revise. Lab root: docs/lab. Tier: <tier>. Profiles: <list>. Apply these owner decisions and keep all artifacts consistent: <list>. Return your report in your fixed output format.

**Never edit an approved artifact** (brief, NFRs, risks) — not even to "hold" a change. When the design needs one changed, write it as a draft change request at once (`LAB next-id CR`, `LAB render change-request … --out docs/lab/changes/CR-nnn-<slug>.md`, status `draft`) and tell the owner it will be applied with `/ai-lab:change-request` after GATE-3 — or, if the design cannot be approved without it, before. Do not park pending changes, effort tables or work lists in `design.md`.

### 5. GATE-3
Follow `gate-procedure.md`:
- `LAB check`; fix design-phase errors (small fixes yourself, larger ones through an architect `revise` pass). A design artifact more than 25% over its line budget gets one architect `revise` pass to trim it first — work lists, effort tables and planning content leave `design.md` (effort belongs to the backlog outline).
- Reviewers from `tiers.json` → `reviewers.3-design` for the tier (none at Lite). For **`ai-lab:gap-auditor`**:
  > Scope: 3-design. Artifacts: <design, ux, threat-model and ADR paths>. Tier: <tier>. Profiles: <list>. lab_check output: <paste>. Check the design against the approved brief, NFRs and risks: every in-scope R and every NFR has a design answer and a verification approach; ADRs agree with the design; the threat model covers every trust boundary (Full). Return your report in your fixed output format.
  Save as `docs/lab/reviews/design-audit-<n>.md` (kind `audit`). Present findings, collect an explicit response to each blocker and major (fix · accept as `RISK-nnn` · defer as `Q-nnn`), apply fixes through one architect `revise` pass, and re-audit at most once (two passes per gate).
- If the design changes a decision from an approved artifact (a constraint, a scope line, an NFR value), apply step 8 of `gate-procedure.md` — a `Supersedes:` line in `design.md`, confirmed in the gate answer. A change to an approved NFR *value* that weakens it is not a supersede: it goes through `/ai-lab:change-request`.
- Artifacts for approval: `design` (+ `ux`, `threat-model` when present) and every `ADR-nnnn` written in this phase. `LAB open-gate GATE-3 --artifacts design,ux,ADR-0001,…`. Gate summary `docs/lab/reviews/gate-3-design-<n>.md`. Approval of an ADR = the decision is accepted.
- Ask: "Approve GATE-3 for <artifacts with versions>?" — Approve · Approve with changes · Reject.
- Record: `LAB gate GATE-3 --decision approved --artifacts <ids> --words "…" --next-phase 4-planning --next-action "/ai-lab:plan — write the DoR/DoD and slice the work items"`.

### 6. Report
At most 8 lines: the shape of the solution, the ADRs and the owner's choices, accepted risks, audit verdict, next command.

## Output contract
| File | Written by | Status after GATE-3 |
|---|---|---|
| `docs/lab/03-design/design.md` | architect (+ Open design questions by this skill) | `approved` |
| `docs/lab/03-design/ux.md` (profile `ux: true`, Standard/Full) | architect | `approved` |
| `docs/lab/03-design/threat-model.md` (Full) | architect | `approved` |
| `docs/lab/decisions/ADR-nnnn-<slug>.md` | architect (+ owner decision line by this skill) | `approved` |
| `docs/lab/reviews/design-audit-<n>.md`, `gate-3-design-<n>.md` | this skill | record |
| `docs/lab/state.md` | `LAB gate` | — |

## Stop conditions
- Required inputs missing or wrong phase → `BLOCKED`, nothing written.
- The owner stops mid-way → save drafts, set `next_action: "/ai-lab:design — resume at step <n>"` with `LAB set docs/lab/state.md next_action="…"`, stop.
- `[NEEDS CLARIFICATION]` markers the owner cannot resolve now → do not open the gate; list them and stop.
- Owner rejects GATE-3 → `LAB gate GATE-3 --decision rejected …`, stop.
