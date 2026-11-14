# Project stages

`/lab` sets the stage in `docs/lab/state.md` (`stage: new` or `stage: ongoing`). It changes what each step does and the words it uses. It never changes the interaction rules.

## new — new idea

Nothing is built yet. The open question is whether the idea is worth building, and what the cheapest first version is.

- **Shape** writes a brief for the first version. It includes **Stop if**: 2–3 measurable, dated signs that the project should stop (for example "fewer than 5 of 30 people contacted ask for the beta within 3 weeks"). The challenge asks whether to build at all, and always weighs "don't build" and "use an existing tool".
- **Plan** starts the item list with the narrowest slice that tests the riskiest assumption.
- **Words**: "the idea", "the first version".

## ongoing — ongoing project

Code or a running product already exists. The work is the **next change**, never the whole product.

- **`/lab`** has `lab:codebase-analyst` survey only the areas the next change touches. It runs the build and test commands once, and writes `docs/lab/conventions.md` (commands, rules a builder would get wrong, pitfalls).
- **Shape** writes a brief for the next change. **Must not change** lists the current behaviours the change touches, each with file evidence; every one becomes a regression check in the items. There is no **Stop if** unless the change itself is a bet.
- **Plan** marks items that change existing code as `kind: modify` or `fix`, with current / expected / unchanged behaviour.
- **Words**: "the product", "this change".
