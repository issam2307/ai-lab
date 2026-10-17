# Gate procedure

Every phase skill ends with this procedure. `LAB` = the checker command defined at the top of the skill (unquoted).

1. **Mechanical check.** Run `LAB check`. Fix every error the skill owns; anything owned by another phase → report and stop. Warnings are listed in the gate summary.
2. **Reviews.** Invoke the reviewer agents that `rules/tiers.json` → `reviewers` lists for this phase and tier, by full name (`ai-lab:<agent>`). Save each report as a record in `docs/lab/reviews/` (template `review.md`) — except the `idea-challenger` report in `discover`, which *is* `challenge.md` (or the Challenge section of `discovery.md` at Lite). Present findings to the owner in priority order; apply the fixes the owner accepts; turn the rest into `Q-nnn`, `RISK-nnn` (accepted) or `[NEEDS CLARIFICATION]`.
   **Price the fixes before recommending them.** For each fix that adds work, state its effort (ask the producing agent, or estimate S/M/L with hours) and the running total against the time and budget constraints (`C-nn`) and kill criteria. Never recommend "fix all" when the total would break a constraint or a kill criterion — recommend the fixes that fit and offer the rest as accepted risks or deferrals.
   **At most two passes per reviewer per gate.** A second pass is run only if the first returned FAIL (or blockers were fixed), and it is a **verification pass**: the reviewer gets the pass-1 findings and the files the fixes touched, checks that each finding is fixed and that the fix contradicts nothing it touches — it does not re-audit everything. After the second pass, present all remaining findings as **one** decision: fix now (and open the gate without a third pass) · accept them as risks · defer them as `Q-nnn`.
3. **In review.** `LAB open-gate GATE-n --artifacts <id,id>` — it refuses artifacts that still contain placeholders or `[NEEDS CLARIFICATION]`, sets them to `in-review`, and sets the state to `awaiting-gate`. It must report zero errors.
4. **Gate summary.** Write `docs/lab/reviews/gate-<phase>-<n>.md` (template `gate-summary.md`): one page — decisions, open questions, accepted risks, artifacts with versions. Show it to the owner.
5. **Ask.** One `AskUserQuestion`: "Approve GATE-n for <id, …>?" — options: Approve (Recommended only if zero errors and no blocking question), Approve with changes, Reject. GATE-1 offers Go · Go with conditions · No-go · Reject instead.
6. **Record — only with the gate command,** never by editing statuses or the gate log by hand:
   ```
   LAB gate GATE-n --decision <decision> --artifacts <id,id> --words "<owner's answer, verbatim>" --next-phase <phase> --next-action "<command — reason>"
   ```
   It sets statuses and versions (`1.0` at first approval), appends the gate-log row, and updates `phase`, `phase_status`, `open_gates`, `next_action` in one step, then runs `check`.
   | Owner's answer | `--decision` | `--next-phase` |
   |---|---|---|
   | Approve | `approved` | next phase |
   | Approve with changes | apply the changes, rerun steps 1, 3, 4, then `approved-with-changes` | next phase |
   | Go with conditions (GATE-1) | record the conditions in the artifact first, then `go-with-conditions` | next phase |
   | Reject | `rejected` (artifacts back to `draft`) | — |
   | No-go (GATE-1) | `no-go` (state `done`; restart only through `change-request`) | — |
   **Work items** in `--artifacts` must have a current PASS/CONCERNS readiness record; a risk-flagged item is never in a multi-artifact row — approve it first, alone, with `LAB approve-items --items <WI> --gate GATE-n --words "…"`.
7. **Skip.** A phase listed as `skippable` for the tier (or `brownfield_skippable`, for a brownfield onboarding) may be skipped only by asking the owner explicitly — `lab_check.py gate` refuses any other skip: `LAB gate GATE-n --decision skipped --words "…" --next-phase <phase after it>`.
8. **Superseding an earlier decision.** When work in this phase needs to change a decision recorded in an already-approved artifact (a kill criterion, a condition, a scope line, a design detail), do not edit that artifact. Ask the owner first, as its own decision question when the need appears: *supersede (state the new rule)* · *keep the approved decision (and adapt this phase's work)* · *change request*. Only on *supersede* write `Supersedes: <ID or file#anchor> — <new rule> (Q-nnn)` in this phase's artifact and list it under "Decisions made" in the gate summary. A change that **weakens** an approved requirement, NFR value or constraint is never a supersede: it goes through `change-request`.

**Change requests reset the pass count.** Artifacts reopened by a CR are audited at the CR gate (Standard/Full) or, when the CR lands before their phase gate, at that gate — earlier audit passes do not count against the two-pass limit for what the CR changed.

**Phase 6 has no single gate.** `GATE-6` is never recorded: execution is gated per item — `READY` rows (approval), the just-in-time check at start, and `ACCEPT` rows (the owner's acceptance). The phase ends at `GATE-7`.
