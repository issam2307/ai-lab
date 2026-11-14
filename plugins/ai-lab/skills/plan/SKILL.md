---
name: plan
description: Run AI LAB Phase 4 (planning) - write the Definition of Ready and Definition of Done (quality.md) from the sizing rules, the profile and the NFRs; have the backlog-planner agent slice the approved scope and design into ordered work items that obey the sizing rules; review the backlog with the owner; run the readiness review on the first slice (later waves are reviewed before they start); and run GATE-4, which approves the backlog and the ready items. Use when docs/lab/state.md is at phase 4-planning, or the owner asks to plan, slice, break down or estimate the work. Resumes existing drafts. Do not use before the design is approved or skipped (use /ai-lab:design), to check or approve single items later (use /ai-lab:check-readiness), or to change an approved plan (use /ai-lab:change-request).
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — plan (Phase 4: planning)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — follow `sizing.md`, `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8: read with Read/Glob/Grep, edit with Write/Edit, Bash only for `LAB` and `git log`).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | `phase: 4-planning` |
| `docs/lab/02-definition/brief.md` (+ `nfr.md` Standard/Full, unless GATE-2 was `skipped` at a brownfield planning entry) | `approved` |
| `docs/lab/03-design/*`, `docs/lab/decisions/*` | `approved` — or a GATE-3 `skipped` row in the gate log |

Otherwise stop with the `BLOCKED` report. Read tier and profiles from `state.md`.

Files (all tiers): `04-plan/quality.md`, `04-plan/backlog.md` (Lite: delivery order and coverage only; Standard: + epics; Full: + milestones), `04-plan/items/WI-nnn-<slug>.md`.

## Procedure

### 1. Open or resume
Start with `LAB summary`. Read what you need with Read — never list or print files with shell commands.
Render what is missing: `LAB render quality --tier <tier> --profiles <list> --out docs/lab/04-plan/quality.md`, same for `backlog`. If drafts or items exist, resume at the first incomplete step and say so.

### 2. Definition of Ready and Done (`quality.md`) — this skill writes it
- **DoR:** the base is fixed (sizing rules + readiness PASS). Add only project-specific conditions that an item must meet before it starts (a sandbox account, test data, a licence check, a design asset) — each with its reason. Lite: usually none.
- **DoD:** keep the base lines; add each active profile's "DoD additions"; add one line per NFR that work items must prove (cite the `NFR-nnn` and its threshold and evidence); keep the tier lines. Every line is checkable with evidence named in **Evidence expected**.
- Owner round only if a DoD line costs real effort and is not already required by an approved NFR or constraint (e.g. a coverage threshold, an end-to-end test environment): ask it as a decision question. Otherwise state the DoD and move on.

### 3a. Outline first (planner, no files)
Invoke **`ai-lab:backlog-planner`** (Agent tool, `subagent_type: "ai-lab:backlog-planner"`, `run_in_background: false` — every agent call in this skill is in the foreground) with:
> Mode: outline. Lab root: docs/lab. Tier: <tier>. Profiles: <list>. Owner decisions so far: <Q-nnn — answer, one line each>. Write the outline into docs/lab/04-plan/backlog.md (no item files) and return it in your fixed output format.
Check the outline before any item is written: the **Shared contracts** (every format, rule or interface more than one item relies on — each cites the design section that defines it or is written once in the backlog's Shared contracts section; items link it instead of each restating or inventing it), the **total hours** against the time constraints (`C-nn`, owner hours per week × weeks, kill criteria on effort), the number of items, and the first slice. Show it to the owner in ≤ 15 lines and ask one decision question: *Write the items as outlined (Recommended only if the total fits)* · *Trim to fit (the planner's cut list)* · *Change the order or the first slice (say how)*. A plan that does not fit the owner's time is never written as is. Record the answer as a `Q-nnn` row in the backlog's **Planning decisions** and apply a trim to `backlog.md` (planner `revise`, or yourself when it only removes rows) **before** step 3b: the backlog is the approved outline the items are written from.

### 3b. Write the items (planner, pass 1)
Before the first planner call: record the outline answer (`Q-nnn` row in **Planning decisions**) and `LAB set docs/lab/state.md next_action="/ai-lab:plan — resume at step 3b (items from the approved outline)"`. **Batches:** more than 10 outlined items → planner calls of ≤ 10 items each, in delivery order, one after the other (each prompt names its item IDs: "Write WI-011…WI-020 only"); on resume, Glob the item files and continue with the first missing ID.
Render the work-item template for each active profile: `LAB render work-item --tier <tier> --profiles <profile>` (one call per profile; it prints to the terminal). Invoke the planner again:
> Mode: draft. Lab root: docs/lab. Tier: <tier>. Profiles: <list>. Approved outline: docs/lab/04-plan/backlog.md (Q-nnn). Owner decisions so far: <…>. Rendered work-item template per profile: <paste each, headed by its profile name>. Write backlog.md and the work items exactly for this outline and return your report in your fixed output format.

If it returns `BLOCKED`, fix what is yours or stop and report.

**Who edits items:** the planner, always — through a `revise` pass with the full list of changes. You edit an item yourself only for a mechanical fix (a broken link or anchor, a typo in an ID). Editing items in the main thread skips the planner's sizing discipline and is how items outgrow their budget.
**New external facts** found while planning (an SDK's behaviour, an API limit, a library detail) never go into an item on your own authority: cite the URL and either ask the owner or write them as an assumption `A-nnn` the readiness review can see.

### 4. Mechanical check
`LAB check`. Item errors (sizing S2–S8, links, traces, order, coverage) go back to the planner in **one** `revise` pass listing every error; fix trivial ones (a typo in a link) yourself.

### 5. Owner review of the backlog
Show the owner, in ≤ 15 lines: items by wave (ID, title, size, flags), milestones (Full), coverage gaps. Then ask, under `interaction.md` (decision questions, recommended option first):
- the planner's **Decisions for the owner**;
- every **coverage gap**: deliver (another item) · defer (`deferred — Q-nnn` in Coverage, plus a `Supersedes:` line in the backlog if the brief had it in scope) · drop through `/ai-lab:change-request`. Deferring an in-scope requirement is the owner's call, never yours.
- Full tier: the milestone cut, if the planner proposed alternatives.
Record each answer as a `Q-nnn` row (`LAB next-id Q`) in the backlog's **Planning decisions** table, then apply all of them in **one planner `revise` pass before step 6** — readiness never reviews items that still miss an owner answer.
Implementation details the planner fixed *inside* the design's boundaries (a function signature, a file name, a message text) stay in the items as "Planner decisions" — the readiness review checks them, the owner sees them at GATE-4. Anything that changes an approved artifact (a design rule, a DoR timing, an NFR verification) is a `Supersedes:` question under `gate-procedure.md` step 8 — never "stated and not contested".

### 6. Readiness on the first slice
**Scope:** at most 15 items — the first milestone's items (Full), otherwise the earliest waves of the delivery order up to 15 items (all items when there are 15 or fewer). Later items stay `draft`; each wave is reviewed and approved with `/ai-lab:check-readiness` before it starts (state it in the gate summary). Reviewing items long before they start is expensive and goes stale with every change request.
Follow `${CLAUDE_PLUGIN_ROOT}/skills/check-readiness/SKILL.md` steps 1–4 in **plan mode** on those items (no approval question). Then:
- **Before revising**, show the verdict table and ask one `AskUserQuestion` with `multiSelect: true`: "Which CONCERNS items do you accept as they are?" — **one option per CONCERNS item**, its label the item ID and its description the concern (more than 4 items → several questions of ≤ 4 options). Never a single "fix all / accept all" choice. Accepted CONCERNS items are not revised and not re-reviewed.
- FAIL items, the blocker/major findings of the CONCERNS items the owner did not accept, and owner changes from step 5 → **one** planner `revise` round with that list, then re-review only the items whose text changed (pass 2). Findings that repeat across items (the same missing rule, format or duration) are fixed once in the backlog's **Shared contracts** and linked, not item by item. A round with more than 8 items to revise is split into planner calls of ≤ 8 items each, run one after the other in item order; before the first, `LAB set docs/lab/state.md next_action="/ai-lab:plan — resume at step 6 (revise)"` so an interrupted round can resume. Any edit to an item makes its readiness record stale (`lab_check` shows `(stale)`): only items with a current PASS/CONCERNS record can be approved.
- After pass 2, anything still not PASS goes to the owner as **one** decision (`gate-procedure.md` step 2): fix now yourself · approve as CONCERNS (CONCERNS only — a FAIL item is never approved) · leave the item in draft (it is excluded from GATE-4 and its requirement shows as a coverage gap until fixed).

### 7. GATE-4
Follow `gate-procedure.md`:
- `LAB check` must show 0 errors (coverage is an error once the backlog is in review).
- Reviewers from `tiers.json` → `reviewers.4-planning` beyond readiness: **Full** → **`ai-lab:gap-auditor`**:
  > Scope: 4-planning. Artifacts: docs/lab/04-plan/quality.md, docs/lab/04-plan/backlog.md, docs/lab/04-plan/items/. Tier: full. Profiles: <list>. lab_check output: <paste>. Check that the DoD proves every NFR, that milestones and release criteria match the goals and metrics, that no in-scope requirement is silently thinned, and that risk-flagged work has rollback. Return your report in your fixed output format.
  Save as `docs/lab/reviews/plan-audit-<n>.md`; owner responses as in the other phases.
- Artifacts for approval: `quality`, `backlog`, and every first-slice item with a PASS/CONCERNS readiness record **without** `risk_flags`. `LAB open-gate GATE-4 --artifacts quality,backlog,WI-001,…` (include the risk-flagged items too: open-gate moves them to in-review).
- Gate summary `docs/lab/reviews/gate-4-planning-<n>.md`: items table (ID, size, readiness verdict, flags), coverage, DoD additions, accepted CONCERNS.
- Ask in `AskUserQuestion` calls of up to 4 questions:
  1. "Approve GATE-4 — quality, backlog and <n> ready items?" — Approve · Approve with changes · Reject.
  2. Risk-flagged items: multiSelect questions "Which of these risk-flagged items do you approve?" — **one option per item** (label `<WI>`, description `<flags>; rollback: <one line>`), ≤ 4 options per question. Each item is still approved by its own selection; unselected items stay in draft.
- Record, in this order:
  1. each selected risk-flagged item alone: `LAB approve-items --items <WI> --gate GATE-4 --words "<the owner's answer to that question>"` (one call and one gate-log row per item);
  2. `LAB gate GATE-4 --decision approved --artifacts quality,backlog,<unflagged items> --words "…" --next-phase 5-enablement --next-action "/ai-lab:generate-team — generate the execution team and conventions"`.
  Risk-flagged items the owner did not approve: `LAB set <item file> status=draft`; they stay out until `/ai-lab:check-readiness <WI>` approves them.

### 8. Report
At most 8 lines: items by size and wave, first item to start, accepted CONCERNS, deferred requirements, next command.

## Output contract
| File | Written by | Status after GATE-4 |
|---|---|---|
| `docs/lab/04-plan/quality.md` | this skill | `approved` |
| `docs/lab/04-plan/backlog.md` | planner (+ owner decisions by this skill) | `approved` |
| `docs/lab/04-plan/items/WI-nnn-<slug>.md` | planner | `approved` (ready ones), `execution: todo` |
| `docs/lab/reviews/<WI>-readiness-<n>.md`, `plan-audit-<n>.md` (Full), `gate-4-planning-<n>.md` | this skill | record |
| `docs/lab/state.md` | `LAB gate`, `LAB approve-items` | — |

## Stop conditions
- Required inputs missing or wrong phase → `BLOCKED`, nothing written.
- The owner stops mid-way → save drafts, `LAB set docs/lab/state.md next_action="/ai-lab:plan — resume at step <n>"`, stop.
- `[NEEDS CLARIFICATION]` the owner cannot resolve now → the affected items stay in draft; the gate opens only if no approved artifact keeps a marker.
- Owner rejects GATE-4 → `LAB gate GATE-4 --decision rejected …`, stop.
