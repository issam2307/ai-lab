---
id: WI-011
type: item
status: approved
version: 1.0
depends_on: [plan, WI-009]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-009, R-008, Q-03, Q-13, Q-15]
kind: new
execution: todo
risk_flags: []
files: [podpipe/book.py, podpipe/cli.py, templates/book/front.md, templates/book/epub.css, config/licences.csv, tests/test_book_epub.py]
size: M
hours: 4
---

# WI-011: Build the quarter's book source and EPUB

## Goal
`podpipe book <q>` gathers the quarter's approved episodes, once each, into a book source and an EPUB 3 that passes EPUBCheck and Kindle Previewer, in a new build that becomes current only when complete.

## Context
- [plan § How each asset is produced](../plan.md#how-each-asset-is-produced) — first bullet: which episodes, their order, and the parts of `book.md`. Each episode section has number, title, date, and the transcript without timestamps.
- [plan § Formats, sizes and variants per channel](../plan.md#formats-sizes-and-variants-per-channel) — the `book-<q>.epub` row. The cover is embedded later, in WI-013.
- [plan § Decisions](../plan.md#decisions) — D-07: Pandoc → EPUB 3 with our own stylesheet. D-10: EPUBCheck 5.x, then Kindle Previewer.
- [Shared rules](../plan.md#shared-rules) — Quarter, Book folder, Book build, Book data, Book templates, Transcript format (strip the tags), Review set (read only `approved/`), Licence register, Commands.
- Episode number, title and date come from the episode's current intake `meta.json` ([plan § Pipeline flow](../plan.md#pipeline-flow), intake row).
- Front-matter text: A-063. No font embedded in the EPUB: A-064. Which tools get register rows: A-073. Language `en`: A-004 ([assumptions](../assumptions.md#assumptions)).
- Check first ([unverified facts](../assumptions.md#unverified-outside-facts)): A-047 in Pandoc's licence terms (https://github.com/jgm/pandoc); A-027 and A-019 in KDP's content guidelines (https://kdp.amazon.com/en_US/help/topic/G200672390). Write what each says in the evidence. Stop and report if Pandoc's licence reaches the output, or if KDP refuses books whose transcripts a platform already shows.

## Acceptance criteria
### AC-1: Right episodes, once each, in order
- Given a test data root with: quarter episodes approved (one of them approved twice, so it also has `approved-<date>/`), one quarter episode not approved, and one episode from another quarter
- When `podpipe book 2027Q1` runs
- Then `book.md` has one section per approved quarter episode, ordered by number, each exactly once, with transcript tags removed. The unapproved episode is listed under `skipped` in `book.json` and in the report
- Verify: `uv run pytest tests/test_book_epub.py -k select`

### AC-2: Front matter and metadata
- Given `templates/book/front.md` filled in and `author` set in `config/pipeline.yaml`
- When the build runs
- Then the EPUB opens with the title page, the copyright and buyer-licence page (personal use, no redistribution — Q-13), then the contents. `dc:title` equals the `book.json` title, `dc:language` is `en`, and all text is real text
- Verify: `uv run pytest tests/test_book_epub.py -k front` (reads the EPUB's package file and its first pages)

### AC-3: EPUBCheck gates the build
- Given a real build, and a test build whose epub step is fed an invalid EPUB (Pandoc stubbed)
- When EPUBCheck runs inside the epub step
- Then the real build has 0 errors and becomes current. The invalid one fails the epub step with the error count, `STATUS.md` shows `2027Q1 · failed`, and `current.json` still points to the earlier build
- Verify: `uv run pytest tests/test_book_epub.py -k epubcheck`

### AC-4: Safe to re-run
- Given a current build
- When `podpipe book 2027Q1` runs again with no change
- Then a new build folder is made and the earlier one is kept. The sha256 of `book.md` is identical and no episode appears twice
- Verify: `uv run pytest tests/test_book_epub.py -k rerun`

### AC-5: Opens in the target readers
- Given the EPUB built from a real quarter's approved episodes (for example `2026Q4`)
- When it is opened on Windows
- Then Kindle Previewer reports no errors, and Calibre's viewer and Thorium Reader both show the contents and text correctly (A-042)
- Verify: manual check. The Kindle Previewer log and 3 screenshots go in the evidence. `uv run podpipe licences check` passes with the new Pandoc, EPUBCheck and Java rows

## Files
- `podpipe/book.py` — build folder, `BOOK_STEPS` (source, epub), episode selection, `book.md`, `book.json`, Pandoc and EPUBCheck calls, report, `current.json`, `STATUS.md` line.
- `podpipe/cli.py` — `book <q>` command; it runs the licence check first.
- `templates/book/front.md` — metadata, title page, copyright and buyer-licence page.
- `templates/book/epub.css` — EPUB stylesheet.
- `config/licences.csv` — rows for Pandoc, EPUBCheck and the Java runtime (kind `tool`).
- `tests/test_book_epub.py` — the tests above, on a temporary data root.

## Behaviour
<!-- optional -->

## Asset specification
EPUB 3 made by Pandoc with `templates/book/epub.css`, carrying `dc:title` and `dc:language en`, with no embedded font (A-064). There are no images yet; any image added later needs alt text. Channels: Shopify download and KDP e-book. The pandoc, epubcheck and java versions go in `done.json` `settings`. This feeds two release-checklist lines in WI-017: file checks (Q-15) and the licence page (Q-13).

## Out of scope
- Cover (WI-013), PDFs (WI-012, WI-015), listings (WI-016), packaging and any upload (WI-017, R-006). Editing transcripts: the owner does that in episode review.

## Verification
1. `uv run pytest tests/test_book_epub.py` — all pass.
2. `uv run podpipe book 2026Q4` on the real approved episodes — report ok, EPUBCheck 0 errors.
3. The AC-5 manual checks, with log and screenshots in the evidence.
4. sha256 of one episode's `approved/transcript.md` before and after the build — unchanged.

## Rollback
<!-- optional -->
