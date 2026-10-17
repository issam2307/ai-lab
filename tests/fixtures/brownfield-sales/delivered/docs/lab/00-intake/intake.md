---
id: intake
type: intake
status: approved
version: 1.0
depends_on: []
last_updated: 2026-10-17
---

# Intake — salesbook

## Description
<!-- The owner's raw description, verbatim or lightly cleaned. Do not interpret yet. -->
This is salesbook, a small Python tool I wrote last year. It reads my Etsy and Shopify order exports and prints a monthly sales summary per product and per channel. I now also self-publish coloring books and planners on Amazon KDP, and I want those sales in the same monthly summary.

## Classification

| Field | Value | Why |
|---|---|---|
| Mode | brownfield | Python package `salesbook/` (`__main__.py`, `summary.py`, `model.py`, `money.py`, `importers/etsy.py`, `importers/shopify.py`), tests `tests/test_salesbook.py` with CSV fixtures in `tests/data/`, `README.md`, sample `samples/kdp-royalties-2026-09.csv`; 1 commit (`4864a40 salesbook 0.3.0`, tag `v0.3.0`); no build manifest (run as `python3 -m salesbook`) |
| Profiles | processing-pipeline, automation | processing-pipeline: a batch reporting job (CSV exports in, monthly summary out); automation: reporting for a multi-channel online business — Etsy, Shopify and now Amazon KDP |
| Tier | lite | Internal single-user tool, read-only and reversible, no money movement, no personal data of others in fixtures or KDP sample, change well under two weeks — confirmed by the owner (2026-10-17) |

## Tier rationale
<!-- Which of these apply: handles money · personal data · customers at scale · regulated domain · irreversible actions · >1 month of work. Any of the first four → Full. -->
Full criteria — none fired: the tool reports revenue but moves no money (no payments, refunds, charges or pricing); it serves only the owner (no customers at scale); no regulated domain; it only reads exports and prints a report, so nothing is irreversible.

Lite criteria — all fired: internal and small (owner's own tool); reversible (read-only report); no personal data of others in what was inspected (`tests/data/etsy-sold-orders.csv`, `tests/data/shopify-orders.csv` and `samples/kdp-royalties-2026-09.csv` carry no buyer names or addresses); no money movement; the change (one new importer plus a channel in the summary) is well under two weeks.

Caveat to confirm at onboarding: real Etsy/Shopify exports may carry buyer names or addresses even though the fixtures do not; if salesbook stores or prints them, revisit the tier via `/ai-lab:change-request`.

Owner's answer (2026-10-17): "Lite — it's my own small tool."

Caveat checked at onboarding (2026-10-17): importers read a column whitelist and neither store nor print buyer data — see [onboarding](onboarding.md#inferred-product-intent). Tier stays Lite.

## Known constraints
<!-- optional -->
<!-- Deadlines, budget, platforms already chosen, things the owner said are non-negotiable. -->
- KDP sales must appear in the **same** monthly summary as Etsy and Shopify (per product and per channel).
- Existing CLI contract: `python3 -m salesbook summary --month YYYY-MM <dir>`; tests run with `python3 -m unittest discover -s tests`.
- Observed (not yet owner-confirmed): the KDP sample export is in USD, EUR and GBP, reports royalties rather than sale prices, and carries refunds (`Units Refunded`, `Net Units Sold`) — to be settled in onboarding.
