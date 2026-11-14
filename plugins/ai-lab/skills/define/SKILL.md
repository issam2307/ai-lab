---
name: define
description: Run AI LAB Phase 2 (definition) - write the brief (goals, success metrics, requirements, scope, non-goals, constraints), the non-functional requirements including security, compliance, platform terms and operating cost, and the risk register, with the owner; then audit them (gap-auditor, plus idea-challenger at Full tier) and run GATE-2. Use when docs/lab/state.md is at phase 2-definition, or the owner asks to write or finish the brief, PRD, requirements, NFRs or risks. Resumes existing drafts. Do not use before discovery is approved (use /ai-lab:discover), for architecture or solution design (use /ai-lab:design), or to change an approved brief (use /ai-lab:change-request).
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — define (Phase 2: definition)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — follow `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8: read with Read/Glob/Grep, edit with Write/Edit, Bash only for `LAB` and `git log`).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | `phase: 2-definition` |
| `docs/lab/01-discovery/discovery.md` | `approved` — or, brownfield, GATE-1 `skipped` and `00-intake/onboarding.md` approved (the product exists; onboarding replaces discovery) |
| `docs/lab/01-discovery/challenge.md` | `approved` (Standard/Full; not for a brownfield entry) |
| `docs/lab/risks.md` | exists, `draft` (Standard/Full; render it if a brownfield entry has none) |

Otherwise stop with the `BLOCKED` report. Read tier and profiles from `state.md`, and the "NFR & compliance checklist" of each active profile.

Files by tier: **Lite** → `brief.md` only (its Quality bar and Risks sections replace `nfr.md` and `risks.md`). **Standard / Full** → `brief.md`, `nfr.md`, `risks.md`.

## Procedure

### 1. Open or resume
Start with `LAB summary` — it shows the state, the last gates and integrity problems. Do not list or print files with shell commands; read the artifacts you need with Read.
Render whichever files are missing (`LAB render brief|nfr --tier <tier> --profiles <list> --out docs/lab/02-definition/<file>.md`). If drafts exist, read them and continue from the first incomplete step; tell the owner where you resume.

### 2. Draft the brief from what is known — before asking anything
Derive from intake, discovery, challenge, and the GATE-1 conditions:
- **Problem and value**; **Goals** `G-nn` (outcomes, not features; 1–4).
- **Success metrics** `M-nn`, each with a target and a measuring method, each citing a goal. Reuse kill criteria where they measure the same thing.
- **Requirements** `R-nnn` — functional, one behavior each, written as what (not how), priority must/should/could, each citing the goal it serves.
- **Scope** (R IDs in this delivery), **Non-goals** (include the alternatives rejected at discovery and anything the owner explicitly excluded).
- **Constraints** `C-nn` — GATE-1 conditions, budget, deadline, mandated platforms, owner time.
- **Lite:** **Quality bar** (`NFR-nnn`, the 3–6 that matter, each citing a G or C) and **Risks** (`RISK-nnn`, carried from discovery).

Use `LAB next-id <PREFIX> [<PREFIX> …]` (several prefixes in one call) for every new ID. Where information is missing, write `[NEEDS CLARIFICATION: …]` — never a guess.

### 3. Owner rounds on the brief
Under `interaction.md`, ask only what changes the brief, highest impact first: numeric targets for metrics, the must/should/could cut, scope edges and non-goals, constraint values. Prefer proposing a value with its reasoning and asking the owner to confirm or pick another. Update the brief after every round.

### 4. NFRs (Standard / Full)
Walk every line of every active profile checklist, plus the universal list (performance, availability, security, privacy, compliance, platform terms, cost, operations, failure modes, data, third-party, accessibility). Each line becomes an `NFR-nnn` row (measurable, with a verification method, citing a G or C), a `RISK-nnn`, or a **Not applicable** line with a reason.
- **Compliance and platform terms:** for each law or platform term that applies, cite its source URL — use WebSearch/WebFetch on the official source. If you cannot verify it, write `[NEEDS CLARIFICATION: verify <obligation> in <source>]`. Never state a legal obligation from memory alone.
- **Operating cost:** one row per paid dependency, unit cost with the pricing-page URL, expected volume (from discovery), monthly cost, and cost at 10×. Unknown volumes → ask the owner.
- **Third-party dependencies:** failure impact and fallback for each.
- **Data protection assessment** (Full, when the project processes personal data of others): fill the section — data, purpose and lawful basis, retention, access, transfers, and whether a formal DPIA is needed (official source). Each obligation becomes an NFR row.
Then one owner round (≤ 5 questions) on the NFR values with the highest uncertainty (availability target, data retention, latency, budget ceiling…).

### 5. Risk register (Standard / Full)
Update `risks.md`: keep the discovery seeds, add risks from NFR work (unverified terms, cost spikes, single dependencies). Every risk gets a response; for **accept**, the owner must accept it explicitly — collect those acceptances in one multiSelect question.

### 6. Full tier: challenge the brief
Invoke **`ai-lab:idea-challenger`** with:
> Mode: brief. Lab root: docs/lab. Tier: full. Profiles: <list>. Check docs/lab/02-definition/brief.md against the approved discovery and challenge (brownfield with discovery skipped: against the approved onboarding.md). Return your report in your fixed output format.
Save it as a record (`LAB render review … --out docs/lab/reviews/brief-challenge-<n>.md`, kind `challenge`). Present the findings; apply what the owner accepts.

### 7. GATE-2
Follow `gate-procedure.md`:
- Mechanical check, then reviewers from `${CLAUDE_PLUGIN_ROOT}/rules/tiers.json` → `reviewers.2-definition` for the tier. For **`ai-lab:gap-auditor`** use:
  > Scope: 2-definition. Artifacts: <paths>. Tier: <tier>. Profiles: <list>. lab_check output: <paste the output of LAB check>. Audit them and return your report in your fixed output format.
  Save its report as `docs/lab/reviews/definition-audit-<n>.md` (kind `audit`). Fix blockers with the owner; majors are fixed or become accepted `RISK-nnn`.
- Artifacts for approval: `brief` (+ `nfr`, `risks` at Standard/Full). None may contain `[NEEDS CLARIFICATION]` — resolve them with the owner or turn them into explicit `C-nn` assumptions or accepted risks first; `LAB open-gate GATE-2 --artifacts …` refuses otherwise.
- If this phase changed a decision from an approved discovery artifact (a kill criterion, a GATE-1 condition), apply step 8 of `gate-procedure.md` (a `Supersedes:` line in the brief, confirmed in the owner's gate answer).
- **Lite only:** design is skippable. Add a second question to the gate: "Skip the design phase?" — *Skip (Recommended when the solution is obvious and fits in the work items)* · *Run /ai-lab:design*.
- Record: `LAB gate GATE-2 --decision approved --artifacts <ids> --words "…" --next-phase 3-design --next-action "/ai-lab:design — …"`. On a Lite skip, then `LAB gate GATE-3 --decision skipped --words "<owner's words>" --next-phase 4-planning --next-action "/ai-lab:plan — …"`.

### 8. Report
At most 8 lines: goals, requirement count by priority, top 3 risks, audit verdict, next command.

## Output contract
| File | Sections written | Status after GATE-2 |
|---|---|---|
| `docs/lab/02-definition/brief.md` | all | `approved` |
| `docs/lab/02-definition/nfr.md` (Standard/Full) | all | `approved` |
| `docs/lab/risks.md` (Standard/Full) | Risks | `approved` |
| `docs/lab/reviews/definition-audit-<n>.md`, `brief-challenge-<n>.md` (Full) | records | — |
| `docs/lab/reviews/gate-2-definition-<n>.md` | gate summary | record |
| `docs/lab/state.md` | phase, next_action, gate-log rows (GATE-2, and GATE-3 `skipped` if chosen) | — |

## Stop conditions
- Required inputs missing or wrong phase → `BLOCKED`, nothing written.
- The owner stops mid-way → save drafts, set `next_action: "/ai-lab:define — resume at step <n>"`, stop.
- `[NEEDS CLARIFICATION]` markers remain that the owner cannot resolve now → do not open the gate; list them in the report and stop.
- Owner rejects GATE-2 → `LAB gate GATE-2 --decision rejected …`, stop.
