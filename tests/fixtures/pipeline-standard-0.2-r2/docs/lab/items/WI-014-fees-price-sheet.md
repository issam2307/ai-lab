---
id: WI-014
type: item
status: approved
version: 1.0
depends_on: [plan, WI-011]
last_updated: 2026-11-14
type_profile: digital-product
traces: [Q-17]
kind: new
execution: todo
risk_flags: []
files: [config/fees.yaml, config/prices.yaml, podpipe/prices.py, podpipe/book.py, tests/test_prices.py]
size: S
hours: 2.5
---

# WI-014: Produce the fees file and price sheet

## Goal
Every book build writes a price sheet that gives each channel's minimum price from sourced, dated fees and VAT rates. It uses the right paperback rate for each price, counts EU earnings net of VAT, and checks the owner's planned prices. The owner sees the sheet before the paperback is built.

## Context
- [plan § Packaging and delivery per channel](../plan.md#packaging-and-delivery-per-channel) — price-sheet bullet and its sub-bullets (O-019). Take from them: `config/fees.yaml` with a source URL and date checked per fee and VAT rate, re-checked every quarter; a search by cent; paperback royalty = rate × net price − print cost; net price = list price on .com and price ÷ (1 + VAT rate) for EU sales (Amazon .de/.fr, Shopify EU buyers, KDP e-book); Shopify card fees on the full price paid; missing or unchecked VAT rate → "unchecked"; Shopify country default (A-080).
- [plan § Decisions](../plan.md#decisions) — D-08 cost column. Print cost for 110–828 pages in black ink: US$1.00 + $0.012/page (.com), €0.75 + €0.012/page (.de, .fr). Paperback rate on .com, .de and .fr: 50% at or below 9.98 USD / EUR, 60% at or above 9.99 (https://kdp.amazon.com/en_US/help/topic/G201834330). The rate is chosen by list price.
- [brief § Evidence](../brief.md#evidence) — take the e-book and Shopify figures from the "KDP royalties" and "Shopify Digital Products app and pricing" rows: 70% e-book option (70% of the price excluding VAT, minus $0.15/MB delivery on .com, band $2.99–$12.99), 35% option (no delivery cost), Shopify Basic US$29/month on the yearly plan, 2.9% + 30¢ per card sale. Take the paperback rate from D-08, not from this row.
- [brief § Risks](../brief.md#risks) — K-09: price before the paperback; a smaller trim or a two-volume split if the price is unattractive.
- [Shared rules](../plan.md#shared-rules) — Book build (`prices` step after the last file-producing step), Book data (`words`, and each file's `pages` and `bytes`), Book folder.
- [plan § How it is checked](../plan.md#how-it-is-checked) — Q-17 row: the hand-checked values used below.
- Page estimate: A-067. Planned prices: A-068. Minimum price definition (lowest price earning more than zero): A-069. Shopify store country and currency: A-080. Shopify EU-buyer VAT rate: A-083 ([assumptions](../assumptions.md#assumptions)).
- Check first ([unverified facts](../assumptions.md#unverified-outside-facts)): A-074, A-075, A-079, A-081. Before the real sheet, the owner reads the store country and currency in the Shopify admin (A-080). Look each value up at its official page. Any value not confirmed there is written `checked: unverified` and printed "unchecked". Until A-081 is checked, .de/.fr paperback prices are treated as including VAT.

## Acceptance criteria
### AC-1: Fees and VAT rates are complete and dated
- Given `config/fees.yaml` (each fee and VAT rate as value, currency or country, unit, source URL, date checked) and a test copy with one fee missing its URL, one checked before the quarter started, and the German printed-book VAT rate missing
- When the `prices` step runs
- Then the real file passes. The test sheet marks the first two "no source" and "re-check this quarter", and the .de paperback figure "unchecked". Its status line says Q-17 is not met and names all three, so the checklist's price line stays open
- Verify: `uv run pytest tests/test_prices.py -k fees_file`

### AC-2: The paperback rate steps with the price on .com
- Given fixture fees equal to the values cited above, 300 pages and a 2 MB EPUB
- When the sheet is computed
- Then the print cost is $4.60. The KDP paperback .com minimum is $9.21 at the 50% rate (break-even 4.60 ÷ 0.50 = 9.20), not $7.67. At $9.98 the rate is 50% and earnings are $0.39; at $9.99 the rate is 60% and earnings are $1.39. The KDP e-book 70% minimum on .com is $2.99 (the band floor)
- Verify: `uv run pytest tests/test_prices.py -k paperback_rate`

### AC-3: EU earnings are net of VAT
- Given the same fixture and a test VAT rate of 10% for Germany and for Shopify's EU buyers
- When the sheet is computed
- Then the .de paperback net price is price ÷ 1.10, and the minimum is €9.58 (break-even 4.35 × 2 × 1.10 = 9.57). The Shopify minimum is 0.35 in the store currency (price ÷ 1.10 − 0.029 × price − 0.30 > 0). The .de row says "VAT-inclusive price assumed (A-081)". The quarter's Shopify plan fee is 3 × 29, with the sales needed to cover it at the planned price
- Verify: `uv run pytest tests/test_prices.py -k eu_vat`

### AC-4: Planned prices and page count source are stated
- Given `config/prices.yaml` with one planned price below its minimum, a quarter with no planned prices, a build with no interior step, and a build whose interior `done.json` has `pages`
- When the sheet is computed for each
- Then a price below its minimum is marked "does not cover fees", and the quarter with no prices shows minimums only. Both sheets say Q-17 is not met. The page count is `words` ÷ 300 marked "estimated (A-067)" without an interior, and the real count marked "from interior" with one. A count outside a fee's page range marks that fee "unchecked"
- Verify: `uv run pytest tests/test_prices.py -k "planned or page_source"`

### AC-5: Real sheet shown to the owner before the paperback
- Given fees and VAT rates looked up at their sources, the store country read from the Shopify admin, and a real sample build
- When `podpipe book 2026Q4` runs
- Then `prices/price-sheet.md` lists, for Shopify, KDP e-book (.com, .de, .fr) and KDP paperback (.com, .de, .fr): each fee and VAT rate with its source, the minimum price, and the planned price's status. The owner confirms 6×9 in, or chooses a smaller trim or a split (K-09), before WI-015 starts
- Verify: the sheet and the owner's choice, in their words, go in the evidence

## Files
- `config/fees.yaml` — every fee, VAT rate and the Shopify store country and currency, each with source URL and date checked.
- `config/prices.yaml` — the owner's planned list prices per quarter and channel (starts empty).
- `podpipe/prices.py` — net price, rate by list price, cent search for minimums, planned-price check, `price-sheet.md`.
- `podpipe/book.py` — registers the `prices` step.
- `tests/test_prices.py` — the tests above, with hand-computed expected values.

## Behaviour
<!-- optional -->

## Asset specification
`price-sheet.md` is an internal sheet, not sold. Amounts stay in each channel's own currency, with no exchange rate. Each row shows channel, marketplace, the fees and VAT rate used with their sources, net price basis, minimum price, planned price, and status. WI-017 copies it into `release/` and links it from the Q-17 checklist line.

## Out of scope
- Choosing prices (the owner, in `config/prices.yaml`); setting prices or the store country in Shopify or KDP (manual, R-006); VAT filing (Q-16 line, WI-017).

## Verification
1. `uv run pytest tests/test_prices.py` — all pass.
2. `uv run podpipe book 2026Q4` — the sheet is written; every unchecked fee or VAT rate is named.
3. The owner's trim decision is recorded in the evidence (K-09).

## Rollback
<!-- optional -->
