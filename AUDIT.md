# AI LAB usability audit

2026-11-14 · plugin 0.1.1 · no existing file changed.

**Evidence.** The prompt's optional path to the bad session was left as `<path>`, so I had no real session to read. I used the recorded sessions in `tests/fixtures/*/dryrun-log.md` instead: real Claude sessions with a simulated owner. The main one is `pipeline-standard`, the newest Standard-tier run on a new project (start → design, 20 turns, $29). Planning numbers come from `comfy-standard/v1`, same tier. A script counted the questions shown to the owner, gate questions included. The counts are lower bounds. Paths are relative to `plugins/ai-lab/`.

## 1. Inventory

| Name | What it does | Overlaps |
|---|---|---|
| `start` | Detects new vs existing code; picks profile, tier and name; first approval | onboard, status |
| `onboard` | Existing code: surveys the area the change touches, writes a baseline | start |
| `status` | Read-only: where we are and the next command | `LAB summary`, which every skill runs first |
| `discover` | Interview rounds, idea challenge, "stop if" criteria, go / no-go | define |
| `define` | Brief, quality requirements, risk list, audit, approval | discover, design |
| `design` | Design, decision records answered one by one, audit, approval | plan |
| `plan` | Done/ready rules, outline, items, readiness review | check-readiness |
| `check-readiness` | Readiness review and approval of items; pre-start check | plan, deliver |
| `generate-team` | Writes the project's builder agents and `/<slug>-deliver` | — |
| `/<slug>-deliver` | One item: pre-start check → build → verify → acceptance → commit | check-readiness, review-acceptance |
| `review-acceptance` | Runs the item's checks, records evidence, asks accept/reject | deliver |
| `change-request` | Reopens approved files, finds the impact, own approval | — |
| `release-readiness` / `retrospective` | Release checks, note and tag / lessons learned | each other |
| agent `idea-challenger` | Argues against building: top 5 assumptions, flaws, alternatives | gap-auditor |
| agent `gap-auditor` | Gap audit against a 12-line list + profile checklist, up to 15 findings | challenger, readiness |
| agent `readiness-reviewer` | Per item: buildable without inventing a decision? | auditor, planner self-check |
| agent `acceptance-reviewer` | Judges built work on evidence only | — |
| agents `solution-architect`, `backlog-planner`, `codebase-analyst` | Design · item splitting · reading existing code | — |

**Overlaps that matter:** four reviewers, three of which review documents before any code exists. Three commands check readiness. Your global `~/.claude/agents/` (orchestrator, challenger, architect, planner, reviewer) duplicate these roles, load in the same sessions, and add their own approval checkpoints.

## 2. Current journey for a typical idea (Standard tier, measured)

| Step | What happens | Questions | Objection rounds | Turns |
|---|---|---|---|---|
| start | profile, tier, name, approval | 4 | 0 | 2 |
| discover | 3 interview rounds of 5. The challenger raises 11 points, answered one by one over rounds A–C, plus its verdict, its own questions and a stop-criteria check | 31 | 1 review + 3 answer rounds | 6 |
| define | brief round, quality round, risk acceptances, audit pass 1, pass 2 (14 findings left), approval | 19 | 2 | 6 |
| design | inputs, decision records in 2 rounds, audit pass 1, pass 2 (11 left), approval | 20 | 2 | 6 |
| plan (comfy) | outline, backlog review, readiness review: 27 items, 0 pass, 20 fail | 23 | 1 + revisions | 6 |
| **To first build** | **5 commands** | **97** | **9** | **26** |

Each item then adds about 3 questions, and release plus retrospective add about 11. A 15-item project means about 150 questions over 8 approval gates. Most questions are multiple choice with 3–4 options a paragraph long each.

## 3. Root causes (exact instructions)

1. **A large budget, not a small cap.** `rules/question-protocol.md:6`: "Rounds of at most 5 questions". `:16`: "Lite 12, Standard 20, Full 30. Gate decisions and the mandatory responses of rule 9 do not count against it". `skills/discover/SKILL.md:39`: "Standard 3" rounds. Because answers to objections are exempt, define reported "10 of 20 used" and then asked 8 more.
2. **"Never guess" turns every gap into a question.** `rules/artifact-contract.md:100`: "Never guess. An artifact containing a marker cannot move to in-review." `rules/failure-behavior.md:18`: never invent "the owner's preferences". `skills/define/SKILL.md:65`: the gate refuses open markers. Nothing allows "assume, log it, continue".
3. **Every objection needs its own answer.** `question-protocol.md:15`: "Never answer for the owner… the response to a reviewer finding, the acceptance of a risk". `discover/SKILL.md:52`: "ask each finding left unselected, and every *accept the risk*, individually". `skills/plan/SKILL.md:63`: "Never a single 'fix all / accept all' choice". `skills/design/SKILL.md:39`: "Every ADR gets an explicit owner answer".
4. **Too many challengers with too many points each.** `rules/tiers.json` → `reviewers` puts a reviewer at almost every phase. `rules/gate-procedure.md:8` allows "two passes per reviewer per gate". `agents/gap-auditor.md:33`: "Keep the 15 most severe findings". `agents/idea-challenger.md:29`: "Keep the top 5". Both add up to 5 "Questions for the owner" of their own (`gap-auditor.md:45`, `idea-challenger.md:60`).
5. **The same point comes back.** `discover/SKILL.md:54` re-runs the challenger on a changed idea. `idea-challenger.md:40` re-checks the brief against the go decision. `gate-procedure.md:26` asks a separate "supersede" question whenever a later step touches an earlier decision. The 30-minute review target was raised at discover (A2), at define (Q-030), and at design (Q-038, Q-041).
6. **Too much detail for you to decide.** `define/SKILL.md:45`: "Walk every line of every active profile checklist". `gate-procedure.md:7`: price every fix in hours. You end up answering questions about ID3 tags and `--replace` behaviour (Q-054) that the lab could decide itself.
7. **Hard to follow, full of jargon.** No rule says where you are. Each phase is a separate command resumed mid-procedure. Questions are written in IDs, for example: "(Q-030, blocker #2) If your timed proofread (C-04) takes over 30 min… what happens to KC-01?" Words like gate, supersede, kill criterion, NFR, ADR and CONCERNS reach you directly (`gate-procedure.md:11`, `plan/SKILL.md:63`). Your answers are spread over five files.

