---
id: WI-016
type: item
status: approved
version: 1.0
depends_on: [plan, WI-013, WI-015]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-012]
kind: new
execution: todo
risk_flags: []
files: [podpipe/listing.py, prompts/listing.md, podpipe/cli.py, tests/test_listing.py]
size: S
hours: 2.5
---

# WI-016: Draft the listing texts

## Goal
`podpipe listing <q>` drafts the Shopify and KDP listing texts and the paperback back text from the quarter's approved show notes. Every format and page count in them matches the built files, and every invented fact is flagged for the owner.

## Context
- [plan § Listing content](../plan.md#listing-content) — the whole section. Drafts come from approved show notes only. Shopify gets a title and description. KDP gets a title, subtitle, description (≤ 4,000 characters including markup) and up to 7 keyword phrases (A-048). The same fact check as the notes applies (K-06). Format and page count come from the built files, and the only preview image is the quarter cover.
- [plan § How each asset is produced](../plan.md#how-each-asset-is-produced) — the back text of the wraparound cover comes from the listing draft (A-070).
- [Shared rules](../plan.md#shared-rules) — Text model calls, GPU discipline, Fact check (its sources: the quarter's `approved/transcript.md` files and `names.csv`), Names list, Review set (`approved/shownotes.md`), Book folder, Book build (the `listing` command), Book data.
- Check first ([unverified facts](../assumptions.md#unverified-outside-facts)):
  - A-026: does Shopify require disclosure of AI-made product images or covers? Read Shopify's Acceptable Use Policy (https://www.shopify.com/legal/aup) and its product-listing help. If it does, stop and report: the plan has no line for it.
  - A-048: KDP's keyword help (https://kdp.amazon.com/en_US/help/topic/G201189630). Apply a per-box limit if one is stated.

## Acceptance criteria
### AC-1: Drafts from approved show notes only
- Given a current book build and approved show notes for the quarter's episodes
- When `podpipe listing 2027Q1` runs (model stubbed)
- Then `builds/<run-id>/listing/` holds two files. `listing-shopify.md` has a title and a description. `listing-kdp.md` has a title, subtitle, description, keywords and a `## Back cover` section. The recorded model input holds only the approved show notes and `book.json`
- Verify: `uv run pytest tests/test_listing.py -k drafts`

### AC-2: Limits are enforced
- Given stubbed replies with a 4,001-character KDP description, 8 keyword phrases, or a back text over 150 words
- When the listing runs
- Then the step fails with the limit that was broken, writes no `done.json`, and keeps the previous listing current. It never cuts text silently
- Verify: `uv run pytest tests/test_listing.py -k limits`

### AC-3: Stated facts match the delivered files
- Given the current build
- When the drafts are written
- Then the formats (EPUB and A4 PDF for Shopify; e-book and 6×9 in paperback for KDP) and the paperback page count are inserted from the build's `done.json` facts, not from the model. The only preview image named is `cover-<q>.jpg`. A stubbed reply that states another page count fails the listing check
- Verify: `uv run pytest tests/test_listing.py -k matches`

### AC-4: Invented facts are flagged
- Given a stubbed reply with a year, a number and a name found in no approved transcript and not in `names.csv`
- When the fact check runs
- Then exactly those three are listed in `listing/fact-flags.md`, each with its sentence
- Verify: `uv run pytest tests/test_listing.py -k planted`

### AC-5: Real sample
- Given the real sample quarter with a current build
- When `podpipe listing 2026Q4` runs, followed by `podpipe book 2026Q4`
- Then the report is ok, with duration and peak GPU memory, and `ollama ps` is empty afterwards. The rebuilt wraparound back shows the new back text. The owner reads the drafts and `fact-flags.md`
- Verify: `report.json`, `ollama ps`, and `pdftotext` of the wraparound back go in the evidence, with the owner's note

## Files
- `podpipe/listing.py` — the `listing` step: inputs, model call, facts inserted from the build, limits, fact check.
- `prompts/listing.md` — the instruction and the reply schema (title, subtitle, descriptions, keywords, back cover).
- `podpipe/cli.py` — `listing <q>` command; it fails with "book build not current" when there is no current build.
- `tests/test_listing.py` — the tests above, model stubbed.

## Behaviour
<!-- optional -->

## Asset specification
Listing texts in Markdown, which the owner copies by hand into Shopify and KDP. The KDP description is ≤ 4,000 characters including markup, with ≤ 7 keyword phrases. The back text is ≤ 150 words (A-070) and is used only on the wraparound cover. The only preview image is `cover-<q>.jpg`. KDP's AI-disclosure answers belong to the WI-017 checklist, not to the listing. The prompt's sha256 and the model settings go in `done.json`.

## Out of scope
- Entering the texts in Shopify or KDP (owner, R-006); packaging (WI-017); fixing flagged facts (the owner edits the copies in `release/`).

## Verification
1. `uv run pytest tests/test_listing.py` — all pass.
2. AC-5 on the real sample — report, `ollama ps`, the wraparound back text and the owner's note are in the evidence.
3. The A-026 and A-048 findings are in the evidence.

## Rollback
<!-- optional -->
