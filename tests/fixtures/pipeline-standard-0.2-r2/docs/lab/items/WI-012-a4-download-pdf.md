---
id: WI-012
type: item
status: approved
version: 1.0
depends_on: [plan, WI-011]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-008, Q-12, Q-15]
kind: new
execution: todo
risk_flags: []
files: [podpipe/book.py, templates/book/a4.typ, fonts/EBGaramond/, podpipe/pdfcheck.py, config/licences.csv, tests/test_book_pdf.py]
size: M
hours: 3.5
---

# WI-012: Lay out the A4 download PDF

## Goal
Every book build also produces an A4 PDF for the Shopify download. It is set in EB Garamond with the fonts embedded and a linked contents, and it passes the PDF check script.

## Context
- [plan § How each asset is produced](../plan.md#how-each-asset-is-produced) — layout uses our own Typst template (D-07).
- [plan § Formats, sizes and variants per channel](../plan.md#formats-sizes-and-variants-per-channel) — the `book-<q>-a4.pdf` row: A4, even margins, cover as page 1 (added in WI-013), fonts embedded, linked contents (A-037).
- [plan § Decisions](../plan.md#decisions) — D-07: Pandoc → Typst → PDF. D-09: EB Garamond, under the SIL Open Font Licence, with its source URL.
- [Shared rules](../plan.md#shared-rules) — Book build (the `pdf-a4` step goes after `epub`), Book templates, Book data, PDF checks, Licence register.
- Margins and type size: A-065. The PDF check uses poppler-utils, registered as a tool: A-073 ([assumptions](../assumptions.md#assumptions)).
- `podpipe licences check` already fails on any file in `fonts/` without a register row (WI-001).

## Acceptance criteria
### AC-1: A4 layout
- Given a current `source` step
- When `podpipe book 2027Q1` runs
- Then `pdf-a4/book-<q>-a4.pdf` has A4 pages (595 × 842 pt). It holds the title page, the licence page, the contents, then each episode starting on a new page, with equal margins (A-065)
- Verify: `uv run pytest tests/test_book_pdf.py -k a4_layout` (`pdfinfo`, `pdftotext -bbox`)

### AC-2: Fonts embedded and registered
- Given the built PDF, and a test `fonts/` folder holding one font file that has no register row
- When `pdffonts` and `podpipe licences check` run
- Then every font in the real PDF is EB Garamond with embedded "yes", and the check passes with the EB Garamond, Typst and poppler-utils rows. The test folder makes the check fail and name the font
- Verify: `uv run pytest tests/test_book_pdf.py -k fonts`, then `uv run podpipe licences check`

### AC-3: A failed check fails the build
- Given a test template that sets Letter page size
- When the build runs
- Then the `pdf-a4` step fails, `check.md` names the page-size failure, and the build does not become current
- Verify: `uv run pytest tests/test_book_pdf.py -k check_fails`

### AC-4: Contents are linked
- Given the real sample PDF
- When 3 contents entries and 3 bookmarks are clicked in a PDF viewer
- Then each one jumps to the start of its episode
- Verify: manual check; screenshots go in the evidence

### AC-5: Real sample passes its checks
- Given a real quarter's approved episodes (for example `2026Q4`)
- When `podpipe book 2026Q4` runs
- Then every line of `check.md` passes, and the owner reads 3 pages and finds them readable on screen and printed on A4
- Verify: `check.md` and the owner's note go in the evidence

## Files
- `podpipe/book.py` — the `pdf-a4` step: Pandoc to Typst with `templates/book/a4.typ`, then `typst compile --font-path fonts`, then the PDF check; page count and bytes go in `done.json`.
- `templates/book/a4.typ` — the A4 page template.
- `fonts/EBGaramond/` — the font files from the D-09 source, with `OFL.txt`.
- `podpipe/pdfcheck.py` — the PDF checks rule; WI-013 and WI-015 add their checks here.
- `config/licences.csv` — rows for EB Garamond (font), Typst (tool) and poppler-utils (tool).
- `tests/test_book_pdf.py` — the tests above.

## Behaviour
<!-- optional -->

## Asset specification
Format: PDF, A4 portrait, even margins, all fonts embedded, linked contents and bookmarks, black text. Channel: Shopify download only (D-08). The KDP paperback has its own interior (WI-015). Licence: EB Garamond under the SIL Open Font Licence, which allows embedding in sold books (D-09, Q-12). Typst and poppler versions go in `done.json` `settings`.

## Out of scope
- The cover as page 1 (WI-013); the 6×9 interior and its gutter (WI-015); the EPUB stylesheet (WI-011).

## Verification
1. `uv run pytest tests/test_book_pdf.py` — all pass.
2. `uv run podpipe book 2026Q4` — report ok; `check.md` all pass.
3. `uv run podpipe licences check` — exit 0.
4. The AC-4 and AC-5 manual checks are in the evidence.

## Rollback
<!-- optional -->
