---
id: WI-014
type: item
status: approved
version: 1.0
depends_on: [plan, WI-012, WI-013, WI-015]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-008, Q-11, Q-13]
kind: new
execution: todo
risk_flags: []
files: [<data_root>/book/2027Q1/shopify/, <data_root>/book/2027Q1/checklist.md, pyproject.toml, CHANGELOG.md]
size: M
hours: 2
---

# WI-014: Package the Shopify download, apply the buyer terms and close the checklist

## Goal
The first real book's (`2027Q1`) Shopify download files are ready for the owner to upload, under the store terms already written in `<data_root>/book/terms.md` (WI-015). Every checklist line is ticked or carries its open reason, and the tool's version is bumped to `1.0.0` with a changelog.

## Context
- [plan § Book formats and packaging per channel](../plan.md#book-formats-and-packaging-per-channel) — done only on `2027Q1` in 1–15 April 2027 (O-016). Shopify gets the same EPUB plus a PDF; one zip or two products is settled after A-024. The checklist lines are listed there.
- [plan § Shared rules](../plan.md#shared-rules) — rows Book quarter folder (`shopify/`; `book/terms.md` is store-wide), Channel checklist, Owner-only actions (store, tax and upload actions stay the owner's).
- [assumptions](../assumptions.md#unverified-outside-facts) — before starting, verify at the official source: A-024 (Shopify download size and attachments per product) and A-021 (KDP Select exclusivity; the eBook is not enrolled, K-04). A-025 (VAT) and A-029 (withdrawal consent) were verified in WI-015; this item does not rewrite the terms.
- [brief § Risks](../brief.md#risks) — K-03 (Apple auto-transcripts turned off), K-07 (VAT through Shopify's tax settings), K-08 (consent wording and refund policy).
- Buyer licence line: `templates/buyer-licence.md` (WI-012). Version rule: `0.1.0` becomes `1.0.0` in this last item (A-060).

## Acceptance criteria
### AC-1: The package fits Shopify's verified rule
- Given `book/2027Q1/exports/book.epub` and `…/print.pdf` from WI-012
- When the download is packaged as the verified A-024 rule allows (one zip, or two files for two products)
- Then each file is under the verified size limit, the zip (if used) opens, and the choice is written in `checklist.md`
- Verify: the file sizes against the verified limit, and the zip test, in the evidence (format-validation)

### AC-2: Buyers get exactly what was checked
- Given the files in `book/2027Q1/shopify/`
- When their sha256 is compared with `exports/`
- Then they are identical, the EPUB opens in an e-reader app and the PDF in Acrobat Reader
- Verify: the sha256 of both folders compared; the owner's open check (manual-check)

### AC-3: The store terms are reused, not rewritten
- Given `<data_root>/book/terms.md` from WI-015 and the buyer licence line
- When the "buyer licence" and "refund policy" checklist lines are checked
- Then nothing in `terms.md` contradicts the delivered files or the buyer licence line, and both lines are ticked with `terms.md` as evidence. A mismatch is reported to the owner and the line stays open; this item never edits `terms.md`
- Verify: read `terms.md` against `templates/buyer-licence.md` and `shopify/`; the two lines in `checklist.md` (qa-checklist)

### AC-4: The checklist is closed
- Given `book/2027Q1/checklist.md`
- When the owner confirms the Shopify settings listed in `terms.md` are still applied (K-07) and that Apple auto-transcripts are off (K-03)
- Then all 8 lines are ticked with evidence, or carry the reason they are still open
- Verify: read `<data_root>/book/2027Q1/checklist.md` (qa-checklist)

### AC-5: Version and changelog
- Given every earlier item is accepted
- When the version is bumped
- Then `pyproject.toml` says `1.0.0`, `uv run pod --version` prints `1.0.0`, and `CHANGELOG.md` lists the episode commands and the book commands it contains
- Verify: `uv run pod --version`; read `CHANGELOG.md`

## Files
- `<data_root>/book/2027Q1/shopify/` — the download file(s)
- `<data_root>/book/2027Q1/checklist.md` — the remaining lines
- `pyproject.toml` — version `1.0.0`; `CHANGELOG.md` — new

## Behaviour
<!-- optional -->

## Asset specification
<!-- optional -->
- Formats: the EPUB 3 and the 6×9" PDF, byte-identical to WI-012's checked exports.
- Variants and channels: Shopify only (the KDP files are WI-013's). One zip or two products, per the verified A-024 rule.
- Licence constraints: buyer licence for personal use with no redistribution; AI content as `ai-content.md` lists.
- Checklist: file sizes within the limit · files identical to the checked exports · `terms.md` consistent · VAT and Apple settings confirmed by the owner.

## Out of scope
- Writing or changing the refund policy, consent wording or settings list (WI-015's `book/terms.md`).
- Creating the Shopify product, changing tax settings, or uploading (the owner's, default no). Prices (the owner's).
- Any Shopify package for the test quarter `2026Q4` (O-016).

## Verification
1. The A-021, A-024, A-025 and A-029 rows show `verified` before starting.
2. The size and sha256 checks (AC-1, AC-2).
3. `terms.md` read against the delivered files and the licence line (AC-3).
4. `checklist.md` is closed; `uv run pod --version` — `1.0.0`.

## Rollback
<!-- optional -->
Nothing is uploaded, sold or published here; the owner uploads. To undo, delete `book/2027Q1/shopify/` (made again from `exports/` in minutes) and revert this item's commit to return `pyproject.toml` to `0.1.0` and remove `CHANGELOG.md`. If a defect is found after the owner uploaded, the owner unpublishes the product in Shopify admin, which takes minutes. `terms.md` is untouched, so no buyer term changes.
