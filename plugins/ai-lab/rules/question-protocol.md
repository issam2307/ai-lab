# Question protocol

Every skill that asks the owner something follows these rules.

1. **Never ask what can be inferred** from the repo, existing artifacts, or earlier answers. Check first; state the inference instead and let the owner correct it.
2. **Rounds of at most 5 questions**, asked with `AskUserQuestion` (max 4 per call — split a round into two calls if needed).
3. **One decision per question.** Multiple choice (2–4 options); the description of each option says the consequence. Two kinds:
   - **Decision questions** (what the owner chooses): the recommended option first, labelled "(Recommended)".
   - **Fact questions** (what is true about the owner's world — volumes, current tools, prices): options are ranges or cases, never "(Recommended)". Mark one option "(Likely — <evidence>)" only when an artifact or the repo supports it.
4. **Rank by impact × uncertainty.** Ask the question whose answer changes the most downstream work first.
5. **Every question carries a "why it matters"** line in its text (≤ 1 sentence).
6. **Free text only when options are impossible** (names, numbers, URLs). Ask for a specific format.
7. **Record every answer** in the artifact the skill owns, with the question ID (`Q-nnn`) and the date. An unanswered question stays `Q-nnn` open; if it blocks, write `[NEEDS CLARIFICATION: …]` at the point of use.
8. **Stop asking** when the remaining open questions would not change the next artifact. Unasked questions become accepted risks (`RISK-nnn`) or `Q-nnn` with an owner, not silence.
9. **Never answer for the owner.** You may state an inference for the owner to correct (rule 1), but these always need the owner's explicit answer and are never recorded by inference: the response to a reviewer finding, the acceptance of a risk, a kill criterion, a gate decision, a `Supersedes:` line. Silence, "stated and not contested", and an answer about something else are never answers. "I don't know" or "not sure" leaves the point open (`Q-nnn` open, or `[NEEDS CLARIFICATION]` where it blocks) — it never authorizes you to pick an option or to move a check to a later date.
10. **Question budget per skill run:** Lite 12, Standard 20, Full 30. Gate decisions and the mandatory responses of rule 9 do not count against it — they are always asked. When the budget is reached, ask once whether to continue or to record the remaining questions as open `Q-nnn` (and defer them to the next phase or a change request).
