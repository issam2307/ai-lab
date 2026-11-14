---
id: DESIGN-AILAB
type: design
status: in-review
version: 0.1
depends_on: [docs/notes/phase-0-findings.md]
last_updated: 2026-10-16
---

> **Historical (0.1.x).** 0.2.0 replaced the phases, tiers and gates described here with four steps (shape, plan, build, ship), one interaction rule file and a project profile (type and stage). See AUDIT.md, the README and the CHANGELOG.

# AI LAB — design

AI LAB is a Claude Code plugin that takes a project from a raw description to delivery through gated phases, producing Markdown artifacts in the target repo and generating the project's own execution team. This document is the contract that Phases 2–6 implement.

## 1. Principles

1. **Main thread drives, subagents judge or produce.** Every interaction with the owner (questions, gates, approvals) happens in a skill running in the main thread. Agents run isolated for adversarial review, auditing, and heavy production from approved inputs. **Only the main thread spawns agents**: no AI LAB agent and no generated execution agent has the `Agent` tool.
2. **The owner is the only approver.** No component ever writes `status: approved` except a skill acting on the owner's explicit answer at a gate, and every approval is logged (§5.4). The integrity script flags any approved artifact without a matching log entry.
3. **Stop, never invent.** Missing or contradictory inputs → the component stops and reports what is missing and which skill produces it. Unresolvable points are written as `[NEEDS CLARIFICATION: …]` and block the next gate.
4. **Tier scales depth, not skeleton.** Every project goes through the same phases; the tier decides which artifacts are required and how deep. A phase with nothing required at a tier is skipped with the owner's confirmation, and the skip is logged.
5. **Mechanical before judgment.** Anything a script can check (IDs, links, statuses, required sections, AC count) is checked by `lab_check.py` before an LLM reviewer is spent on it.
6. **Small artifacts.** Every template carries a line budget. Artifacts link to each other by ID and anchor; they never restate each other or restate the code.
7. **Data, not prompts.** Templates, profiles, sizing limits and checklists live in plugin files referenced by path (`${CLAUDE_PLUGIN_ROOT}/…`). Agents and skills hold procedure only.

## 2. Component catalog

### 2.1 Agents (7)

All agents are invoked by full name (`ai-lab:<name>`) from AI LAB skills only; their descriptions say so, to avoid stealing auto-routing from the owner's global agents. `model: inherit` unless noted. None has `Agent`.

