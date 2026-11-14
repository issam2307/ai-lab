---
name: discover
description: Run AI LAB Phase 1 (discovery and challenge) - a structured interview with the owner in short rounds, an adversarial challenge of the idea by the idea-challenger agent, measurable kill criteria, and the go / no-go gate. Use when docs/lab/state.md is at phase 1-discovery, or the owner asks to interview, question, stress-test or challenge the project idea. Resumes where it left off if discovery.md already exists. Do not use before /ai-lab:start, to write the brief or requirements (use /ai-lab:define), or for an existing codebase's onboarding (use /ai-lab:onboard).
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *)
---

# AI LAB — discover (Phase 1: discovery and challenge)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — follow `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8: read with Read/Glob/Grep, edit with Write/Edit, Bash only for `LAB` and `git log`).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | `phase: 1-discovery` |
| `docs/lab/00-intake/intake.md` | `approved` |

Otherwise stop with the `BLOCKED` report (`failure-behavior.md`): phase earlier → `/ai-lab:start`; phase later → discovery is closed, use `/ai-lab:change-request` to reopen it.

Read the tier and profiles from `state.md`. Read the "Discovery prompts" and "Known pitfalls" of each active profile in `${CLAUDE_PLUGIN_ROOT}/profiles/`.

## Procedure

### 1. Open or resume
Start with `LAB summary` — it shows the state, the last gates and integrity problems. Do not list or print files with shell commands; read the artifacts you need with Read.
- If `docs/lab/01-discovery/discovery.md` is missing: `LAB render discovery --tier <tier> --profiles <list> --out docs/lab/01-discovery/discovery.md`; fill the title and **Problem** from the intake.
- If it exists: read it and continue from the first incomplete step below (interview log rows → challenge → kill criteria → gate). Tell the owner where you are resuming.

### 2. Interview (rounds)
Build the candidate questions from: the profile discovery prompts, and these universal topics — who has the problem and how badly; what they use today; who pays and how much it is worth; what success looks like in numbers; budget, deadline and platforms already chosen; the owner's available time to run this; what would make the owner stop.

Drop every candidate already answered by the intake, earlier rounds, or the repo. Rank the rest by impact × uncertainty. Ask a round of at most 5 (two `AskUserQuestion` calls if needed), each with a recommended option and a one-line "why it matters", as `interaction.md` requires.

After each round, update `discovery.md` immediately (so an interrupted session can resume):
- one **Interview log** row per question: `| Q-nnn | <round> | <question> | <answer> | <date> |` (get IDs with `LAB next-id Q`);
- new **Assumptions** (`A-nnn`) — anything the plan relies on that the answers did not prove, with confidence and a test;
- **Open questions** that remain.

Round limits: Lite 2, Standard 3, Full 5. Stop earlier when the remaining questions would not change the brief. Unasked or unanswered questions become open `Q-nnn` rows.

### 3. Challenge
Invoke the agent **`ai-lab:idea-challenger`** (Agent tool, `subagent_type: "ai-lab:idea-challenger"` — never a similarly named global agent) with this prompt:
> Mode: discovery. Lab root: docs/lab. Tier: <tier>. Profiles: <list>. Challenge the project described in docs/lab/00-intake/intake.md and docs/lab/01-discovery/discovery.md. Return your report in your fixed output format.

If it returns `BLOCKED`, fix what it names (usually a missing interview) and invoke it again once; if it is still blocked, stop and report.

Write its report:
- **Standard / Full** — `LAB render challenge --tier <tier> --profiles <list> --out docs/lab/01-discovery/challenge.md` and fill each section from the report; assign `KC-nn` IDs to kill criteria.
- **Lite** — summarize the report in the **Challenge** section of `discovery.md` (bet, top 3 assumptions, flaws, alternatives, verdict) and fill **Kill criteria** there.

### 4. Owner responses
Present the findings that matter (top assumptions, fatal-flaw candidates, and the verdict) with your recommended response to each — *accept the risk* · *test it first (becomes a kill criterion or an early work item)* · *change the idea* · *disagree (give the reason)*. Collect the responses with `AskUserQuestion`: first one multiSelect per group of ≤ 4 findings, "Which of these do you answer as recommended?" (each option the finding and its recommended response); then ask each finding left unselected, and every *accept the risk*, individually. Then ask the challenger's "Questions for the owner" that are still open, under the question protocol.

Every finding the owner must respond to gets an explicit answer — never record a response, a risk acceptance or a kill criterion by inference (`interaction.md` rule 9). Record each response in the **Owner response** column (Standard/Full) or next to the finding (Lite). If the owner changes the idea, update the Problem and the affected assumptions, and invoke the challenger once more on the changed idea.

Confirm the kill criteria in one multiSelect question (keep / drop each); every kept criterion must be measurable and time-boxed.

### 5. Seed the risk register (Standard / Full)
`LAB render risks --tier <tier> --profiles <list> --out docs/lab/risks.md` if missing. Add one `RISK-nnn` row for each accepted fatal-flaw candidate and each low-confidence assumption the owner accepted. Leave `risks.md` in `draft` — it is approved at GATE-2. (Lite has no risk register; `/ai-lab:define` carries these risks into the brief.)

### 6. GATE-1 (go / no-go)
Follow `gate-procedure.md` with these specifics:
- Reviewers: none beyond the challenge already run.
- Artifacts for approval: `discovery` (+ `challenge` at Standard/Full).
- Fill **Go / no-go** in `discovery.md` only after the owner answers.
- The question offers: **Go** · **Go with conditions** (conditions recorded in Go / no-go and as `C-nn` candidates for the brief) · **No-go** · **Reject (redo discovery)**. Recommend the option matching the challenger's verdict unless the owner's responses changed it.
- Open with `LAB open-gate GATE-1 --artifacts discovery[,challenge]`.
- On Go: `LAB gate GATE-1 --decision approved …`; on Go with conditions: write the conditions in **Go / no-go** first, then `--decision go-with-conditions`. Both use `--next-phase 2-definition --next-action "/ai-lab:define — write the brief, NFRs and risks"`.
- On No-go: `LAB gate GATE-1 --decision no-go …` (`gate-procedure.md`).

### 7. Report
At most 8 lines: decision, the 3 riskiest assumptions and their kill criteria, the next command.

## Output contract
| File | Sections written | Status after GATE-1 |
|---|---|---|
| `docs/lab/01-discovery/discovery.md` | Problem, Interview log, Assumptions, Open questions, (Lite: Challenge, Kill criteria), Go / no-go | `approved` |
| `docs/lab/01-discovery/challenge.md` (Standard/Full) | all, from the challenger report + owner responses | `approved` |
| `docs/lab/risks.md` (Standard/Full) | Risks (seeded) | `draft` |
| `docs/lab/reviews/gate-1-discovery-<n>.md` | gate summary | record |
| `docs/lab/state.md` | phase, phase_status, next_action, gate-log row | — |

## Stop conditions
- Required inputs missing or wrong phase → `BLOCKED`, nothing written.
- The owner stops answering mid-interview → save what you have, set `next_action: "/ai-lab:discover — resume interview (round <n>)"`, stop.
- The challenger is blocked twice → stop and report what it needs.
- No-go or Reject at GATE-1 → record and stop.
