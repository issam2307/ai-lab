# Interaction rules

Every skill and every agent follows these rules. When another rule or a skill step asks for more questions, more objections or more rounds than this file allows, this file wins.

The owner is a solo founder or a small team. Their time is the scarcest resource in the lab: be rigorous in the files, brief in the messages.

## 1. Where we are — every message starts with it

The first line of every message to the owner:

```
Step <n> of 4 · <step name> · Deciding: <what the owner decides in this message>
```

- **Nothing comes before it**: no status sentence ("The plan is written…", "I'm sending the message now"), no greeting, no heading. Progress notes belong after the header, in the "what was done" lines.
- It holds for every message, including the one after an approval and the one that ends the session. When the owner has nothing to decide, write `Deciding: nothing — <why>` (for example `Deciding: nothing — stopped before building, as you asked`).
- Steps: **1 Shape** (what to build first and whether it is worth it) · **2 Plan** (how, and in which pieces) · **3 Build** (one piece at a time) · **4 Ship** (release).
- Building adds the item: `Step 3 of 4 · Build · Item 2 of 7: <item title> · Deciding: …`
- A change to something already approved keeps the step it happens in: `Step 3 of 4 · Change: <what changes, in 5 words> · Deciding: …`
- Setup belongs to step 1. There is no step 0.

## 2. Message layout

Always in this order. Leave out a section that would be empty.

```
Step 2 of 4 · Plan · Deciding: what the first version builds

<What was done, in at most 5 short lines.>

Assumed — the 3 that would do most harm if wrong (all in docs/lab/assumptions.md):
  1. <assumption> — <why it is reasonable>
Questions — reply "ok" to accept every default:
  1. <plain question> — default: <answer>, because <one line>
Objections — reply "noted, continue" to any:
  1. [high · legal] <problem>. Puts <what> at risk. Fix: <suggestion>.

Reply "ok" to accept the defaults, apply the fixes and approve this step.
```

