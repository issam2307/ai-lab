---
id: ADR-0003
type: adr
status: approved
version: 1.0
depends_on: [brief, onboarding]
last_updated: 2026-10-17
---

# ADR-0003: Unknown KDP rows travel as `Excluded` records; the Q-007 policy is applied in the CLI

## Context
R-007: a KDP row whose transaction type the importer does not know is never silently counted or silently dropped. Q-007 is open: the run either fails naming the row, or reports it outside the totals. The owner decides at planning, so the design must allow both answers. RISK-003: real exports may hold KENP or free-promotion rows that the single sample does not show. C-05: the tests unpack `sales, skipped = load(DATA)`, so `load` must keep returning two values.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| 1. KDP `parse` raises on the first unknown type | Smallest change | Rules out the "report outside totals" answer to Q-007; picking it later means rework | Lowest; costly if Q-007 says "report" |
| 2. KDP `parse` returns `Excluded` records next to the `Sale`s. `load(folder, excluded=None)` separates them: a list passed by the caller collects them; with no list, `load` raises `UnknownRows`. The CLI applies the Q-007 policy after the month filter | Either Q-007 answer only changes the CLI; a caller that passes no list can never drop rows silently; Etsy and Shopify are unchanged | `parse` returns `Sale \| Excluded` | Low; reversible |
| 3. Unknown rows become `Sale`s with a `kind` flag | One type | Every aggregation must check the flag, and forgetting it counts the rows silently: that breaks R-007 by default | Low; risky |
| 4. Append unknown rows to `skipped` | No new type | Mixes file names and rows; the CLI throws `skipped` away today, and reporting skipped files is a non-goal | Low; muddles a deferred finding |

## Decision
**Option 2.** It is the only option that makes both Q-007 answers a few lines in one place, and it is safe by default.

Owner decision Q-011, 2026-10-17: "Accept both ADR-0002 and ADR-0003 as recommended."

```python
@dataclass(frozen=True)
class Excluded:
    channel: str            # same value channel_of(row) would give
    day: date | None        # None if unparsable -> treated as inside the requested month
    row_type: str           # raw `Transaction Type`
    line: int               # 1-based line in the source file (header = 1)
    source: str = ""        # file name, filled in by load
```

Known types are a frozen set in the KDP importer. Today it holds the sample's `Standard` and `Standard - Paperback`. Every other value becomes `Excluded`.

## Consequences
- Q-007 = fail: if the month holds any `Excluded` record, the CLI prints each type with its file and line to stderr, exits 1 and prints no summary.
- Q-007 = report: the CLI prints the summary, then a block below it that is not part of any total, for example `excluded (not in totals): 2 rows "KENP Read" in kdp.csv lines 7, 9`. Units and amounts are not added anywhere.
- `Excluded` records outside the requested month are ignored, like sales outside the month.
- Adding a newly confirmed type (for example a free promotion with 0 revenue) later means one entry in the set plus its mapping: a change request, not this scope.
