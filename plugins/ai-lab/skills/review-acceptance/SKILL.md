---
name: review-acceptance
description: Review a delivered AI LAB work item for acceptance - mark it delivered, run every verification command the item names and capture the evidence, have the acceptance-reviewer agent judge each acceptance criterion and Definition of Done line on that evidence, then ask the owner to accept or reject and record the decision. Use when an item has been implemented (normally called by the project's /<slug>-deliver skill), or the owner asks to review, verify or accept WI-nnn. Do not use before the item is approved and started (use /ai-lab:check-readiness), or to change the item (use /ai-lab:change-request).
argument-hint: "WI-nnn"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git status *) Bash(git diff *) Bash(git log *)
---

# AI LAB — review-acceptance

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — `interaction.md`, `failure-behavior.md`, `status-rules.md`, `sizing.md` (per-item escalation), `artifact-contract.md` (§8).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| Item `$ARGUMENTS` | `status: approved`, `execution: in-progress` or `delivered` |
| `docs/lab/04-plan/quality.md` | `approved` |

Otherwise stop with the `BLOCKED` report (not started → `/ai-lab:check-readiness start <WI>`).

## Procedure

### 1. Mark delivered
Read the item. If `execution: in-progress`: `LAB set <item file> execution=delivered`.
Ask the caller (or the owner, when run directly) for the delivery notes if you do not have them: the implementer's report, deviations, owner decisions taken during delivery.

### 2. Capture evidence (this skill runs the checks — not the executor's word)
`n` = next attempt number for this item. `LAB render evidence --tier <tier> --profiles <profile> --out docs/lab/evidence/<WI>-<n>.md`; fill `id` (`<WI>-<n>`), `subject`, `verdict: recorded`, `date`.
- **Change:** `git diff --stat <base_commit>` (from the item's front-matter) and `git status --short` for new files.
- **Verification runs:** run, from the project root, every `Verify:` command of every AC and every command in the item's **Verification** section, in order. One row each: check, command, exit code, the output lines that matter (≤ 10). Commands come from the approved item — run them as written; if one needs a secret, network access to a real account, or an irreversible action, do not run it: ask the owner to run it (or its dry-run variant) and paste the result, as a fact question.
- **Manual checks** (visual review, QA checklist, a sample judged by the owner): ask the owner, one fact question per check, and record the answer with the date.
- **NFR evidence:** risk-flagged items, and at Full every item that traces an NFR — one row per traced NFR with its evidence (the measurement or check the NFR names). Risk-flagged items also confirm the Rollback path still applies to what was built.
- **Executor notes:** deviations and owner decisions from the delivery notes.

### 3. Acceptance review
Invoke **`ai-lab:acceptance-reviewer`** (`subagent_type: "ai-lab:acceptance-reviewer"`):
> Item: <path>. Evidence: docs/lab/evidence/<WI>-<n>.md. Base commit: <sha>. Changed files: <list>. Tier: <tier>. Executor report: <paste>. Judge the delivery and return your report in your fixed output format.
Save its report as `docs/lab/reviews/<WI>-acceptance-<n>.md` (template `review.md`, kind `acceptance`, verdict ACCEPT or REJECT, reviewer `ai-lab:acceptance-reviewer`).

### 4. Owner decision
Show: the verdict, the per-criterion table (one line per AC/DoD line), the blocker and major findings. Then ask with `AskUserQuestion` — the owner's answer is the only thing that accepts work:
- Verdict **ACCEPT** → *Accept (Recommended)* · *Reject (say what is wrong)*.
- Verdict **REJECT** → *Reject and rework (Recommended)* · *Dispute a finding (give the reason)*. An item is never accepted on a REJECT verdict. A dispute sends the owner's reason to the reviewer for one more pass (at most two passes per attempt), saved as a new record.
Record: `LAB accept-item <WI> --decision accepted|rejected --words "<owner's answer, verbatim>"`.
**A check that cannot pass as written** (a Verify command or DoD line that is wrong for reasons outside the item — e.g. it compares against a state no item can produce) is never worked around or reinterpreted: it is NOT MET, and the owner decides — *reject* · *accept and fix the check through `/ai-lab:change-request` now (Recommended)*. The CR fixes the line for every later item.
Append the reviewer's **Deferred candidates** to `docs/lab/deferred.md` (one row each, `Found during: <WI> acceptance`).

### 5. Next
- All items accepted (`LAB summary`) → `LAB set docs/lab/state.md next_action="/ai-lab:release-readiness — all items accepted"`.
- Otherwise → `next_action="/<slug>-deliver — next item <WI>"` (or the rework of this one).
Report in ≤ 5 lines: verdict, decision, findings to fix (rejected), next command.

## Output contract
| File | Written |
|---|---|
| `docs/lab/evidence/<WI>-<n>.md` | evidence record |
| `docs/lab/reviews/<WI>-acceptance-<n>.md` | review record |
| item `execution` | `delivered`, then `accepted` / `rejected` via `LAB accept-item` |
| `docs/lab/state.md` | `ACCEPT` gate-log row, `next_action` |
| `docs/lab/deferred.md` | appended rows |

## Stop conditions
- Not approved or not started → `BLOCKED`.
- A verification command cannot run (missing tool, environment) → record it as NO EVIDENCE in the evidence file, tell the owner what is needed; the reviewer will not accept on missing evidence.
- The owner does not answer → record nothing; the item stays `delivered`.