| Agent | Responsibility (unique) | Inputs (required status) | Output | Tools |
|---|---|---|---|---|
| `idea-challenger` | Decide whether the project *should exist in this form*: assumptions, fatal flaws, alternatives (incl. "don't build" and "buy"), competitors, kill criteria, go/no-go recommendation. | `discovery.md` (≥ draft); at Full tier also `brief.md` (in-review) | Report returned to the skill (fixed sections, §2.4). Writes nothing. | Read, Glob, Grep, WebSearch, WebFetch |
| `gap-auditor` | Decide whether an *artifact set* is complete and consistent: blind spots (NFR, security, legal/compliance incl. platform terms, operating cost, operations, failure modes, data, third-party dependencies), contradictions, traceability breaks. | The artifact set named by the calling skill + `lab_check.py` output + profile checklist | Findings report (severity, artifact#anchor, fixing skill). Writes nothing. | Read, Glob, Grep |
| `solution-architect` | Produce the solution design from approved definition: architecture / pipeline / process design, data, integrations, UX flows when the profile requires them, verification strategy, ADRs, threat model (Full). | `brief.md`, `nfr.md`, `risks.md` = approved | `03-design/*.md`, `decisions/ADR-*.md`, all `status: draft` | Read, Glob, Grep, Write, Edit, WebSearch, WebFetch |
| `backlog-planner` | Slice approved scope and design into epics and work items that obey the sizing rules; order by dependency; set milestones. | brief, nfr, design = approved; `quality.md` | `04-plan/backlog.md`, `04-plan/items/WI-*.md`, all `status: draft` | Read, Glob, Grep, Write, Edit |
| `readiness-reviewer` | Judge, per work item, whether an executor could deliver it **without inventing a decision nothing records**; enforce the judgment half of the sizing rules. | Work item(s) + linked anchors + `quality.md` + `lab_check.py` output | Verdict per item: PASS / CONCERNS / FAIL with reasons and fixing skill. Writes nothing. | Read, Glob, Grep |
| `acceptance-reviewer` | Judge delivered work against each acceptance criterion and the DoD, using evidence (diff, test/run output, produced assets). Read-only on code. | Approved work item, `quality.md`, diff range, evidence file | Verdict per AC and per DoD line: MET / NOT MET / NO EVIDENCE; overall ACCEPT / REJECT. Writes nothing. | Read, Glob, Grep |
| `codebase-analyst` | Extract from an existing codebase only what an executor cannot cheaply derive: how to build/test/run, conventions that diverge from defaults, observed pitfalls, risky areas, and the current behavior of named target areas. No repo tours. | Repo + scope (target areas) from the calling skill | Findings report (fixed sections, §8). Writes nothing. | Read, Glob, Grep |

### 2.2 Skills (13)

All run in the main thread. Names are invoked as `/ai-lab:<name>`.

| Skill | Phase | Responsibility (unique) | Requires | Writes | Agents used |
|---|---|---|---|---|---|
| `start` | 0 | Single entry point: detect greenfield/brownfield, choose profiles + tier, initialize `docs/lab/`. Routes brownfield to `onboard`. Refuses if `state.md` exists (→ `status`). | — | `state.md`, `00-intake/intake.md` | — |
| `status` | any | Report phase, open gates, integrity problems, blocked items, and the **one** next action. Read-only. | `state.md` | nothing | — |
| `discover` | 1 | Run the discovery interview in rounds, then the adversarial challenge, record kill criteria, run the go/no-go gate. | intake approved | `01-discovery/discovery.md`, `challenge.md`, `risks.md` (seeded) | idea-challenger |
| `define` | 2 | Write brief (goals, requirements, scope, non-goals, metrics), NFRs, constraints, compliance, risk register; audit; run gate. | discovery gate passed | `02-definition/brief.md`, `nfr.md`, `risks.md` | gap-auditor; idea-challenger (Full) |
| `design` | 3 | Brief the architect with owner decisions, review drafts with the owner, audit, run gate. Owns ADR acceptance. | definition approved | via agent: `03-design/*`, `decisions/*` | solution-architect, gap-auditor |
| `plan` | 4 | Instantiate DoR/DoD (`quality.md`), drive slicing, review backlog with owner, run readiness on all items, run gate. | design approved (or skipped) | `04-plan/quality.md`; via agent: `backlog.md`, `items/*` | backlog-planner, (via `check-readiness`) |
| `check-readiness` | 4, 6 | Run `lab_check.py` + readiness review on one item, a list, or all `draft/in-review` items; record verdicts; on owner approval set items `approved`. Also the just-in-time check before execution (deps accepted, linked anchors unchanged). | items exist | `reviews/<WI>-readiness-<n>.md`, item status | readiness-reviewer |
| `generate-team` | 5 | Generate the project's execution agents and its delivery playbook skill from profile + design + conventions; regenerate on change. | plan approved | `.claude/agents/<slug>-*.md`, `.claude/skills/<slug>-deliver/SKILL.md`, `05-enablement/conventions.md`, CLAUDE.md block | codebase-analyst (if code exists) |
| `onboard` | 0→2 | Brownfield intake: survey code, infer intent, confirm with owner, write baseline artifacts, enter the lifecycle at the right phase. | `state.md` with `mode: brownfield` | `00-intake/onboarding.md`, draft `brief.md`, `05-enablement/conventions.md` | codebase-analyst |
| `review-acceptance` | 6 | Run the item's verification commands, capture evidence, get the acceptance verdict, present it; on owner acceptance set `execution: accepted`. | item `approved`, `execution: delivered` | `reviews/<WI>-acceptance-<n>.md`, `evidence/<WI>-<n>.md`, item state | acceptance-reviewer |
| `change-request` | any after 2 | Capture a change, compute impacted IDs via traceability, edit artifacts in place (version bump, back to `in-review`), re-run affected gates; also changes tier/profiles. | ≥1 approved artifact | `changes/CR-*.md`, edits to impacted artifacts | gap-auditor |
| `release-readiness` | 7 | Check that the release scope is accepted, NFR evidence exists, risks are closed or accepted, ops/rollback ready; run the release gate; write delivery notes. | items in scope accepted | `07-delivery/release-<v>.md` | gap-auditor (Standard+) |
| `retrospective` | 7 (or per milestone) | Collect what went well/badly with evidence, write lessons, prune generated agents, mark lab-level lessons for promotion. | ≥1 accepted item | `07-delivery/retro-<n>.md`, `lessons.md`, agent edits | — |

Delivery itself (implementing a work item) is **not** an AI LAB skill: it is the generated `<slug>-deliver` skill in the target project, which chains `check-readiness` → executor agent → `review-acceptance` (§9).

### 2.3 Non-agent components

| Component | Responsibility |
|---|---|
| `scripts/lab_check.py` (Python 3, stdlib) | Mechanical integrity: front-matter schema, ID uniqueness/format, status rules, approval-log match, `depends_on`/trace resolution (incl. `file#anchor`), orphans, unresolved `[NEEDS CLARIFICATION]`, mechanical sizing rules, required sections per tier/profile. Output: text + `--json`. Exit 0 / 1. |
| `templates/` | One template per artifact type; tier-conditional sections marked `<!-- tier: standard+ -->` / `<!-- tier: full -->`; profile sections marked `<!-- profile: processing-pipeline -->`. Skills strip non-applicable sections at instantiation. |
| `profiles/<name>.md` | Profile data (§6). |
| `rules/` | Shared rule files referenced by several components, written once: `sizing.md`, `question-protocol.md`, `status-rules.md`, `failure-behavior.md`. |

### 2.4 Changes from the brief's proposal

| Change | Justification |
|---|---|
| `lab-*` prefix dropped (`start`, `status`) | Namespace `ai-lab:` already provides it. |
| `discovery-interview` + `stress-test` → `discover` | Same phase, same gate; the challenge feeds back into interview rounds — splitting forces a handoff with no isolation benefit (the isolation is the agent). |
| `write-brief` + `define-nfr-and-risks` → `define` | Scope, constraints and NFRs are one decision space with one gate; separate skills duplicated scope handling. |
| `ux-designer` merged into `solution-architect` | UX flows and architecture derive from the same approved inputs and must agree; UX is a profile-triggered section of the design, not a second producer that can contradict the first. |
| `design-solution` → `design`, `plan-backlog` → `plan`, `generate-project-team` → `generate-team`, `onboard-existing-project` → `onboard` | Shorter names under the namespace; no responsibility change. |
| `codebase-analyst` added | Brownfield onboarding and team generation both need a large code read whose result must stay small; doing it in the main thread pollutes the owner's context. |
| `lab_check.py` added | Hard sizing/traceability rules checked by LLM attention alone are not hard rules. |
| DoR/DoD created in Phase 4 (`plan`), not Phase 5 | Readiness is checked in Phase 4 and needs the DoR; Phase 5 keeps conventions and team generation. |
| Execution orchestrator is a generated **skill**, not an agent | It must talk to the owner and spawn agents; only the main thread can do both. |
| *(Phase 4)* Lite keeps a short `backlog.md` (delivery order + coverage) | Dependency order and requirement coverage (including explicit deferrals) are checked mechanically; without a backlog, Lite had no place to record either. |
| *(Phase 4)* Items are approved at GATE-4 together with the backlog; later items through `check-readiness` (`lab_check.py approve-items`) | One owner question per plan instead of one per item; risk-flagged items still get their own question and row. |
| *(Phase 4)* Readiness records store a `basis`; JIT readiness compares it (`lab_check.py jit`) | Makes "linked anchors unchanged" mechanical: a MAJOR version change of any linked artifact makes the readiness stale. |

**Net:** 7 agents, 13 skills (brief proposed 7 + 15).

## 3. Responsibility matrix

`O` = sole owner (decides/produces). `u` = uses the output or invokes. Each row has exactly one `O`; each component owns at least one row.

| Responsibility | start | status | discover | define | design | plan | chk-ready | gen-team | onboard | rev-accept | change | release | retro | challenger | auditor | architect | planner | ready-rev | accept-rev | analyst | lab_check |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Profile/tier selection, state init | O | | | | | | | | u | | u | | | | | | | | | | |
| Where are we / next action | | O | | | | | | | | | | | | | | | | | | | u |
| Discovery interview | | | O | | | | | | | | | | | | | | | | | | |
| Should it exist? kill criteria | | | u | u | | | | | | | | | | O | | | | | | | |
| Brief, scope, metrics, NFR, risks | | | | O | | | | | u | | u | | | | | | | | | | |
| Completeness/consistency audit | | | | u | u | | | | | | u | u | | | O | | | | | | |
| Mechanical integrity | | u | | u | u | u | u | | | u | u | u | | | u | | | | | | O |
| Solution / UX / ADR / threat model | | | | | u | | | | | | | | | | | O | | | | | |
| Gate for design (owner review, ADR acceptance) | | | | | O | | | | | | | | | | | | | | | | |
| DoR / DoD instantiation | | | | | | O | | u | | | | | | | | | | | | | |
| Slicing into work items | | | | | | u | | | | | | | | | | | O | | | | |
| Readiness judgment | | | | | | | u | | | | | | | | | | | O | | | |
| Readiness gate + item approval | | | | | | u | O | | | | | | | | | | | | | | |
| Execution team generation | | | | | | | | O | | | | | | | | | | | | | |
| Code survey (conventions, pitfalls, baseline) | | | | | | | | u | u | | | | | | | | | | | O | |
| Brownfield entry | | | | | | | | | O | | | | | | | | | | | u | |
| Acceptance judgment | | | | | | | | | | u | | | | | | | | | O | | |
| Evidence capture + acceptance gate | | | | | | | | | | O | | | | | | | | | | | |
| Change propagation | | | | | | | | | | | O | | | | | | | | | | |
| Release gate, delivery notes | | | | | | | | | | | | O | | | | | | | | | |
| Lessons + team pruning | | | | | | | | | | | | | O | | | | | | | | |

**Gap check** against "What AI LAB must do": 1 challenge → idea-challenger/discover · 2 questions → discover/define (question protocol) · 3 blind spots → define + gap-auditor + profile checklists · 4 quality (DoR/DoD, review, gates) → plan, check-readiness, review-acceptance, every phase skill · 5 execution-grade artifacts → architect, planner, sizing rules · 6 lifecycle incl. work units → phases 0–7 · 7 execution team → generate-team · 8 brownfield → onboard + analyst. No uncovered item.

## 4. Artifact contract (target project)

### 4.1 Layout

```
docs/lab/
├── state.md                     # phase, tier, profiles, gates, next action, gate log
├── risks.md                     # RISK-nnn register (cross-phase)
├── deferred.md                  # findings outside an item's scope, for later triage
├── lessons.md                   # retro lessons; scope: project | lab
├── 00-intake/intake.md          # (+ onboarding.md for brownfield)
├── 01-discovery/discovery.md    # interview log, assumptions A-nnn, open questions Q-nnn
├── 01-discovery/challenge.md    # challenger report + owner responses, KC-nn, go/no-go
├── 02-definition/brief.md       # G-nn goals, R-nnn requirements, scope, non-goals, metrics M-nn
├── 02-definition/nfr.md         # NFR-nnn incl. security, compliance, cost, operations
├── 03-design/design.md          # architecture / pipeline / process; data; integrations; verification strategy
├── 03-design/ux.md              # profile-triggered
├── 03-design/threat-model.md    # Full tier
├── decisions/ADR-nnnn-<slug>.md
├── 04-plan/quality.md           # DoR + DoD (profile + tier + NFR derived)
├── 04-plan/backlog.md           # EP-nn epics, milestones MS-n, ordering
├── 04-plan/items/WI-nnn-<slug>.md
├── 05-enablement/conventions.md
├── reviews/<WI>-readiness-<n>.md, <WI>-acceptance-<n>.md, gate-<phase>-<n>.md
├── evidence/<WI>-<n>.md
├── changes/CR-nnn-<slug>.md
└── 07-delivery/release-<version>.md, retro-<n>.md
```

Lite tier uses: `state.md`, `intake.md`, `discovery.md` (with challenge section), `brief.md` (one page, with risks section instead of `risks.md`), `quality.md`, a short `backlog.md` (delivery order and coverage only), `items/`, `07-delivery/release-*.md` + `retro-*.md`.

### 4.2 Front-matter

Common (every artifact except `state.md`, `deferred.md`, `lessons.md`):

```yaml
id: R-BRIEF            # stable; file-level ID
type: brief            # one of the template types
status: draft          # draft | in-review | approved | superseded
version: 1.0           # major bump on change after approval
depends_on: [NFR, DESIGN]   # artifact IDs (or path#anchor)
last_updated: 2026-10-16
```

Work items add:

```yaml
profile: saas
epic: EP-02
traces: [R-004, NFR-012]       # ≥1 requirement or NFR
execution: todo                # todo | in-progress | delivered | accepted | rejected
risk_flags: []                 # irreversible | intent-gap | wide-footprint | personal-data | money | external-party
files: [src/billing/invoice.ts, src/billing/invoice.test.ts]
size: S                        # S | M (L is not allowed — split)
```

`status` is the *artifact* review state; `execution` is the delivery state. An item's `depends_on` items must be `execution: accepted` before it may start.

### 4.3 IDs and traceability

| Prefix | Item | Lives in | Must trace to |
|---|---|---|---|
| `G-nn` | goal | brief | — |
| `M-nn` | success metric | brief | G |
| `R-nnn` | functional requirement | brief | G |
| `C-nn` | constraint | brief | — |
| `NFR-nnn` | non-functional requirement | nfr | G or a constraint |
| `KC-nn` | kill criterion | challenge | — |
| `A-nnn`, `Q-nnn` | assumption, open question | discovery | — |
| `RISK-nnn` | risk | risks (brief at Lite) | — |
| `T-nnn` | threat | threat-model | NFR / ADR / RISK |
| `ADR-nnnn` | decision | decisions/ | R / NFR |
| `EP-nn` | epic | backlog | R |
| `WI-nnn` | work item | items/ | R or NFR |
| `AC-n` | acceptance criterion | inside WI | carries its verification |
| `CR-nnn` | change request | changes/ | impacted IDs |

Inline items are written as headings or table rows starting with their ID so `lab_check.py` can index them and resolve `path#anchor`. Rules checked: every R traces to a G; every WI traces to an R/NFR; every R in scope is covered by ≥1 WI by the plan gate; every AC has a verification; no ID is reused; superseded IDs are never deleted.

### 4.4 State file

```yaml
---
type: state
schema_version: 1
lab_version: 0.1.0
project: etsy-shop-bot
mode: greenfield          # greenfield | brownfield
tier: lite
profiles: [automation]
phase: 2-definition       # 0-intake … 7-delivery
phase_status: in-progress # in-progress | awaiting-gate | done
open_gates: []
next_action: "/ai-lab:define — answer Q-004 (refund policy) then finish nfr"
last_updated: 2026-10-16
---
## Gate log
| Gate | Date | Decision | Approved (id@version) | Owner's words |
```

`schema_version` lets future plugin versions migrate artifacts deliberately instead of breaking them.

## 5. Lifecycle and gates

### 5.1 Phases

| # | Phase | Skill | Exit gate asks the owner |
|---|---|---|---|
| 0 | Intake | `start` / `onboard` | Are mode, profiles and tier right? |
| 1 | Discovery & challenge | `discover` | Go / go-with-conditions / no-go, given the kill criteria? |
| 2 | Definition | `define` | Is this the scope, and are these the constraints and risks we accept? |
| 3 | Design | `design` | Do you accept this solution and these ADRs? |
| 4 | Planning | `plan` + `check-readiness` | Approve the backlog and these ready items? |
| 5 | Execution enablement | `generate-team` | Approve the generated team and conventions? |
| 6 | Execution support | `<slug>-deliver`, `check-readiness`, `review-acceptance`, `change-request` | Per item: accept this delivery? |
| 7 | Delivery | `release-readiness`, `retrospective` | Release? Which lessons to promote? |

Phase 6 loops per item; phases 4–7 can loop per milestone.

### 5.2 Required artifacts per tier

| Phase | Lite | Standard | Full |
|---|---|---|---|
| 0 | intake | intake | intake |
| 1 | discovery (≤2 rounds) with challenge section; KC | discovery, challenge, KC | + competitor scan, challenger re-run on brief in Phase 2 |
| 2 | one-page brief incl. risks | brief, nfr, risks; gap-auditor | + compliance section mandatory, data-protection assessment if personal data |
| 3 | skipped unless owner asks (design notes in brief) | design (+ ux by profile), ADRs for structural decisions; gap-auditor | + threat model, ADR for every significant decision |
| 4 | quality (light DoD), backlog (order + coverage), items; readiness on all | quality, backlog with epics, items; readiness on all | + milestones with release criteria; gap-auditor |
| 5 | one executor agent + deliver skill | full team per profile | + security reviewer checks in DoD |
| 6 | lab_check + acceptance review | readiness JIT + acceptance | + NFR evidence per item touching an NFR |
| 7 | delivery note + short retro | release-readiness + retro | + gap-auditor release audit |

**Per-item escalation:** any `risk_flags` value on a work item raises that item to Full treatment (rollback plan, explicit owner approval of that item, NFR evidence) regardless of project tier. **Tier change** goes through `change-request` and re-opens the gates whose required artifact set grew.

### 5.3 Gate procedure (identical for every phase skill)

1. Run `lab_check.py`; fix or report until it exits 0 (or the owner explicitly accepts a listed warning).
2. Run the tier's reviewer agent(s); apply fixes the owner agrees to; record unresolved findings as `Q-`/`RISK-`/`[NEEDS CLARIFICATION]`.
3. Set the phase's artifacts to `in-review`; write `reviews/gate-<phase>-<n>.md` — **one page**: decisions made, open questions, accepted risks, artifacts with versions.
4. Ask the owner with `AskUserQuestion`: Approve / Approve with changes / Reject.
5. On Approve: set listed artifacts `approved`, append a gate-log row (with the owner's words), advance `phase`, set `next_action`. On anything else: stay, record why.

### 5.4 Status rules

- `draft → in-review` by a skill at gate time; `in-review → approved` only in step 5 above; `approved → in-review` only via `change-request` (version bump); `→ superseded` when replaced, keeping the file.
- `lab_check.py` fails if an `approved` artifact's `id@version` has no gate-log row.
- Agents only ever write `draft`.
- A work item is approved only with a PASS/CONCERNS readiness record whose `basis` (the `id@version` of everything it links to) is still current; an item with `risk_flags` is approved alone, in its own gate-log row. Before an item starts, `lab_check.py jit` re-checks approval, readiness basis and dependencies.

## 6. Profiles

`profiles/<name>.md`: YAML front-matter for machine fields, Markdown sections for content agents read.

```yaml
name: processing-pipeline
unit_of_work: pipeline step or experiment
max_files: 4
size_guide: "one pipeline step or one experiment testing one hypothesis"
ux: false
executor_roles: [pipeline-engineer, evaluator]
verification_types: [reproducible-run, eval-metric, visual-review, unit-test]
```

Body sections (fixed headings): `Discovery prompts`, `NFR & compliance checklist`, `Design sections`, `Verification types`, `DoD additions`, `Executor roles`, `Known pitfalls`.

Initial profiles: `saas`, `processing-pipeline`, `digital-product`, `automation`. **Combining:** `profiles: [saas, automation]` — checklists and DoD additions are unioned; each work item picks one `profile`, which selects its template. **Adding a profile** = add a profile file and its `<!-- profile: name -->` blocks in the shared templates (`work-item.md`, `design.md`); `lab_check.py` discovers profiles from the directory; no agent or skill changes. *(Phase 2 refinement: one template per artifact type with profile blocks, instead of one work-item template per profile — avoids duplicating the common sections four times.)*

## 7. Work items

### 7.1 Abstraction

One `type: work-item` with common sections; the profile template adds sections.

Common sections: `Goal` (one sentence) · `Context` (links `path#anchor` only — every piece the executor needs) · `Acceptance criteria` (AC-n, Given/When/Then, each with `Verify:`) · `Files / components` · `Out of scope` · `Verification` (commands/checks) · `Rollback` (when `risk_flags`).

Profile additions: **saas** — API/UI/data touchpoints, migration note · **processing-pipeline** — workflow file, models + hashes, seed, inputs, evaluation metric and threshold · **digital-product** — asset spec (format, dimensions, license), QA checklist · **automation** — trigger, idempotency, failure/retry behavior, external rate limits, dry-run mode. Brownfield/bugfix items add `Current / Expected / Unchanged behavior`.

### 7.2 Sizing rules (`rules/sizing.md`)

| Rule | Check |
|---|---|
| Completable in one executor session | judgment (readiness-reviewer) + `size ∈ {S, M}` + profile size limit; saas guide ≈ ≤500 changed lines excl. tests, ≤8 files |
| 1–5 AC in Given/When/Then; >5 → split | mechanical |
| Small, bounded area; files listed | mechanical (`files` non-empty, ≤ profile limit) + judgment (bounded) |
| No dependency on undelivered items | mechanical (deps exist; at execution time deps `accepted`) |
| Self-contained: context embedded or linked with anchors | mechanical (links resolve) + judgment (nothing missing, no invented decisions) |
| States out of scope and how to verify | mechanical (sections non-empty, every AC has `Verify:`) |

## 8. Brownfield onboarding

1. `start` detects existing code (source files, build manifests, git history) and sets `mode: brownfield` → `onboard`.
2. `onboard` asks the owner for the **next intended change** (target areas) — onboarding is scoped to it.
3. `codebase-analyst` returns: how to build/test/run; stack; conventions that diverge from defaults; observed pitfalls (with file evidence); risky areas; current behavior of the target areas; inferred product intent.
4. The owner confirms or corrects inferred intent (question protocol). Existing docs are linked, never copied.
5. Writes `onboarding.md`, `conventions.md`, a draft `brief.md` (current product + next goals), baseline risks.
6. Entry point chosen with the owner: small, clear change → Planning (brief approved as baseline, design skipped or reduced to touched areas); new capability → Definition.
7. Work items in target areas use the Current / Expected / Unchanged template; "Unchanged" becomes regression checks.

## 9. Generated execution team (`generate-team`)

Writes into the target project (project agents outrank plugin agents):

- `.claude/agents/<slug>-<role>.md` — roles from the profile's `Executor roles` (e.g. saas: `backend-dev`, `frontend-dev`, `test-engineer`; processing-pipeline: `pipeline-engineer`, `evaluator`; digital-product: `asset-producer`; automation: `automation-engineer`). Least-privilege tools, **never `Agent`**. Each agent's body: refuse unless the item is `approved`, its readiness verdict is PASS, and deps are `accepted`; read only the item and its linked anchors + `conventions.md`; obey `quality.md` DoD; write `evidence/` output; never change artifact status; out-of-scope findings → `deferred.md`.
- `.claude/skills/<slug>-deliver/SKILL.md` — the project's orchestrator playbook (main thread): pick next ready item → `/ai-lab:check-readiness` (JIT) → dispatch to the matching executor agent → `/ai-lab:review-acceptance` → owner decision → update `state.md`.
- `docs/lab/05-enablement/conventions.md` — only intent, divergent conventions, observed pitfalls.
- A marked block in the project `CLAUDE.md` pointing to `docs/lab/state.md` and the deliver skill.

Regeneration is idempotent on the generated files; manual edits in a `<!-- keep -->` block survive. `retrospective` prunes rules whose cause is gone or now tool-enforced.

## 10. Lessons loop

`retrospective` writes `lessons.md` entries: `id`, `scope` (`project` | `lab`), evidence, proposed change. Project-scoped lessons are applied immediately (conventions, DoD, agent rules). Lab-scoped lessons are candidates for plugin improvement; the owner promotes one by copying it into this repo's `docs/lessons/inbox.md` (optionally automated via the plugin `userConfig` key `lab_repo_path`).

## 11. Shared rules (written once)

- `rules/question-protocol.md` — max 5 questions per round, one decision each, multiple choice with a recommended option and a one-line "why it matters", ranked by impact × uncertainty; never ask what the repo or artifacts answer.
- `rules/failure-behavior.md` — required-input table check, stop-and-report format, `[NEEDS CLARIFICATION]` usage.
- `rules/status-rules.md` — §5.4.
- `rules/sizing.md` — §7.2.

## 12. Plugin layout (Phase 2 target)

```
.claude-plugin/marketplace.json          # marketplace "ai-lab", plugin source ./plugins/ai-lab
plugins/ai-lab/
├── .claude-plugin/plugin.json           # name ai-lab, version 0.1.0, userConfig.lab_repo_path
├── agents/   (7)
├── skills/   (13, each SKILL.md < 500 lines)
├── templates/   one per artifact type (tier/profile blocks) + generated/{agent,deliver-skill}.md (Phase 5)
├── profiles/    saas.md processing-pipeline.md digital-product.md automation.md
├── rules/       artifact-contract.md tiers.json gate-procedure.md sizing.md question-protocol.md status-rules.md failure-behavior.md
└── scripts/lab_check.py
docs/design/  docs/notes/  docs/lessons/inbox.md
tests/fixtures/<project>/docs/lab/…
README.md  CHANGELOG.md
```

## 13. Risks of this design

| Risk | Mitigation |
|---|---|
| Ceremony kills adoption (prior-art #1 complaint) | Lite = ~6 files; one-page gate summaries; phase skip with owner confirmation; line budgets. |
| Description-based auto-routing picks the owner's global agents | AI LAB agents called by full name only; descriptions state "invoked by AI LAB skills". |
| `${CLAUDE_PLUGIN_ROOT}` unavailable in Bash | Skills pass the expanded path into the script command from their body. |
| Artifact drift from code during execution | Acceptance requires evidence per AC; `change-request` is the only path to edit approved artifacts; JIT readiness re-checks linked anchors. |
| Schema changes break existing projects | `schema_version` in state; migrations documented in CHANGELOG. |

## 14. Owner decisions (2026-10-16)

1. Every agent uses `model: inherit`.
2. Each generated project gets a `<slug>-deliver` skill (not a project-level `orchestrator` override).
3. Lessons promotion is automated in 0.1.0 through `userConfig.lab_repo_path` (type `directory`); empty value → manual promotion.
4. Earlier (Phase 0): agents invoked by full name; Python 3 stdlib script; narrow brownfield scope; marketplace + `plugins/ai-lab/` layout; only the main thread spawns agents.
