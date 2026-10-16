# Phase 3 dry-run report

Date: 2026-10-16 · Plugin `0.1.0-dev` · Claude Code 2.1.301

## Method

- **Real sessions, not simulations.** Each turn is a headless `claude -p` session with the working copy loaded (`--plugin-dir`), driven by `tests/dryrun/drive.py`. The harness records every tool call (skills, agents with `subagent_type`, Bash commands, files written), permission denials and cost in `dryrun-log.md`.
- **Fresh repositories.** Each run happens in a new git repo in the scratchpad, then `docs/lab/` is copied to `tests/fixtures/<project>/`.
- **Simulated owner.** `AskUserQuestion` is unavailable in headless mode, so the skills print their questions and stop. The simulated owner answers from `owner-persona.md`, and improvised answers are appended to that file so the run can be reproduced.
- **Ordinary environment.** The owner's global `~/.claude` agents and `CLAUDE.md` load as usual, which tests routing against the global `challenger` and `architect` agents.

## Fixtures

| Fixture | Tier · profile | Run | Phases reached | Gates | `lab_check` | Cost | Denials |
|---|---|---|---|---|---|---|---|
| `etsy-lite/v1` | Lite · automation | before fixes | 0 → 4 (design skipped) | 0, 1, 2, 3 skipped | 0 errors | ≈ $4.8 | 6 |
| `etsy-lite` (canonical) | Lite · automation | after fixes | 0 → 3 (owner chose design) | 0, 1 go-with-conditions, 2 | 0 errors · 1 budget warning | ≈ $7.7 | 2 |
| `saas-full` | Full · saas | before fixes | 0 → 3 | 0, 1, 2 | 0 errors | ≈ $14.9 | 4 |

The `status` skill ran on `etsy-lite/v1` and correctly reported the phase, the last gate and the next command.

## What worked

- **Agents were invoked correctly.** Every challenge and audit called `ai-lab:idea-challenger` or `ai-lab:gap-auditor` by full name. The global `challenger` was never picked.
- **Nothing was invented.**
  - Competitors, prices, laws and platform terms came with official URLs: Légifrance, EUR-Lex, CNIL, impots.gouv and Etsy Help.
  - When a page failed to load (every etsy.com policy page returned 403, and Brevo's pricing page also failed), the run wrote `unverified` or `[NEEDS CLARIFICATION]` instead of a value from memory.
- **The challenges were substantive.**
  - *Etsy:* a saved Claude Project might already solve the problem without any build. After the tests, the tool saves only about 50 minutes a month compared with that alternative, so the build has to be time-boxed.
  - *SaaS:*
    - French insurers already have to send renewal notices (L113-15-1).
    - Clients can cancel at any time (Hamon and Lemoine laws, plus a May 2026 law, L113-15-2-1).
    - Five priced competitors charge about the same €29 entry price.
    - A possible conflict with the owner's employment contract.
  - *Brief mode (SaaS):* it caught that the brief had quietly loosened a GATE-1 condition.
- **The audits found real blind spots.**
  - Operator support access contradicted tenant isolation.
  - Clients without an email address dropped silently out of reminder batches.
  - A trademark risk in planner tags ("GoodNotes").
  - An evidence date in the future, from a slip in the simulated owner's answers.
- **Traceability held.** IDs, traces and gate logs passed `lab_check` in every fixture throughout.

## Weaknesses found and fixed

| # | Weakness (evidence) | Fix | Verified |
|---|---|---|---|
| W1 | The model used compound shell commands (`ls`, `find`, `cat`, `sed`) on artifacts, which caused permission denials or, interactively, needless prompts. | Artifact contract §8: read with Read/Glob/Grep, Bash only for `LAB` and `git log`. Phase skills now start with `LAB summary`. | v2: denials 6 → 2, both before the `summary` step was added |
| W2 | Recording a gate took about 5 manual edits to statuses, versions, the gate log and the state, which was error-prone and is exactly where integrity matters. | New atomic commands `lab_check.py open-gate`, `gate` and `set`. `set` refuses `status=approved`, and `open-gate` refuses placeholders and markers. | 7 unit tests; v2 used them for every gate |
| W3 | Fact questions such as "how many listings a month" carried "(Recommended)". | Question protocol: decision questions get "(Recommended)"; fact questions offer ranges and a "(Likely — evidence)" option. | v2 |
| W4 | — | (number unused) | — |
| W5 | The owner's responses to findings were recorded by inference, including one risk acceptance. | Protocol rule 9: responses, risk acceptances, kill criteria and gate decisions always need an explicit answer. | v2: every finding was asked |
| W6 | "Go with conditions" was logged as `approved-with-changes`. | New decision value `go-with-conditions`, which counts as an approval. | v2 gate log |
| W7 | The Lite brief's 70-line budget was unrealistic: about 45 table rows are needed at minimum. | Raised to 110. | v2: 128 lines, warning only (see limitations) |
| W8 | At Lite, the brief reached its gate with no reviewer. | `tiers.json`: Lite definition now gets `gap-auditor`. | v2: the audit ran and found 2 blockers |
| W9 | Coverage warnings fired at Planning before any work item could exist. | Coverage is computed only once work items exist. | unit test |
| W10 | Review passes and question volume were unbounded: 6 owner rounds, about 28 questions and 2 audits in one Full define. | At most 2 passes per reviewer per gate, then one batch decision. Question budget per run: Lite 12, Standard 20, Full 30. | v2: budget announced and honoured, last pass batched |
| W11 | Changing a decision from an approved upstream artifact (KC-03) had no path short of a change request. | Gate procedure step 8: a `Supersedes:` line in the current artifact, confirmed in the owner's gate answer. | v2: KC-03 superseded in the brief |
| W12 | The model looped over `next-id` in a shell `for`, which didn't match the permission pattern. | `next-id` takes several prefixes in one call. | manual test |

## Known limitations

1. **`AskUserQuestion` itself is not exercised headlessly.** The question content and protocol were tested, but not the interactive widget, which has at most 4 questions per call and multi-select. **One interactive run by the owner is recommended before 0.1.0.**
2. **The Full tier is expensive and long.** `define` at Full cost about $11.5, with 6 owner rounds before the fixes. The new budget and pass cap should shorten it, but the Full run was not repeated after the fixes; `saas-full` is a pre-fix fixture whose GATE-1 row reads `approved-with-changes`.
3. **Budgets are advisory.** The Lite brief still ends at 128 lines against 110, because audit fixes add content. They stay warnings by design. Tightening them would push detail into other artifacts, not remove it.
4. **`Q-`/`A-` IDs restated in several artifacts are tolerated.** The first definition wins. Two different questions that share an ID would go unnoticed, so `next-id` discipline is what prevents that.
5. **Plugin paths with spaces** would break the unquoted checker command that permission matching relies on.
