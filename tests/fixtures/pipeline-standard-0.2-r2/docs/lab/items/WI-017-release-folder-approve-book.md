---
id: WI-017
type: item
status: approved
version: 1.0
depends_on: [plan, WI-014, WI-015, WI-016]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-006, Q-01, Q-13, Q-14, Q-16, Q-17, Q-12]
kind: new
execution: todo
risk_flags: []
files: [podpipe/release.py, podpipe/book.py, podpipe/cli.py, pyproject.toml, CHANGELOG.md, tests/test_release.py]
size: M
hours: 3.5
---

# WI-017: Package the release folder and checklist, add approve-book, bump the version

## Goal
Each book build leaves a release checklist for the owner to tick. Only when every line is ticked and the files agree does `podpipe approve-book` copy them into per-channel release folders for manual upload. The product ships as version 1.0.0.

## Context
- [plan § Packaging and delivery per channel](../plan.md#packaging-and-delivery-per-channel) — the contents of `release/shopify/` and `release/kdp/`, the checklist and price sheet beside them, the store settings the owner makes, and the checklist's line list (C-08, Q-01, K-01, Q-12, Q-13, Q-14, Q-15, Q-16, Q-17).
- Same section, **Flagged quotes** bullet (K-02, O-018) — one tick line per item in the `approved/quotes.md` of every episode in the book; `approve-book` refuses while any is unticked; a quarter without quotes gets one line saying so.
- [plan § Points approved by a person](../plan.md#points-approved-by-a-person) — `approve-book` runs after the checklist is ticked, including every flagged-quote line. Files are left for manual upload (A-020). The code has no upload or send function, and the configuration holds no account or key (Q-10).
- [plan § How it is checked](../plan.md#how-it-is-checked) — "K-02 flagged quotes (O-018)" row.
- [Shared rules](../plan.md#shared-rules) — Book folder, Book build (`checklist` is the last step), Book data (`episodes` ids give the episodes to read), Flag files (`quotes.md` items: `[hh:mm:ss]`, the text, the source if named), Review set (the owner-edit hash rule, applied here to the checklist), Licence register.
- The approve-book guard: A-071. A quote with no line counts as unticked: A-084. Version: A-072 ([assumptions](../assumptions.md#assumptions)).
- Check first ([unverified facts](../assumptions.md#unverified-outside-facts)): A-019 and A-027 in KDP's content guidelines (https://kdp.amazon.com/en_US/help/topic/G200672390); A-021 in Shopify's digital-downloads help (https://help.shopify.com/en/manual/products/digital-service-product/digital-downloads); A-046 in the EU withdrawal-button rule (https://eur-lex.europa.eu/eli/dir/2023/2673/oj/eng). Write each finding, with its URL, into its checklist line. If A-019 is still unclear, the line says "disclose the text as AI-generated".

## Acceptance criteria
### AC-1: Checklist generated with a line per flagged quote, owner edits kept
- Given a build where every step is ok, whose approved episodes hold 3 items in their `approved/quotes.md`; and a quarter whose episodes hold none
- When the `checklist` step runs, and again after the owner ticks a line
- Then `books/<q>/release-checklist.md` has one unticked `- [ ]` line per plan line, each saying what to check and where; the licence-register, file-check and price-sheet lines carry this build's results. It also has 3 quote lines, each giving episode, `[hh:mm:ss]` and the quoted text, and saying "tick only once this quote is short or from a work out of copyright; otherwise shorten or cut it in the episode and re-approve it". The empty quarter gets one line, "no flagged quotes". A rebuild keeps the owner-edited checklist, and the report says it was kept
- Verify: `uv run pytest tests/test_release.py -k "checklist or quote_lines"`

### AC-2: approve-book refuses when anything is off
- Given any one of: an unticked line; a failed or stale step; a listing whose formats, page count or back text do not match the current build (the sha256 recorded by `wrap`); or a failing licence check
- When `podpipe approve-book 2027Q1` runs
- Then it exits non-zero, names the reason, and writes nothing
- Verify: `uv run pytest tests/test_release.py -k refuse`

### AC-3: Flagged quotes gate the release
- Given the 3-quote quarter with every other line ticked: first with one quote line unticked, then with a quote in the current build's `approved/quotes.md` that has no line in the kept checklist (A-084), then with all 3 ticked
- When `podpipe approve-book 2027Q1` runs each time
- Then the first two runs exit non-zero, name the episode, time and text of the open quote, and write nothing; the third succeeds (O-018)
- Verify: `uv run pytest tests/test_release.py -k quote_gate`

### AC-4: Release folders, made offline, nothing sent
- Given a fully ticked, consistent quarter, and a namespace with no network
- When `podpipe approve-book 2027Q1` runs in it, later runs again, and the code and configuration are scanned
- Then `release/shopify/` holds the EPUB, the A4 PDF, `cover-<q>.jpg` and `listing-shopify.md`. `release/kdp/` holds the EPUB, the interior, the wraparound cover, `cover-<q>.jpg` and `listing-kdp.md`. `release-checklist.md`, `price-sheet.md` and `manifest.json` (sha256 and source build per file) sit beside them. The second run first keeps the earlier release as `release-<date>/`; nothing is deleted. The scan finds no key, account, upload or send call
- Verify: `uv run pytest tests/test_release.py -k release`; an `unshare -rn` run; `grep -rniE "api[_-]?key|token|upload|smtp|requests\.post" config podpipe`

### AC-5: Version and changelog
- Given the finished product
- When the version is bumped
- Then `pyproject.toml` says `version = "1.0.0"`, `CHANGELOG.md` has a 1.0.0 entry naming the episode flow and the book flow, and the lockfile is consistent
- Verify: `grep -n "^version" pyproject.toml`, then `uv lock --check`

## Files
- `podpipe/release.py` — checklist text, quote lines and owner-edit check; approve-book checks (quote lines against the current build's quotes), copies, manifest, earlier-release snapshot.
- `podpipe/book.py` — registers `checklist` as the last step.
- `podpipe/cli.py` — `approve-book <q>` command.
- `pyproject.toml` — version 1.0.0.
- `CHANGELOG.md` — first entry.
- `tests/test_release.py` — the tests above.

## Behaviour
<!-- optional -->

## Asset specification
Shopify gets the EPUB, A4 PDF, product image and listing. KDP gets the EPUB, interior, wraparound cover, e-book cover and listing. The checklist and the price sheet sit beside them. Files are only copied, never moved or deleted. The store settings stay with the owner and are checklist lines: Shopify download setup, EU consent box, withdrawal button, tax settings and refund policy. KDP Select stays off (C-08).

## Out of scope
- Uploading, publishing or entering prices in any store (owner, R-006, A-020); building store settings (owner, per the checklist); judging whether a quote is short or out of copyright, and editing it (owner, through the episode and `approve`).

## Verification
1. `uv run pytest tests/test_release.py` — all pass.
2. Real sample, in this order: `podpipe book 2026Q4`, `podpipe listing 2026Q4`, `podpipe book 2026Q4`, `podpipe approve-book 2026Q4`. While lines are open, it refuses and names them; that output goes in the evidence. Once the owner has ticked every line, it runs again, and the release tree and `manifest.json` go in the evidence.
3. AC-4 offline run and scan output are in the evidence.
4. The real checklist's quote lines (or its "no flagged quotes" line) and the owner's ticks go in the evidence before the release.

## Rollback
<!-- optional -->
