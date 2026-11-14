---
name: build
description: Steps 3 and 4 (Build, Ship). Build - the next approved item or the one named - pre-start check, the project's builder agent implements it, the lab runs every check itself and records the evidence, the acceptance checker judges it on that evidence, and the owner's "ok" accepts and commits it, then the next item starts. Ship - when every item is accepted, or with "ship" - release checks, release notes, one challenge, the release approval and a few lessons; a git tag only on an explicit yes. Use when the owner says build, next, continue, implement, ship or release, or names an item. Not to change an item or the plan (use /lab:change).
argument-hint: "[WI-nnn | ship]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py *) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git tag --list *)
---

# Lab — Build (step 3 of 4) and Ship (step 4 of 4)

`LAB` = `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py` — type it unquoted, exactly as written.
Rules: `${CLAUDE_PLUGIN_ROOT}/rules/interaction.md` governs every message. Ship ends with `step-procedure.md`. Also `status-rules.md`, `sizing.md`, `failure-behavior.md`, `artifact-contract.md` (§8).
Shell: one command per Bash call — never `&&`, `;`, `|`, loops or `sed -i`; list and read files with Glob / Grep / Read, change them with Edit / Write. Compound commands are refused and cost a retry.
Profile: `docs/lab/state.md` → `types`, `stage`; each `${CLAUDE_PLUGIN_ROOT}/profiles/<type>.md` (`item_word`, Done additions, verification types).

Header while building: `Step 3 of 4 · Build · Item <k> of <m>: <item title> · Deciding: <what>`. Header while shipping: `Step 4 of 4 · Ship · Deciding: <what>`.

## Requires
`docs/lab/state.md` at `step: 3-build` or `4-ship`; `docs/lab/plan.md` approved; at least one approved item. Otherwise `BLOCKED` → `/lab:plan`.

## Build — one item at a time

