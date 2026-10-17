---
id: ADR-0001
type: adr
status: approved
version: 1.0
depends_on: [brief, onboarding]
last_updated: 2026-10-17
---

# ADR-0001: Monthly rates file — location, detection and format

## Context
R-005 needs one rate per currency per month, kept by the owner in a small file (Q-002). R-006 says a missing rate fails the run. C-02 says today's invocation keeps working, including runs with no KDP file and no rates file. C-03 says amounts are integer cents, never float. C-04 allows stdlib only. RISK-002: `load` globs every `*.csv` in the export folder (`salesbook/summary.py:11-18`), so a rates CSV placed there would be skipped or misdetected as an export.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| 1. Fixed name `rates.csv` in the export folder. `load` skips that name before detection. No CLI change | One folder per run; no new flag; C-02 kept as is | The name is reserved; if the owner keeps one folder per month, the file is copied into each one | Lowest; reversible (one constant) |
| 2. Optional `--rates PATH` flag, no default | One master file anywhere; explicit | An extra flag on every run with USD/GBP sales (forgetting it fails safely through R-006); a file inside the export folder still needs excluding by path | Low; reversible |
| 3. Both: default `<folder>/rates.csv`, overridable by `--rates` | Covers both habits | Two code paths and two tests, more than C-07 needs | Low to medium; reversible |
| 4. Detect any CSV whose header is the rates header | Any file name | A second kind of "importer" inside `load`; ambiguous when two such files exist; same subset risk as RISK-005 | Medium; reversible |

## Decision
**Option 1.** It is the only option that adds no CLI surface, and it removes RISK-002 for the one name the owner uses.

Owner decision Q-009, 2026-10-17: "rates.csv in the export folder — I keep one folder per month anyway."
Owner decision Q-010, 2026-10-17: "units_per_eur — I'll copy the ECB number as is."

File format (UTF-8 CSV, one file collecting all months, the owner appends rows each month):

```
month,currency,units_per_eur      # header — direction in the column name (Q-010)
2026-09,USD,1.1253
2026-09,GBP,0.84385
```

- `units_per_eur` = units of the currency per 1 EUR, the way the ECB publishes its reference rates. Conversion divides by it. The column name makes the direction explicit, and the file must use exactly that header.
- Rates are parsed with `Decimal`, never float. Each rate must be > 0. `month` is `YYYY-MM`. `currency` is the ISO code as written in KDP `Currency`.
- The file is optional. It is read only if present. A rate is looked up only for a non-EUR sale in the requested month. EUR is never looked up.
- A malformed file fails the run and the message names the line: wrong header, bad month, rate ≤ 0 or not a number, or a duplicate `(month, currency)`.

## Consequences
- `load` skips `rates.csv` by exact name before detection, so it never appears in `skipped`. The existing assertion `skipped == []` is not affected (C-05).
- A run with no KDP file and no rates file behaves exactly as today (C-02). A KDP month in EUR only needs no rates file either.
- Residual risk: a rates file saved under another name is skipped silently like any unknown CSV. Skipped-file reporting is deferred, so this case has no warning. With USD/GBP sales present, the run still fails through R-006, so it is never silently wrong.
- Rate source and timing (monthly average, end of month, bank rate) are the owner's choice. The tool does not fetch rates and has no network access (C-04, no paid services).
