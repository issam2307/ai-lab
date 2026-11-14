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

3. Information gaps that do not block the whole output are **assumptions**: make a reasonable one, log it in `docs/lab/assumptions.md` and continue (`interaction.md` §4). Stop with `BLOCKED` only when a wrong guess would invalidate the whole output.
4. Never invent **outside facts**: prices, fees, laws, licence or platform terms, API limits, market numbers. Cite a source (URL, `file#anchor`, an owner answer), or log the fact as **unverified** with the item or step that must check it first. Owner preferences may be assumed (logged, shown, correctable); outside facts may not.
5. Out-of-scope findings go to `docs/lab/deferred.md` (one row each), never fixed on the spot.
