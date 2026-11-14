---
id: WI-013
type: item
status: approved
version: 1.0
depends_on: [plan, WI-010, WI-012]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-010, Q-04, Q-07]
kind: new
execution: todo
risk_flags: []
files: [podpipe/bookcover.py, templates/book/cover.typ, templates/book/a4.typ, podpipe/book.py, podpipe/cli.py, tests/test_book_cover.py]
size: M
hours: 3
---

# WI-013: Make the quarter cover and embed it in the EPUB and PDF

## Goal
Each quarter gets 4 repeatable portrait cover candidates in the show's style. The owner picks one, and the build turns it into the e-book cover and Shopify image, with the lettering set by the layout. That cover is embedded in the EPUB and placed as page 1 of the A4 PDF.

## Context
- [plan § How each asset is produced](../plan.md#how-each-asset-is-produced) — the quarter cover uses the same style recipe in portrait format. Title, quarter and author are set by Typst in the book font, never drawn by the image model (A-041).
- [plan § Formats, sizes and variants per channel](../plan.md#formats-sizes-and-variants-per-channel) — the `cover-<q>.jpg` row (1600×2560 px, RGB JPEG); the EPUB row (cover embedded, alt text on every image); the A4 row (cover as page 1).
- [plan § Pipeline flow](../plan.md#pipeline-flow) — the **Cover** bullet: style recipe in `config/cover-style.yaml`, generated at native size, then resampled (A-043).
- [plan § Decisions](../plan.md#decisions) — D-05 Z-Image-Turbo with 8 steps and guidance 0; D-06 text recipe only, no style images, no lettering. K-11 still applies.
- [Shared rules](../plan.md#shared-rules) — Cover seeds (quarter key), GPU discipline, Text model calls, Book build (`cover` step before `epub`), Book folder (`covers/`), Book data, Book templates, PDF checks.
- Reuse the generation and recording code in `podpipe/stages/cover.py` and the `prompts/subject.md` prompt from WI-010.
- How candidates, the choice and the subject work: A-062. Crops: A-066 ([assumptions](../assumptions.md#assumptions)).

## Acceptance criteria
### AC-1: Candidates generated, build waits for a choice
- Given a quarter with no cover attempt
- When `podpipe book 2027Q1` runs
- Then `covers/1/` holds `cover-1..4.png` (portrait, RGB, no alpha) and `cover.json` (subject, full prompt, 4 seeds from the quarter rule, steps, guidance, native size, model revision, package versions). The cover step then fails with "choose a cover: podpipe book 2027Q1 --cover N", and nothing becomes current
- Verify: `uv run pytest tests/test_book_cover.py -k candidates` (model stubbed), then the real run

### AC-2: Same seed, same image
- Given a candidate's recorded seed and settings
- When it is generated again on the same PC
- Then the image sha256 is identical (Q-04)
- Verify: `uv run pytest tests/test_book_cover.py -k repeat`

### AC-3: E-book cover with set lettering
- Given candidates in `covers/1/`
- When `podpipe book 2027Q1 --cover 2` runs, then `podpipe book 2027Q1` runs again, then `--new-cover` runs
- Then `cover/cover-<q>.jpg` is 1600×2560, RGB JPEG, with the title, quarter label and author from `book.json` set in EB Garamond over candidate 2. `covers/choice.json` records attempt 1 and candidate 2, and the second build reuses that choice. `--new-cover` makes `covers/2/` with new seeds, keeps `covers/1/`, and waits for a choice again
- Verify: `uv run pytest tests/test_book_cover.py -k ebook_cover`

### AC-4: Embedded in the EPUB and the A4 PDF
- Given a build with a chosen cover
- When the epub and pdf-a4 steps run
- Then the EPUB's cover image is `cover-<q>.jpg` with alt text equal to the title, and EPUBCheck still shows 0 errors. Page 1 of the A4 PDF is the cover with its lettering, and its fonts are embedded
- Verify: `uv run pytest tests/test_book_cover.py -k embed`

### AC-5: Owner judges the real cover
- Given the real sample quarter
- When the owner looks at the 4 candidates and the final cover in Kindle Previewer and in the PDF
- Then the chosen cover has no garbled marks or obvious artefacts and matches the episode covers' style (Q-07). Each stage's peak GPU memory is in the report, and `ollama ps` is empty afterwards
- Verify: manual check. Images, the owner's note, `report.json` and `ollama ps` output go in the evidence

## Files
- `podpipe/bookcover.py` — subject, portrait candidates, choice, resampling, Typst lettering, then JPEG.
- `templates/book/cover.typ` — the lettering layout over the chosen image, for the e-book cover and A4 page 1.
- `templates/book/a4.typ` — places the cover as page 1.
- `podpipe/book.py` — `cover` step before `epub`; passes the cover and its alt text to Pandoc's EPUB cover option.
- `podpipe/cli.py` — `--cover N` and `--new-cover` on `book`.
- `tests/test_book_cover.py` — the tests above.

## Behaviour
<!-- optional -->

## Asset specification
One generated image per quarter serves as the e-book cover (`cover-<q>.jpg`, 1600×2560 px, RGB JPEG), as the Shopify product image (the same file) and as A4 page 1. WI-015 reuses it for the wraparound front panel. It uses no style images (D-06, K-11) and no generated lettering (A-041). KDP's AI-disclosure answer for it is "AI-generated" (the Q-01 line in WI-017). No new licence rows: Z-Image-Turbo and EB Garamond are already registered.

## Out of scope
- The wraparound cover (WI-015); listing preview text (WI-016); a trained style model (brief "Not now").

## Verification
1. `uv run pytest tests/test_book_cover.py` — all pass.
2. `uv run podpipe book 2026Q4`, then `uv run podpipe book 2026Q4 --cover N` — report ok, EPUBCheck 0 errors, `check.md` all pass.
3. The AC-5 manual check is in the evidence.

## Rollback
<!-- optional -->
