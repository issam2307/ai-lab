---
name: release-readiness
description: Run the AI LAB release gate (GATE-7) - check that the release scope (all items, or one milestone) is accepted with evidence, that every in-scope requirement is delivered or explicitly deferred, that NFR evidence exists, that open risks and deferred findings are triaged, and that a rollback path exists; audit at Standard/Full; write the release note; ask the owner to release. Use when all items (or a milestone's items) are accepted, or the owner asks whether we can release or ship. Do not use while items in scope are still being delivered (use /<slug>-deliver) or for the retrospective (use /ai-lab:retrospective).
disable-model-invocation: true
argument-hint: "[version] [MS-nn]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git log *) Bash(git status *) Bash(git tag --list *)
---

# AI LAB — release-readiness (Phase 7: delivery)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/` — `interaction.md`, `failure-behavior.md`, `gate-procedure.md`, `artifact-contract.md` (§8).
**`interaction.md` wins** over any step below that asks more questions, raises more objections or runs more rounds than it allows.

## Requires
| Input | Condition |
|---|---|
| `docs/lab/state.md` | phase `6-execution` or `7-delivery` |
| Items in the release scope | `execution: accepted` (checked in step 1) |

## Procedure

### 1. Scope and mechanical check
Scope = the milestone in `$ARGUMENTS` (Full tier: one milestone per release), or every non-superseded item. Run `LAB release-check` (with `--milestone MS-nn` when given).
`NOT READY` because items are not accepted → report them with the command that moves each (`/<slug>-deliver <WI>`, `/ai-lab:review-acceptance <WI>`) and stop. Other reasons (coverage, untriaged deferred findings) are handled in steps 2–3.

### 2. Triage what is left
- **Deferred findings** (`docs/lab/deferred.md`, rows not yet triaged): show them as one table with your recommended triage per row — *fix before release (new item through /ai-lab:change-request)* · *ship with it (becomes RISK-nnn, accepted)* · *later (keep, mark "next release")* · *drop (say why)*. Then one multiSelect question per recommendation group ("Which of these do you mark *later*?", ≤ 4 options per question, more → several questions). Rows the owner leaves unselected, and every *ship with it* row (a risk acceptance), are asked individually. Write the decision in the row's **Triage** cell with the date.
- **Requirements** not delivered and not deferred → the owner decides: *hold the release* · *defer (Supersedes line in the release note's Deferred section, confirmed at the gate)*.
- **Risks** (`risks.md`, or the brief's Risks at Lite, plus every "Risks accepted in this phase" section of the design and the backlog): every risk is closed (evidence), mitigated (by which item) or accepted by the owner. An unaccepted open risk gets an explicit owner answer — never by inference.

### 3. Release note
Version: `$ARGUMENTS` or ask (decision question; recommend the next semantic version from `git tag --list` and the scope: new capability → minor, fixes only → patch). `LAB render release --tier <tier> --profiles <list> --out docs/lab/07-delivery/release-<version>.md`; set `id: release-<version>`. Fill:
- **Version in the product:** if the conventions or the code name a version string (`pyproject.toml`, `__version__`, `package.json`, a manifest), check it equals `<version>`. If not, the release waits for an item that bumps it — offer *add a version-bump item through /ai-lab:change-request (Recommended)* · *release without it (recorded as a known limitation)*. Never edit code here.
- **Scope** from the `release-check` table.
- **Readiness checks** with evidence links: items accepted (acceptance records), coverage (backlog Coverage + release-check), NFR evidence (evidence rows per NFR traced by a scoped item; Lite: the brief's Quality bar), risks (step 2), rollback (design **Operability** or conventions; Lite: "previous version tag + how to restore data", from the owner if no artifact says it — fact question).
- **Delivery notes** for the people who receive it: what is new, what changed, known limitations (shipped-with findings), how to roll back.
- **Deferred** from step 2.

### 4. Audit (Standard/Full)
`ai-lab:gap-auditor` with `Scope: release. Artifacts: docs/lab/07-delivery/release-<version>.md, the scoped items, docs/lab/04-plan/quality.md, risks.md. Tier, profiles, lab_check output.` Check that the evidence actually proves each NFR and release criterion (Full: the milestone's release criteria). Save as `docs/lab/reviews/release-audit-<n>.md`; owner responses as in the other phases.

### 5. GATE-7
`LAB check` → `LAB open-gate GATE-7 --artifacts release-<version>` → gate summary `docs/lab/reviews/gate-7-delivery-<n>.md` → ask "Release <version>?" — *Release (Recommended only if READY and no open blocker)* · *Release with changes* · *Hold*.
Record: `LAB gate GATE-7 --decision approved --artifacts release-<version> --words "…" --next-phase 7-delivery --next-action "/ai-lab:retrospective — lessons from release <version>"`. On *Hold*: `--decision rejected`, report what blocks.
After approval, offer the tag as a decision question: *Tag v<version> now (Recommended)* · *I'll tag myself*. On *Tag now*, show `git tag -a v<version> -m "Release <version>"` and run it (the owner confirms the command when prompted). Never push.

### 6. Report
At most 6 lines: version, scope, shipped-with risks, deferred items, next command.

## Output contract
| File | Status |
|---|---|
| `docs/lab/07-delivery/release-<version>.md` | `approved` at GATE-7 |
| `docs/lab/deferred.md` | Triage cells filled |
| `docs/lab/reviews/release-audit-<n>.md` (Standard/Full), `gate-7-delivery-<n>.md` | records |
| `docs/lab/state.md` | GATE-7 row, `next_action` |

## Stop conditions
- Items in scope not accepted → report, nothing written.
- The owner holds the release → GATE-7 `rejected`; the release note stays draft for the next attempt.