## 4. Simplification proposal

**Commands, 13 → 5:**
- `/lab` replaces start, status and onboard: one entry point that sets up, resumes, or says what is next.
- `/lab:shape` replaces discover and define.
- `/lab:plan` replaces design, plan, check-readiness and generate-team. Readiness becomes the planner's self-check plus the step's one challenge.
- `/lab:build` replaces deliver and review-acceptance. Its last item is "ship": release checks plus an optional 3-question retro.
- `/lab:change` replaces change-request.

**Agents, 7 → 5:** merge idea-challenger, gap-auditor and readiness-reviewer into one `challenger`. Keep architect, planner, acceptance-checker (it asks nothing and is the best safeguard) and codebase-analyst (existing code only). That is the smallest set that still challenges, designs, splits the work, proves it and handles existing code.

**Keep:** `lab_check.py` file checks, evidence-based acceptance, the change path for approved files, `deferred.md`, and extra care for risky items (one question, not one per item).

**Delete:** question budgets and round limits, one-answer-per-objection, open markers that block a gate, second audit passes, hour pricing of fixes, "supersede" questions, per-item approval checkboxes, and the Lite/Standard/Full tiers. Two modes replace the tiers:
- **Quick** (default) has 4 steps: shape → plan → build → ship.
- **Deep** (`/lab deep`) has 6: idea check → brief → design → plan → build → ship, with separate quality, decision and threat files.

**One interaction rule file**, loaded by every skill and agent, replaces `question-protocol.md`. Every message looks like this:

```
Step 2 of 4 · Plan · Deciding: what the first version builds
Assumed (logged in docs/lab/assumptions.md): 1. …  2. …
Questions — reply "ok" to accept every default:
  1. <plain question> — default: <answer>, because <one line>
Objections — reply "noted, continue" to any:
  1. [high] <problem>. Puts <what> at risk. Fix: <suggestion>.
"ok" accepts the defaults and approves this step.
```

Limits: at most 3 questions per step, all asked together. At most 3 objections, raised once per step and ranked by severity. A noted objection is logged and never raised again. No IDs or method words in messages; they stay inside the files.

**Where your rules conflict with what the lab needs:**
- **Assume vs. invent.** Assuming your preferences or volumes is fine. Prices, laws, licence terms and API limits must not be guessed: those were the lab's best catches (FLUX licence, BnF fee, KDP AI disclosure). Proposal: look them up. If that fails, log them as "unverified" and check them before the item that depends on them. You are not asked.
- **3 objections vs. more blockers.** The rest are logged as "+N more", never dropped. If together they mean "this step is wrong", that becomes objection 1.
- **"Noted" vs. evidence.** A noted point is never argued again. A check that later fails because of it is still reported: that is a test result, not pushback.
- **"ok" vs. irreversible actions.** "ok" is an explicit answer, so it fits. Defaults for spending, publishing, deleting or tagging must be "no".
- **Cost.** `lab_check.py`, its tests and the 5 fixtures enforce today's gates, tiers and markers. They need rework, and that is the largest part of the effort.

## 5. Before / after: the same session (up to the first build)

| Step | Before: questions · objection rounds | After, quick | After, deep |
|---|---|---|---|
| Set up + idea check | 35 · 4 | Shape: ≤3 · 1 | Idea check: ≤3 · 1 |
| Brief | 19 · 2 | (in Shape) | Brief: ≤3 · 1 |
| Design | 20 · 2 | Plan: ≤3 · 1 | Design: ≤3 · 1 |
| Plan + readiness | 23 · 1 | (in Plan) | Plan: ≤3 · 1 |
| **Total** | **5 commands · 26 turns · 97 q · 9 rounds** | **2 steps · ≥2 replies · ≤6 q · 2 rounds** | **4 steps · ≥4 replies · ≤12 q · 4 rounds** |

Each build item goes from about 3 questions to one "ok", which accepts and commits.

**Caveat:** the "after" numbers are rule limits, not measurements. Rerunning the `pipeline-standard` persona after the change would show whether 3 ranked objections still catch what today's audits caught. That is the rigour test this redesign has to pass.
