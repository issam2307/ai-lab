---
id: WI-013
type: item
status: approved
version: 1.0
depends_on: [plan, WI-012]
last_updated: 2026-11-14
type_profile: digital-product
traces: [R-008, Q-10, Q-13]
kind: new
execution: todo
risk_flags: [external-party, irreversible]
files: [<data_root>/book/2027Q1/paperback/interior.pdf, <data_root>/book/2027Q1/paperback/front.jpg, <data_root>/book/2027Q1/paperback/cover.pdf, <data_root>/book/2027Q1/checklist.md]
size: M
hours: 2.5
---

# WI-013: Prepare the KDP paperback and pass KDP's previewer

## Goal
A KDP paperback draft for the first real book (`2027Q1`), never published, holds the 6×9" interior and a full wrap made in KDP Cover Creator with a quarter cover on the front. KDP's previewer shows no errors.

## Context
- [plan § Book formats and packaging per channel](../plan.md#book-formats-and-packaging-per-channel) — done only on `2027Q1` in 1–15 April 2027; no KDP draft is ever opened for `2026Q4`, because a KDP ISBN, once assigned, stays (O-016, A-059). The Reedsy print PDF is the interior; the wrap comes from KDP Cover Creator with a quarter cover as the front; the spine comes from KDP's calculator.
- [plan § Decisions](../plan.md#decisions) — D-12: Cover Creator needs images at ≥ 300 DPI, which a 3000 px cover gives on a 6×9" front (help URL in that row).
- [brief § Evidence](../brief.md#evidence) — KDP paperback setup: 0.125" bleed, and spine and cover width from KDP's calculator using the final page count and paper.
- [plan § Shared rules](../plan.md#shared-rules) — rows Book quarter folder (`paperback/`, test-quarter scope), Channel checklist, Owner-only actions.
- [assumptions](../assumptions.md#unverified-outside-facts) — before starting, verify: A-050 (Cover Creator builds the full wrap free and accepts a JPEG front), A-059 (the previewer runs only on a draft, which asks for an ISBN choice first), A-035 (ISBN options), A-020 (AI disclosure), A-022 and A-034 (freely available content). Trim size is 6×9" (A-044). The owner does every step in the KDP dashboard, and the ISBN choice needs the owner's explicit yes.

## Acceptance criteria
### AC-1: The front image is sharp enough
- Given the owner picks one approved `2027Q1` episode cover
- When it is saved as `book/2027Q1/paperback/front.jpg`
- Then at a 6×9" front it gives ≥ 300 DPI (3000 px over the 9" height is about 333 DPI)
- Verify: the pixel size and the DPI worked out in the evidence (format-validation)

### AC-2: The interior is accepted
- Given a new KDP paperback draft for `2027Q1` with trim 6×9" and the paper the owner chooses
- When the owner uploads `paperback/interior.pdf` (the WI-012 print PDF)
- Then KDP's previewer shows no errors and its page count matches the PDF
- Verify: the KDP previewer screenshot (manual-check)

### AC-3: The wrap is built for the exact page count
- Given the accepted interior
- When the owner builds the wrap in Cover Creator with `front.jpg`
- Then the spine width comes from KDP for that page count and paper, the previewer shows no cover errors, and the wrap PDF is saved as `paperback/cover.pdf`
- Verify: the previewer screenshot and the downloaded `cover.pdf` (manual-check)

### AC-4: Disclosure answers match the record
- Given `book/2027Q1/ai-content.md` from `pod book 2027Q1`
- When the owner fills in KDP's AI-content questions in the draft
- Then every answer matches `ai-content.md`, and the checklist lines "KDP previewer" and "AI disclosure" are ticked with their evidence
- Verify: read `<data_root>/book/2027Q1/checklist.md` against `ai-content.md` (qa-checklist)

### AC-5: Nothing is published, and no test-quarter draft exists
- Given the finished draft
- When the item ends
- Then the KDP Bookshelf shows the `2027Q1` paperback as Draft, Publish was never pressed, and no draft exists for `2026Q4`
- Verify: the Bookshelf screenshot (manual-check)

## Files
- `<data_root>/book/2027Q1/paperback/interior.pdf` — a copy of the Reedsy print PDF
- `…/paperback/front.jpg` — the chosen front image
- `…/paperback/cover.pdf` — the wrap from Cover Creator
- `<data_root>/book/2027Q1/checklist.md` — two lines ticked

## Behaviour
<!-- optional -->

## Asset specification
<!-- optional -->
- Format: the interior PDF at 6×9" trim, plus the full-wrap cover PDF from KDP. Bleed only if Reedsy's PDF has bleed images; follow what KDP's previewer asks for.
- Variant: one paperback for `2027Q1`. If the page count makes the price unworkable, two volumes per quarter (K-09) is the owner's call and needs a change.
- Licence constraints: the front is an AI-generated SDXL cover, disclosed as `ai-content.md` says.
- Checklist: previewer clean (interior and cover) · spine from KDP · disclosure answers match · still a draft · no `2026Q4` draft.

## Out of scope
- Any KDP draft for the test quarter `2026Q4` (O-016).
- Publishing, pricing and ordering proofs (the owner's, default no).
- The KDP eBook listing (the owner uploads the WI-012 EPUB at release; not enrolled in KDP Select, K-04). A custom wrap builder (brief Not now).

## Verification
1. The A-020, A-022, A-034, A-035, A-050 and A-059 rows show `verified` before starting.
2. AC-1 calculation; the previewer on the interior, then on the wrap.
3. `checklist.md` against `ai-content.md`; the Bookshelf shows the `2027Q1` Draft and no `2026Q4` draft.

## Rollback
<!-- optional -->
Delete the draft from the KDP Bookshelf, which takes minutes; nothing was published. The ISBN step cannot be undone: a free KDP ISBN, once assigned, probably cannot be removed (A-059, unverified). So the owner assigns one only with an explicit yes, after checking A-035, and only for `2027Q1`, the book that is sold. The local `paperback/` files can be deleted and made again from WI-012's exports.
