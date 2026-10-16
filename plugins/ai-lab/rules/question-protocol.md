# Question protocol

Every skill that asks the owner something follows these rules.

1. **Never ask what can be inferred** from the repo, existing artifacts, or earlier answers. Check first; state the inference instead and let the owner correct it.
2. **Rounds of at most 5 questions**, asked with `AskUserQuestion` (max 4 per call — split a round into two calls if needed).
3. **One decision per question.** Multiple choice (2–4 options), the recommended option first and labelled "(Recommended)". The description of each option says the consequence.
4. **Rank by impact × uncertainty.** Ask the question whose answer changes the most downstream work first.
5. **Every question carries a "why it matters"** line in its text (≤ 1 sentence).
6. **Free text only when options are impossible** (names, numbers, URLs). Ask for a specific format.
7. **Record every answer** in the artifact the skill owns, with the question ID (`Q-nnn`) and the date. An unanswered question stays `Q-nnn` open; if it blocks, write `[NEEDS CLARIFICATION: …]` at the point of use.
8. **Stop asking** when the remaining open questions would not change the next artifact. Unasked questions become accepted risks (`RISK-nnn`) or `Q-nnn` with an owner, not silence.