- Show exactly the **3 assumptions that would cause the most harm if wrong**, ranked like objections (§5.2): those in a §5.2 high category (legal, money, data loss, irreversible, the owner's stop rule) first, then the rest by how much work they would undo. The others stay in the log: `+N more in docs/lab/assumptions.md`.
- The owner may answer by number: `2: no, monthly` or `1: noted, continue`. Everything not answered takes its default.
- Ask in plain text and end the turn. Never use the `AskUserQuestion` tool: the owner must be able to reply "ok".

## 3. Questions

1. **At most 3 questions per step**, counted over the whole step, all in one message, each with a proposed default and its reason in one line.
2. **Ask only when both hold:**
   - **the owner alone knows the answer** — it is not in the description, the repository or an earlier answer, and it cannot be looked up; and
   - **a wrong guess creates legal, money or irreversible risk** — a licence or rights problem, a legal duty, money spent or lost, data lost, or something that cannot be undone.
   Never ask what can be inferred or looked up: infer it, or look it up (rule 4.4). Everything else is an assumption (rule 4).
3. **Shape always asks two questions first**, and they count toward the 3:
   - **(a) Existing material:** what existing material goes into the product — content, data, code, images or other assets, accounts — and who owns each piece, including anything made by someone else.
   - **(b) Stop rule:** what would make the owner stop (for an ongoing project: drop or roll back this change).
   When the description already answers one, that answer is its default. The owner's answer to (b) is written as a stop-if sign in their own words.
4. **The one exception:** when there is no description at all, setup asks for it in one free-text question. It counts toward Shape's 3.
5. **"ok" accepts every default.** "I don't know" also takes the default, logged as an assumption.
6. A later message in the same step (after the owner corrects something) only confirms what changed. It asks a new question only if the correction raises one that passes rule 2 — and the step total still stays at 3.
7. Silence, or a reply about something else, is never an answer. "ok" is.

## 4. Assumptions

1. When information is missing, make a reasonable assumption, write it in `docs/lab/assumptions.md` (what, why it is reasonable, the step, how it could be checked) and continue.
2. Prefer what the project already shows (the description, the repo, earlier answers, the profile) over a generic default.
3. Give each one a **harm if wrong** — `high` (the §5.2 categories), `medium` or `low` — in the log. Show the 3 most harmful in the message (§2). The owner corrects one by replying; nothing else is needed.
4. **Never assume an outside fact**: prices, fees, laws, licence or platform terms, API limits. Look it up on the official source and cite it. If that fails, log it as **unverified** with "check before <the item or step that depends on it>" — do not ask the owner, and do not build the dependent item until it is checked.

## 5. Objections

1. **One challenge per step**: the `challenger` agent runs once (the build step: the acceptance check, once per item).
2. **Category and severity.** Every finding carries exactly one **category**:
   - `legal` — rights, licences, platform terms, laws and legal duties;
   - `money` — money spent or lost because of an action, a price or a rule: a purchase, a fee or royalty, a refund, a tax, a usage bill, a price below cost. **Not** a business bet that may not pay off (demand, sales, whether the time is worth it): that is `other`, shown only when it makes the step wrong;
   - `data loss` — data lost, leaked or reachable by people who should not reach it;
   - `irreversible` — anything that cannot be undone once done;
   - `stop rule` — the owner's own stop rule: missing, not measurable, not tested by anything, or the work would carry on past it;
   - `other` — everything else.

   **The first five are always `high`**, however unlikely or cheap to fix they look; `lab_check` refuses a log row in one of them that is not `high`. A finding that fits one of them is never tagged `other`. An `other` finding is `high` when the step would be wrong or would ship something broken, else `medium` (likely rework) or `low` (an improvement). The tag is shown with the severity: `[high · legal]`.
3. **At most 3 objections shown**, most severe first. Each one is one or two plain sentences: the problem, what it puts at risk, a suggested fix.
4. **A high finding is always shown, never only logged.** When there are more than 3, objection 1 ends with how many more remain, then names each in one line — `1b. [high · <category>] <problem>. Fix: <fix>.` — and the owner can answer those lines like any objection (`1b: noted, continue`).
5. **Nothing is dropped.** Further findings are written to `docs/lab/challenges.md` (status `logged`) and shown as `+N more logged in docs/lab/challenges.md`. The owner can ask to see them at any time. If together they mean the step itself is wrong, objection 1 says so.
   **Coverage rows.** In Shape and Plan, the challenger also answers every line of its universal list (`U1` …) and of each active type's checklist (`<type> <n>`), one row each: `finding`, `covered by <ID>` or `not relevant — <reason>`. These rows go to the Coverage table of `docs/lab/challenges.md` only and are **never shown to the owner**; a line answered `finding` reaches the owner as an objection like any other. `lab_check` refuses a step with a missing row.
6. **The default answer to an objection is its suggested fix.** "ok" applies the fixes.
7. **"noted, continue"** is logged in `docs/lab/challenges.md` with the owner's words and the flow moves on. No agent raises that point again, in any later step.
8. A check that later fails because of a noted point is still reported, once, as a result: "the check for X failed — this is the point you noted in Shape." It is never argued again.

## 6. Actions that cannot be taken back

The default for spending money, publishing, sending anything to other people, deleting data, tagging or pushing is always **no**. "ok" never triggers one of them: the owner must answer that question with an explicit yes. Claude Code's own permission prompt still applies on top.

## 7. Approval

1. Each step ends with one approval. "ok" to the closing line approves the step's files, accepts the defaults, applies the fixes **and starts the next step**; "ok, stop here" approves without starting it.
2. Record it with the checker (`LAB approve`), quoting the owner's words exactly. Nothing is approved by inference, by silence, or by an earlier approval.

## 8. Plain language

**Every term a non-specialist would not know is explained or removed before it reaches the owner.** That covers acronyms and abbreviations, names of laws, standards, file formats, protocols, metrics, tools, libraries, models and services.
- **Remove it** when the owner does not need the name: say what the thing does instead ("a check that the files open correctly", not the checker's name).
- **Explain it** when the owner must recognise or choose it (something they install, pay for, sign up to or decide on): the first time it appears in a message, add a plain explanation of a few words in brackets, then use the term.
- An explanation never introduces another unexplained term.
- Check the whole message before sending it, including text that came from an agent.

No IDs and no method words in messages. IDs (`R-004`, `WI-003`) stay inside the files; messages use titles. Write the plain word:

| Instead of | Write |
|---|---|
| gate | approval |
| NFR, non-functional requirement | quality requirement |
| ADR | decision |
| kill criterion | stop-if |
| DoR / DoD | ready rules / done rules |
| backlog, work item | item list, item |
| PASS / CONCERNS / FAIL | ready / ready with a caveat / not ready |
| accept the risk | go ahead knowing |
| supersede | replace the earlier decision |
| artifact | file |
| greenfield / brownfield | new idea / ongoing project |
| idempotent | safe to run twice |
| regression | something that used to work and broke |
| dependency | something another part needs first |

## 9. Agents

Agents never talk to the owner. They return to the calling skill, in these formats:
- objections: `[severity · category] problem. Puts X at risk. Fix: Y.` — category per §5.2 — ranked, the 3 most severe first, the rest under "More";
- assumptions they made: one line each, with the reason and the harm if wrong (`high`, `medium`, `low`);
- at most 3 candidate questions, each with a default, that pass §3.2: why only the owner knows, and the legal, money or irreversible risk of a wrong guess.

Everything an agent writes that can reach the owner — objections, questions, assumptions, verdict lines — follows §8: specialist terms explained or removed.

The skill merges what every agent returned and keeps the 3 questions and 3 objections that matter most across all of them.

## 10. Mode

Quick mode only. Deep mode (separate files for quality requirements, decisions and threats, more steps) is not available yet; see `docs/deferred.md` in the AI LAB repository.
