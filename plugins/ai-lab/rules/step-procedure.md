# Step procedure

How every step (Shape, Plan, Ship, a change) ends. Build ends each item the same way, with the acceptance check as the challenge. `LAB` = the checker command at the top of the skill.

1. **Check.** `LAB check`. Fix every error in the files this step owns. An error in an approved file of an earlier step goes into the objections as a fix (step 6).
2. **Challenge once.** Invoke `lab:challenger` (Agent tool, foreground) with the mode for this step (`rules/steps.json` → `challenge`), the files, the types and the stage. It reads `docs/lab/challenges.md` and never repeats a point already logged as noted or fixed. There is no second pass.
3. **Log.** Write every objection the challenger returned to `docs/lab/challenges.md`: the 3 shown, with status `open`, and every row of "More", with status `logged` (not shown, not fixed by "ok"; the owner can ask to see them). Write the assumptions every agent made, and the challenger's **Unverified** facts, to `docs/lab/assumptions.md`. In Shape, add the challenger's **Evidence found** rows to the brief's Evidence.
4. **Choose what to show.** Take the questions from this step and from every agent, and keep at most 3 in total: those where a wrong guess would invalidate the step (`interaction.md` §3). Every other candidate becomes a logged assumption. Show at most 3 objections, in the challenger's order, with `+N more logged in docs/lab/challenges.md` for the rest.
5. **Message.** Send one message in the layout of `interaction.md` §2, ending with: `Reply "ok" to accept the defaults, apply the fixes and approve <the step's files, in plain words>.` End the turn.
6. **Apply the reply.**
   - Answers → write them into the files (the producing agent's revise pass, or the skill for small edits), and log each as an owner answer in `assumptions.md` (it replaces the assumption it answered).
   - Objections not marked noted → apply their fixes in **one** revise pass. Set them to `fixed` in `challenges.md`.
   - "noted, continue" → set the objection to `noted` with the owner's words verbatim. Nothing else changes.
   - **A fix that changes an approved file from an earlier step** (the brief, during Plan): `LAB reopen --cr <new CR id> --files <id> --words "<owner's reply>"`, edit it, and approve it again together with this step's files. Write the change in `changes/CR-nnn-*.md` (type `change`). The message already said which earlier file the fix touches, so no separate question is needed.
   - A reply that changes more than the message offered (a new direction, another scope): apply it, then send one confirming message in the same layout with no new questions (unless the change makes a guess invalidate the step, within the 3-question total), and approve on the next "ok".
7. **Approve.** `LAB approve <step> --files <id,id> --words "<the owner's reply, verbatim>" --next "<command — reason>"`. It refuses files with placeholders or check errors, sets them to `approved` (version `1.0`, or the next MAJOR after a reopen), appends the approval row and moves the state on.
8. **Other replies.** "stop" → `LAB approve <step> --decision stopped --words "…"`; the project is closed and can restart only with `/lab:change`. "redo" → `--decision rejected`; the files stay draft and the skill starts the step again from its drafting stage.
