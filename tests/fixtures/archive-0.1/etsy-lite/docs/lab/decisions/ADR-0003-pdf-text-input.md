---
id: ADR-0003
type: adr
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-10-17
---

# ADR-0003: PDF input — pypdf text extraction with a page-boundary cap

## Context
- **What forces the decision:**
  - R-002 makes the product PDF an input: in the baseline it cut description edits from 6 to 2.
  - RISK-006: long planner PDFs inflate tokens, so the brief's response is to send extracted text only, with a cap.
  - RISK-007: the extracted text may be thinner than the whole PDF.
  - The non-goal "no image or vision input", and C-04.
- **What eases it:** all product PDFs are text-based Canva exports (Q-019), so extraction is possible without OCR.
- **What is open:** the cap must be set from the largest pilot PDF, which is not measurable yet (A-010).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. `pypdf`, page by page; stop at the page where the text would pass `pdf_char_cap` (provisional 60,000 chars ≈ 24K tokens) | Licence BSD-3-Clause; pure Python with no required dependencies; Python ≥ 3.9 ([PyPI](https://pypi.org/project/pypdf/), 6.21.0, 2026-10-16) | Layout is lost; the text order from Canva exports is unknown until the pilot (RISK-007) | ≈ 1.5 h. One function, reversible |
| B. `PyMuPDF` | Rich text and layout API | Licence "GNU AFFERO GPL 3.0 or Artifex Commercial License" ([PyPI](https://pypi.org/project/PyMuPDF/)): no obligation for private local use, but an obligation if the tool is ever shared; a heavier dependency | ≈ 1.5 h. Swappable with A |
| C. Send the PDF natively as a `document` block | The model sees the layout, closest to the chat-project gain | Each page is also sent as an image, which breaks the non-goal (no vision input). 1,500–3,000 text tokens per page plus image tokens ([PDF support](https://platform.claude.com/docs/en/build-with-claude/pdf-support)): a 100-page planner is ≥ 150K input tokens, ≈ $0.60+ per draft on Opus 5.5 before images | Needs a change request (non-goal, RISK-006 response) |

## Decision
**A.** It matches the brief's RISK-006 response, carries no licence obligation, and is the smallest dependency.

Cap rule (A-010): in the first work item, measure the characters extracted from each pilot PDF. Set `pdf_char_cap` to the largest value rounded up to the next 10,000, as long as the measured cost per draft × 20 stays under the €15 guard. Otherwise keep 60,000 and accept truncation. Truncation is printed and recorded in the draft's FLAGS block. Multiple PDFs are read in name order and count against one cap.

## Consequences
- **RISK-007 is measured in the pilot:** characters extracted and description edits per folder (M-04). If M-04 > 2, re-baseline through a change request, as the brief says.
- **PDF numbers are facts for R-013 (Q-025).** Every number in the text actually sent (after the cap) passes the Checker, and so does the page count read from the file, unless it contradicts notes.txt: when notes.txt states a page count or size, notes.txt wins. Numbers past the truncation point are not facts, because the model never saw them. See the design's [Checker](../03-design/design.md#checker).
- **Moving to B** is a one-function change. **Moving to C** requires a change request.
