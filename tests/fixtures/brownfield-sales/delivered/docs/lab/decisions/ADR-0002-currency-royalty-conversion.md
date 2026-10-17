---
id: ADR-0002
type: adr
status: approved
version: 1.0
depends_on: [brief, onboarding]
last_updated: 2026-10-17
---

# ADR-0002: Native currency and royalty carried on `Sale`, converted to EUR in one step after the month filter

## Context
R-003 and R-004 need KDP revenue and royalty in EUR. R-005 and R-006 need a rate per currency per month, and a run must fail when a rate is missing. Etsy and Shopify must not change (C-01, C-06), and the 4 existing tests must pass unchanged (C-05, NFR-002). Amounts are integer cents (C-03), and the sample totals must match hand-computed EUR cents exactly (NFR-001). Today `Sale` has no currency, and TOTAL adds all cents together (`salesbook/model.py:5-13`, `summary.py:44`). RISK-004 is the shared model touching every channel.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| 1. `Sale` gains trailing defaulted fields `currency="EUR"` and `royalty=None`. Importers keep native amounts. A new `convert(sales, month, rates)` step runs between `load` and `summarize`: it keeps the sales of the month and converts each non-EUR sale to EUR | Etsy and Shopify constructors stay positional and unchanged; a rate is needed only for the month being summarized; one place for the rounding rule | One more step in the CLI | Low; reversible |
| 2. Convert inside the KDP importer at parse time (`parse(rows, rates)`) | `Sale` stays EUR-only | Changes the importer interface; a KDP file holding another month fails the run for lack of a rate it does not need; `load` needs the rates | Low; harder to undo later |
| 3. Convert in `summarize`, on sub-totals per currency | Fewer rounding operations | `summarize` gains rates and currency grouping; the cents then depend on the grouping, which Q-006 is still open on | Medium; reversible |

## Decision
**Option 1.** It is the only option that leaves the Etsy and Shopify code paths untouched and makes the rounding independent of the Q-006 grouping.

Owner decision Q-011, 2026-10-17: "Accept both ADR-0002 and ADR-0003 as recommended."

```python
@dataclass(frozen=True)
class Sale:                      # existing 7 fields unchanged, then:
    currency: str = "EUR"        # ISO code of revenue/royalty; "EUR" after convert()
    royalty: int | None = None   # cents; None = channel has no royalty (Etsy, Shopify)

def convert(sales, month, rates) -> list[Sale]   # raises MissingRates(month, currencies)
```

Rounding rule: one rounding per sale, separately for revenue and royalty: `eur_cents = round_half_up(Decimal(native_cents) / units_per_eur)` (direction per Q-010, [ADR-0001](ADR-0001-rates-file.md)), to whole cents, using `ROUND_HALF_UP`. This is the same mode as `money.to_cents`. Native cents are `to_cents(text)`, that is the amount × 100, for any currency. KDP native revenue is `to_cents(Avg. Offer Price without tax) × Net Units Sold`, which is exact. KDP native royalty is `to_cents(Royalty)`.

## Consequences
- EUR sales pass through `convert` as the same object (identity), so Etsy and Shopify output stays byte-identical (C-01, C-06).
- `convert` first collects every missing currency for the month, then raises once. The CLI prints `missing rate for USD, GBP in 2026-09 (rates.csv)` to stderr, exits 1 and prints no summary (R-006, M-02).
- `summarize` rejects any non-EUR sale in the month with an error. This guards against a caller skipping `convert`, because silent mixing would break G-02.
- The NFR-001 hand computation is per row, so it holds whatever grouping Q-006 picks.
- The rounding rule lives in `money.py` (conventions: amounts go through `money`).
