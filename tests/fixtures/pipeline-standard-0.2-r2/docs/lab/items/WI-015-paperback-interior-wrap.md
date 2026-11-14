---
id: WI-015
type: item
status: approved
version: 1.0
depends_on: [plan, WI-013, WI-014]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-011, Q-15]
kind: new
execution: todo
risk_flags: []
files: [podpipe/book.py, templates/book/interior-6x9.typ, templates/book/wrap.typ, podpipe/pdfcheck.py, tests/test_book_paperback.py]
size: M
hours: 4
---

# WI-015: Lay out the paperback interior and wraparound cover

## Goal
Every book build also produces a 6×9 in paperback interior with the gutter KDP's table requires, and a wraparound cover whose size matches KDP's cover calculator for that page count.

## Context
- [plan § How each asset is produced](../plan.md#how-each-asset-is-produced) — these bullets give:
  - the two-pass gutter and KDP's gutter table: 24–150 pages 0.375 in · 151–300 0.5 · 301–500 0.625 · 501–700 0.75 · 701–828 0.875; outside margin ≥ 0.25 in without bleed;
  - the wraparound size: 0.125 + 6 + spine + 6 + 0.125 in wide and 9.25 in high; spine = pages × 0.002252 in on white paper;
  - spine text only from 79 pages; back text from the listing draft; the barcode area left clear.
- [plan § Formats, sizes and variants per channel](../plan.md#formats-sizes-and-variants-per-channel) — the `interior-<q>-6x9.pdf` and `cover-<q>-wrap.pdf` rows.
- [plan § Decisions](../plan.md#decisions) — D-08 (no-bleed interior plus wraparound cover, white paper), D-09 (EB Garamond).
- [Shared rules](../plan.md#shared-rules) — Book build (`interior` and `wrap` after `pdf-a4`, before `prices`), Book templates, Book data, PDF checks.
- Trim: A-038. Margins: A-065. Front panel, bleed and back: A-066. Back text: A-070 ([assumptions](../assumptions.md#assumptions)).
- Before starting, the owner must have kept 6×9 in after reading WI-014's price sheet (K-09). If they chose another trim or a split, stop and report.
- Check first: A-030 ([unverified facts](../assumptions.md#unverified-outside-facts)). Read KDP's paperback cover help (https://kdp.amazon.com/en_US/help/topic/G201953020) for the barcode area's size and place and for the identifier rules. If KDP requires something in the files that the plan does not cover (for example an ISBN printed inside), stop and report.

## Acceptance criteria
### AC-1: Gutter follows the page count
- Given fixture books that come to 140, 160 and 320 pages
- When the `interior` step lays each one out
- Then the gutter recorded in `done.json` is 0.375, 0.5 and 0.625 in. Text boxes keep the gutter on the inside edge (mirrored on odd and even pages) and ≥ 0.25 in outside. If the second pass crosses a band, one more pass is made; if the gutter still does not match, the step fails with the reason
- Verify: `uv run pytest tests/test_book_paperback.py -k gutter` (`pdftotext -bbox`)

### AC-2: Interior meets the print rules
- Given an interior PDF, and a test book of 20 pages
- When the PDF checks run
- Then every page is 6×9 in (432 × 648 pt) with no bleed, all fonts are embedded, there are no colour images, and the page count is 24–828. The 20-page book fails the step with "page count 20 outside 24–828"
- Verify: `uv run pytest tests/test_book_paperback.py -k interior_check`

### AC-3: Wraparound size and spine
- Given page counts of 320 and 70
- When the `wrap` step runs
- Then for 320 pages the spine is 0.72064 in, the page is 12.97064 × 9.25 in, and the spine carries the title and author. For 70 pages the spine has no text
- Verify: `uv run pytest tests/test_book_paperback.py -k wrap_size`

### AC-4: Wraparound content
- Given the chosen quarter cover and a current listing with a `## Back cover` section, then no listing at all
- When the `wrap` step runs
- Then the front panel shows the chosen cover at ≥ 300 DPI at placed size (`pdfimages -list`), with its lettering set by Typst. The back carries the listing's back text, and its sha256 goes in `done.json` `settings`. The barcode area (size from A-030) holds no text or image. With no listing, the back is empty and the report warns "back text missing — run podpipe listing, then rebuild"
- Verify: `uv run pytest tests/test_book_paperback.py -k wrap_content`

### AC-5: Matches KDP's own calculator (real sample)
- Given a real sample build and its interior page count
- When KDP's cover-calculator template for 6×9 in, white paper and that page count is downloaded from https://kdp.amazon.com/cover-calculator
- Then the template's full width and height equal those of `cover-<q>-wrap.pdf` within 0.01 in, and the price sheet now says "from interior"
- Verify: manual check; template dimensions, `pdfinfo` output and the price-sheet line go in the evidence

## Files
- `podpipe/book.py` — `interior` (two passes) and `wrap` steps; spine and size formula; page count and bytes in `done.json`.
- `templates/book/interior-6x9.typ` — 6×9 mirrored-margin template; the gutter is a parameter.
- `templates/book/wrap.typ` — back, spine and front panels with the barcode area.
- `podpipe/pdfcheck.py` — gutter, page range, colour, DPI and wraparound-size checks.
- `tests/test_book_paperback.py` — the tests above.

## Behaviour
<!-- optional -->

## Asset specification
Two KDP paperback files. The interior is 6×9 in, has no bleed, mirrored margins, black ink on white paper, embedded fonts, and 24–828 pages. The wraparound cover has a 0.125 in bleed on the outer edges, images at ≥ 300 DPI, spine text from 79 pages, and a clear barcode area. Both go only to KDP, never to Shopify (D-08). No new licence rows.

## Out of scope
- Writing the back text (WI-016); ordering a printed proof or uploading (owner, R-006); hardcover or other trims (brief "Not now").

## Verification
1. `uv run pytest tests/test_book_paperback.py` — all pass.
2. `uv run podpipe book 2026Q4` — report ok; `check.md` all pass for interior and wrap.
3. The AC-5 calculator comparison and the A-030 findings are in the evidence.

## Rollback
<!-- optional -->
