# Failure behavior

Every skill and agent declares a **Requires** table (artifact, minimum status). Before doing anything:

1. Check each required input exists and has the required status (`lab_check.py check` covers structure; the component checks the status).
2. If anything is missing, wrong status, or contradictory, **stop** and report in this exact form — do not produce partial output:

```
BLOCKED: <component>
Missing / invalid:
- <artifact or ID>: <what is wrong> → fix with <skill>
Contradictions:
- <ID> vs <ID>: <one sentence>
Nothing was written.
```

3. Information gaps that do not block the whole output are written in place as `[NEEDS CLARIFICATION: <question>]` and listed at the end of the component's report.
4. Never invent: facts about the market, numbers (costs, limits, volumes), legal positions, third-party API behavior, or the owner's preferences. Either cite a source (URL, file#anchor, owner answer `Q-nnn`) or mark it.
5. Out-of-scope findings go to `docs/lab/deferred.md` (one row each), never fixed on the spot.
