---
id: WI-012
type: item
status: approved
version: 1.0
depends_on: [plan, WI-011]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-008, R-007, Q-11, Q-13]
kind: new
execution: todo
risk_flags: [external-party]
files: [<data_root>/book/2027Q1/exports/book.epub, <data_root>/book/2027Q1/exports/print.pdf, templates/buyer-licence.md, LICENCES.md, <data_root>/book/2027Q1/checklist.md]
size: M
hours: 3
---

# WI-012: Make the EPUB and the print PDF in Reedsy Studio and pass their checks

## Goal
The first real book's manuscript (`2027Q1`) is imported into Reedsy Studio and exported as an EPUB 3 and a 6×9" print PDF. Both carry the buyer licence, and both pass EPUBCheck, Kindle Previewer and the PDF checks.

## Context
- [plan § Book formats and packaging per channel](../plan.md#book-formats-and-packaging-per-channel) — done only on `2027Q1`, in 1–15 April 2027 next to the last proofreading, never on the test quarter `2026Q4` (O-016); Reedsy Studio at 6×9" (A-044), EPUB 3 and print PDF exports, Reedsy's acknowledgment on the copyright page, and which file serves which channel.
- [plan § Decisions](../plan.md#decisions) — D-11: Reedsy Studio (free; import DOCX ≤ 50 MB; FAQ URLs in that row).
- [plan § Shared rules](../plan.md#shared-rules) — rows Book quarter folder (`exports/`, test-quarter scope), Channel checklist, Owner-only actions, Licence register (rows for EPUBCheck, Kindle Previewer, Reedsy Studio and the chosen font theme).
- [assumptions](../assumptions.md#unverified-outside-facts) — before starting, verify A-051 (Reedsy exports EPUB 3 and print PDF at 6×9", and its font themes may be embedded in a sold book); A-065 (chapters split at Heading 1) is checked by AC-1. [A-069](../assumptions.md#assumptions): the owner proofreads each episode's `transcript.md` before approving it, so the manuscript holds the proofread text.
- [brief § Quality requirements](../brief.md#quality-requirements) — Q-11 (EPUBCheck 0 errors, Kindle Previewer, PDF in Acrobat Reader and printed at trim) and Q-13 (buyer licence: personal use, no redistribution). The owner works in Reedsy; the builder prepares the licence text and runs the local checks.

## Acceptance criteria
### AC-1: The import shows one chapter per episode
- Given every `2027Q1` episode approved and `book/2027Q1/manuscript.docx` built by `uv run pod book 2027Q1` (WI-010, WI-011)
- When the owner imports it into a new Reedsy Studio book
- Then each episode is one chapter, with intro, cover, transcript and sources in order, and no chapter is split or merged
- Verify: the owner's screenshot of the chapter list (manual-check)

### AC-2: Front matter and licence
- Given the Reedsy book
- When the copyright page is set
- Then it carries Reedsy's required acknowledgment and the buyer licence line from `templates/buyer-licence.md` (personal use, no redistribution). The font theme has a `LICENCES.md` row allowing embedding in a sold book
- Verify: the copyright page in both exports; `uv run python scripts/check_licences.py` exits 0

### AC-3: The EPUB passes
- Given `book/2027Q1/exports/book.epub`
- When it is checked
- Then EPUBCheck reports 0 errors and Kindle Previewer opens it with no errors and correct chapters and images
- Verify: `java -jar epubcheck.jar <data_root>/book/2027Q1/exports/book.epub` shows 0 errors; the Kindle Previewer screenshot (format-validation)

### AC-4: The print PDF passes
- Given `book/2027Q1/exports/print.pdf`
- When it is opened and one page printed at 100%
- Then Acrobat Reader shows a 6×9" page size with all fonts embedded, and the printed page matches the trim
- Verify: Acrobat Reader's Document Properties (page size, fonts) and the owner's print check (manual-check)

### AC-5: Checklist lines ticked
- Given the checks above passed
- When `book/2027Q1/checklist.md` is updated
- Then the EPUBCheck and Kindle Previewer lines are ticked, each with its evidence path
- Verify: read `<data_root>/book/2027Q1/checklist.md` (qa-checklist)

## Files
- `<data_root>/book/2027Q1/exports/book.epub`, `…/print.pdf` — the Reedsy exports
- `templates/buyer-licence.md` — the buyer licence line, reused in WI-014
- `LICENCES.md` — rows for Reedsy Studio, its font theme, EPUBCheck and Kindle Previewer
- `<data_root>/book/2027Q1/checklist.md` — two lines ticked

## Behaviour
<!-- optional -->

## Asset specification
<!-- optional -->
- Formats: EPUB 3 (for the KDP eBook and Shopify) and a print PDF at 6×9" trim (the KDP paperback interior in WI-013, and the Shopify PDF in WI-014).
- Variants: one EPUB and one PDF for `2027Q1`, with no channel-specific edits here. KDP-specific checks happen in WI-013.
- Licence constraints: only a font theme with a recorded embedding licence. The covers are AI-generated and listed in `ai-content.md`.
- Checklist: EPUBCheck 0 errors · Kindle Previewer clean · PDF 6×9" with fonts embedded · Reedsy acknowledgment · buyer licence line.

## Out of scope
- Any Reedsy import or export for the test quarter `2026Q4` (O-016).
- The KDP paperback wrap and previewer (WI-013); the Shopify package (WI-014); refund, consent and VAT wording (WI-015's `book/terms.md`).
- Any upload to a sales channel (the owner's, default no).

## Verification
1. A-051 shows `verified` in `assumptions.md` before starting.
2. AC-1 import and screenshot.
3. `java -jar epubcheck.jar …/2027Q1/exports/book.epub` — 0 errors; Kindle Previewer; then the PDF checks in Acrobat Reader and a test print.
4. `uv run python scripts/check_licences.py` — exits 0.

## Rollback
<!-- optional -->
This item sends the `2027Q1` manuscript to Reedsy Studio, an outside service. Nothing is published or sold. To undo, delete the book in the Reedsy Studio dashboard and the local `exports/` files, which takes minutes. The manuscript stays rebuildable with `uv run pod book 2027Q1`.