### 0. Install the builders (first run, or after Plan regenerated them)
For each `docs/lab/builders/<slug>-<role>.md`: if `.claude/agents/<slug>-<role>.md` is missing or differs, Write it there (the owner's permission prompt applies — this is the moment it is meant for). Then `LAB team --installed`.
- A write is refused → one message, no question: `Copy the builders into place, then run /lab:build again:` followed by the one command `cp docs/lab/builders/*.md .claude/agents/` on its own line. Stop. Never write them another way.
- This run created `.claude/agents/` → one line asking the owner to restart the session and run `/lab:build`, because Claude Code loads new agent folders at start. Stop.

### 1. Pick and start
- `git status --short`. Changes outside `docs/lab/` that do not belong to the item being resumed or reworked → say so in one message (no question): commit or stash them, then run `/lab:build` again. Stop.
- `$ARGUMENTS` = `ship`, or `LAB summary` shows every item accepted → **Ship** below.
- `LAB start-item [<WI>]` — it picks the named item or the next startable one, checks it may start (approved, dependencies accepted, no open change touching it, no unverified fact it depends on), records the base commit, or resumes the item already in progress. Continue only on `STARTED <WI> <path>`.
- `NOT STARTED` only because of an unverified fact → step 2, then `LAB start-item` again. Anything else → one message with the reason in plain words and the command that unblocks it.
- **Rework** (the item was rejected): pass the findings of its latest evidence record to the builder.

### 2. Unverified facts first
Rows in `assumptions.md` → **Unverified outside facts** whose "check before" names this item: look each up now on its official source. Found → set the row to `verified` and add the source (or `wrong`, and say what changes). Still unverified → the item does not get built. Send one message with an objection — `[high · <category>] <fact> is still unverified. Puts <what> at risk. Fix: check <source> and reply with what it says.` — and stop.

### 3. Build
Route the item to the project's builder agent (`.claude/agents/<slug>-<role>.md`, by `type_profile` and `files`). Invoke it (foreground):
> Item: <path>. Conventions: docs/lab/conventions.md. Done rules and shared rules: docs/lab/plan.md. Build this item and return your report in your fixed format.
- `DONE` → step 4.
- `BLOCKED: undecided — <question> — suggested default: <answer>` → if the question passes `interaction.md` §3.2, it becomes a question in this item's message (step 6); otherwise take the suggested default as a logged assumption. Then invoke the builder once more with the answer. At most two builder runs per attempt.
- Any other `BLOCKED`, or `REFUSED` → one message with the reason in plain words; stop.

### 4. Evidence — this skill runs the checks, not the builder
`LAB set <item file> execution=delivered`. Pick `n`, the next attempt number. `LAB render evidence --types <type> --stage <stage> --out docs/lab/evidence/<WI>-<n>.md`.
- **Change:** `git diff --stat <base_commit>` and `git status --short`.
- **Checks run:** every `Verify:` line and every Verification command, from the project root, one per Bash call, as written. A command that needs a secret, a real account, or an action that cannot be taken back is not run. It becomes a question — "Run <command> yourself and paste the result? — default: not yet; the item stays delivered" — or, where the item has one, its dry-run variant is run instead.
- **Builder notes:** deviations, and the builder's **Assumed** choices (also logged in `assumptions.md`).

### 5. Acceptance check — the item's one challenge
Invoke `lab:acceptance-reviewer` (foreground):
> Item: <path>. Evidence: docs/lab/evidence/<WI>-<n>.md. Base commit: <sha>. Changed files: <list>. Builder report: <paste>. Return your report in your fixed output format.

Fill the evidence record's **Acceptance** table and `verdict` from it. Log its findings in `challenges.md` (step 3, this item). Append its deferred candidates to `deferred.md`.

### 6. Message
Layout of `interaction.md` §2. Summary: what changed (files, in plain words), checks passed (k of n), anything not run. Assumed: the builder's choices. Questions (at most 3): the builder's undecided question, commands the owner must run, manual checks the item names. Objections: the checker's findings, at most 3, `+N more`.
- Checker says accept → closing: `Reply "ok" to accept this item, commit it and start the next one.`
- Checker says reject → closing: `Reply "ok" to send it back for rework with the fixes.` If the owner answers "noted, continue" to **every** finding that blocks acceptance, send one confirming message (no new questions) whose closing is `Reply "ok" to accept it with these gaps written in the release notes.`

### 7. Apply the reply
- **Accept:** `LAB accept-item <WI> --decision accepted --words "<owner's reply, verbatim>"` (add `--with-gaps` when the checker rejected it and the owner noted every blocking finding; write those gaps into `deferred.md` as *ships as a known limitation*). Commit, one command per call: `git add -A`, then `git commit -m "<type>(<scope>): <item title> (<WI>)"`. Then go back to step 1 for the next item in the same run, unless the owner said to stop after this one.
- **Rework:** `LAB accept-item <WI> --decision rejected --words "…"`; go back to step 1 (the item restarts as rework).
- Noted findings → `noted` in `challenges.md` with the owner's words; never raised again.

## Ship — step 4

1. **Release check.** `LAB release-check`. Items not accepted → one message listing them by title, with `/lab:build` as the next command; stop.
2. **Leftovers, without questions.** Each untriaged `deferred.md` row takes a default triage, written in its **Triage** cell: a defect in shipped behaviour → *ships as a known limitation*; everything else → *later*. Noted objections that still apply go into the known limitations. Unverified facts not yet checked → objection, via the challenger.
3. **Version.** Proposed default: the next semantic version from `git tag --list` (new capability → minor, fixes only → patch). If the product carries a version string (manifest, `__version__`) that differs, that is an objection with the fix "add a version-bump item with `/lab:change`".
4. **Release file.** `LAB render release --types <list> --stage <stage> --out docs/lab/release-<version>.md`; fill Scope, Checks (with evidence links) and Release notes (what is new, known limitations, how to roll back), plus **Left for later**.
5. **Lessons.** Draft at most 3 lessons from the facts: rejected attempts, changes, noted points that came true, assumptions that proved wrong. Scope `project` or `lab`.
6. **Challenge — once.** Invoke `lab:challenger` (foreground):
   > Mode: ship. Files: docs/lab/release-<version>.md, docs/lab/plan.md, docs/lab/brief.md, docs/lab/items/, docs/lab/evidence/, docs/lab/assumptions.md, docs/lab/challenges.md, docs/lab/deferred.md. Types: <list>. Stage: <stage>. Return your report in your fixed output format.
7. **Message**, per `step-procedure.md` steps 3–5. Questions, at most 3:
   1. "Release as <version>? — default: yes, <version>, because <scope>".
   2. "Create the git tag v<version>? — default: no, because a pushed tag is hard to take back" (`interaction.md` §6).
   3. "Record these <n> lessons<, and send the lab ones to the lab's lessons inbox>? — default: yes". Sending lab lessons applies only when the plugin option `lab_repo_path` (`${user_config.lab_repo_path}`) is a real path and `<path>/docs/lessons/inbox.md` exists. Otherwise lab lessons are printed for the owner to copy.
   Closing: `Reply "ok" to accept the defaults, apply the fixes and approve release <version>.`
8. **On the reply.** `LAB approve 4-ship --files release-<version> --words "<reply, verbatim>" --next "none — shipped; /lab:change for the next change"`. Lessons → `lessons.md` (and the inbox, as answered). Tag only on an explicit yes: `git tag -a v<version> -m "Release <version>"`. Never push.

## Stop conditions
- A verification command cannot run (a missing tool or environment) → "no evidence" for that check in the record; the checker will not accept on missing evidence; say what is needed.
- The owner does not answer → nothing is recorded; the item stays delivered.
