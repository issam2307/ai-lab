---
id: ADR-0007
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0007: Release 2 books with Pandoc and LuaLaTeX (PDF), Pandoc EPUB3, and a refusing gate check

## Context
Release 2 (R-014–R-017, R-019) is built only once C-06 and C-12 are met. C-06 requires KC-04 passed, the Q-009 extracts audit done, and the KDP Select / free-transcript choice made (Q-016, C-11, RISK-008). A-010 says no manual layout.
- **Interior PDF** (NFR-021): 5.5 × 8.5 in (C-14), embedded fonts of at least 7 pt, and a gutter that depends on the page count.
- **Wraparound cover** (NFR-022): the spine width comes from the page count. KDP's cover page asks for a single PDF, images at 300 DPI or more, CMYK recommended, text at least 0.125 in inside the trim, and spine text only from 79 pages (https://kdp.amazon.com/en_US/help/topic/G201953020).
- **EPUB and eBook cover** (NFR-023): 1600 × 2560 JPEG, RGB. NFR-035 asks for EPUB accessibility unless the RISK-015 reading 5 exempts the owner.
- **Metadata** (NFR-033): the same on both channels as in the file.
- **Fonts** (C-13): free for commercial use.

The tools chosen must already be installed (C-08, owner statement).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Pandoc → LuaLaTeX with a custom template (PDF); Pandoc EPUB3; the wraparound cover as a one-page LuaLaTeX document | One Markdown source feeds both formats. Exact page sizes. LuaLaTeX embeds OpenType fonts. Pandoc is GPL-2.0-or-later (https://github.com/jgm/pandoc) | LaTeX templates are hard to edit, so the owner tunes only `book.yaml` | Low |
| B. Pandoc → HTML → WeasyPrint (PDF) | CSS styling | Weaker print typography controls; the gutter rules need CSS paged-media work | Low |
| C. Typst | Fast, modern | Probably not installed (C-08) | Low |
| D. Manual layout (LibreOffice, Scribus) | Full control | Against A-010; the hours count against M-07 | High in owner hours |

## Decision
**Option A**, because a single Markdown source keeps PDF, EPUB and metadata identical by construction (NFR-033). The font is EB Garamond, under SIL OFL 1.1 (https://github.com/octaviopardo/EBGaramond12).

Owner decision Q-044, 2026-10-17: Option A accepted (Pandoc + LuaLaTeX, Pandoc EPUB3, EB Garamond OFL). Owner decision Q-046, 2026-10-17: paragraph timestamps are dropped from the book text. Owner decision Q-047, 2026-10-17: cream paper, so the spine is pages × 0.0025 in (NFR-022).

How the build works:
- **Gate check.** `pod book build` refuses to run unless `config/release2-gate.yaml` records:
  - C-06: the KC-04 count (at least 20) and its date, the Q-009 extracts-list path (NFR-029), the KDP Select choice, and the free-transcript decision (Q-016, C-11: weekly transcripts published free or kept unpublished, with its date);
  - C-12: the hour limit, margin and revenue target;
  - NFR-035: the RISK-015 reading 5 result (`exempt`, `not-exempt` or `open`) and, unless `exempt`, the path of the requirements list identified from Légifrance;
  - the paper colour, pre-filled `cream` (Q-047).
  The tool checks that the fields are present and consistent (for example KDP Select chosen while Shopify ebook sales are planned is refused, RISK-008); it does not judge them. NFR-034 is not in this file: it is checked before the waitlist opens, long before release 2 ([design#verification-strategy](../03-design/design.md#verification-strategy)).
- **Interior PDF.** The book is built twice: the first pass gives the page count, which picks the NFR-021 gutter band, then the book is rebuilt. If the band changes, the build repeats until it is stable. Episode timestamps are dropped from the book text because they are not wording (R-014); confirmed by the owner (Q-046).
- **Wording check (R-014).** After assembly, a word diff compares the book text (title page, colophon, contents and episode headings excluded) with the listed approved transcripts, timestamps removed; any difference fails the build.
- **EPUB accessibility (NFR-035).** Unless reading 5 is `exempt`, the EPUB carries `lang="fr"`, the navigation document Pandoc writes, alt text for every image, and accessibility metadata supplied through Pandoc's EPUB metadata file; it is then checked against the recorded requirements list.
- **Cover art.** One portrait master art is generated with the ADR-0006 workflow. It is cropped separately for the eBook cover (1600 × 2560, RGB JPEG) and for the print front (300 DPI). The title and author text is typeset by code, never by the image model.
- **Wraparound colour.** KDP's cover page says "Images should be in CMYK color to ensure your cover looks good in print" and "We don't recommend using multiple color spaces in a file" or embedded colour profiles (https://kdp.amazon.com/en_US/help/topic/G201953020, checked 2026-10-17); it states no refusal of RGB. The conversion route is Pillow's `Image.convert("CMYK")`, which "supports all possible conversions between "L", "RGB" and "CMYK"" (https://pillow.readthedocs.io/en/stable/reference/Image.html), saved without a profile and placed by LuaLaTeX, with the typeset text set in CMYK black so the file holds one colour space. Without Pillow (Q-051), the print art stays RGB, text included, and the KDP previewer is the check. Ghostscript, if `pod doctor` finds it, is not used: one route keeps the build simple.

## Consequences
- **Single source.** `book.yaml` — one file per volume at `config/books/<vol>.yaml`, so it is owner-tunable, under version control and in every backup (NFR-006, NFR-010) — (title, subtitle, volume, episodes, ISBN choice, prices, description, keywords, categories) is the only source for the title page, the colophon, the metadata and listing sheet, and the price sheet (NFR-024, NFR-026, NFR-033).
- **Colophon and copyright page.** The colophon prints the AI notice (NFR-018), the licence text (NFR-032), "impression à la demande" and "dépôt légal [mois année]" (NFR-025).
- **Margin check.** `pod book margin` computes M-08 from the page count and price, using the KDP print cost and royalty figures cited in the NFR, with their URLs in config.
- **Not yet verified:**
  - whether Pandoc writes EPUB accessibility metadata on its own, or only what the metadata file supplies (NFR-035);
  - whether EPUBCheck, `pdffonts` and a PDF page rasteriser (for preview images) are installed;
  - the TeX Live licence;
  - whether Pillow is installed for the CMYK conversion of the print art, and whether KDP accepts an RGB-only wraparound PDF without a warning (its cover page only recommends CMYK). Both are checked at the first book build; the KDP check is the previewer on the first upload.
  If the checking tools are missing, the KDP previewer is the only check (NFR-021, NFR-022, NFR-023).
- **Spine text.** The NFR-022 rule (no spine text at 79 pages or fewer) is one page stricter than KDP's minimum of 79, and the stricter rule is kept.
