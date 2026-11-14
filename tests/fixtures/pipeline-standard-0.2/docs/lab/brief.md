---
id: brief
type: brief
status: approved
version: 1.0
depends_on: []
last_updated: 2026-11-14
---

# Brief — History podcast pipeline

## Starting point
> I make a solo French-history podcast, about 4 episodes a month, 45–60 minutes each. I want a pipeline on my own PC that takes each finished episode's audio and produces a clean transcript, chapter markers and show notes, one cover illustration per episode in a consistent engraving style, and every quarter a printable PDF booklet and an EPUB of the transcripts that I sell on my Shopify store and on Amazon KDP. Everything should run locally on my GPU — I don't want to pay for any API.

Setup assumed: **new idea** (the repository holds only an empty commit, A-001); types **automation** (the per-episode pipeline is the core) and **digital-product** (the quarterly PDF and EPUB are sold files) (A-002).

## Evidence
| Source | What it says | Where |
|---|---|---|
| Owner's description | 4 episodes/month, 45–60 min, solo; outputs: transcript, chapters, show notes, 1 engraving-style cover per episode, quarterly PDF + EPUB sold on Shopify and Amazon KDP; local GPU only, no paid API | Starting point |
| Repository | Empty — one commit "empty project", no code or docs | `git log` |
| KDP content guidelines | KDP asks publishers to disclose AI-generated content (text, images, translations) when publishing or republishing; AI-assisted edits of own text need no disclosure | https://kdp.amazon.com/en_US/help/topic/G200672390 (read through press reports; full page not read — A-020) |
| KDP public-domain / freely available content | Amazon may refuse content already freely available on other sites; differentiated editions only | https://kdp.amazon.com/en_US/help/topic/G200672410 (search excerpt — A-022) |
| KDP Select terms | While enrolled, the ebook must be available in digital form only through KDP; print may be sold anywhere | Secondary sources (Reedsy, ScribeCount); official terms not read — A-021 |
| KDP eBook royalties | 70% option minus delivery cost (average $0.06/unit, varies by file size); 35% option without delivery cost | https://kdp.amazon.com/help/topic/G200644210 (search excerpt; price band not confirmed — A-023) |
| KDP paperback setup | Bleed 0.125"; interior PDF 0.25" taller and 0.125" wider than trim with bleed; spine and cover width from KDP's own calculator using final page count and paper | https://kdp.amazon.com/en_US/help/topic/G201834240 (search excerpt) |
| Shopify Digital Downloads app | Community posts report 5 GB per file and one attachment per product; no official page found | https://community.shopify.com/t/adding-large-file-sizes-to-digital-downloads/43495 — A-024 |
| EU VAT on digital goods | Zero threshold for cross-border B2C digital sales; OSS scheme; marketplaces may collect VAT themselves | Secondary sources (Stripe guide, EAS) — A-025 |
| Whisper (speech-to-text) | Code and weights released under MIT | https://replicate.com/openai/whisper/readme (mirror of the GitHub README) — A-026 |
| SDXL 1.0 (image model) | CreativeML Open RAIL++-M: commercial use allowed with use-based restrictions; licensor claims no rights in outputs | https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0 (search excerpt) — A-027 |
| Apple Podcasts transcripts | Apple auto-generates transcripts for French podcasts; creators can change the setting in Podcasts Connect | https://podcasters.apple.com/support/5316-transcripts-on-apple-podcasts (challenger) |
| Castmagic | Paid tool for transcripts, show notes, chapters: Hobby $239/yr (30 h), French supported | https://www.castmagic.io/pricing (challenger) |
| noScribe | Free, GPL-3.0, local Whisper-based transcription; French accuracy not confirmed | https://lwn.net/Articles/987315 (challenger, search excerpt) |
| Reedsy Studio | Free book formatting; exports EPUB 3 and print PDF; 4 trim sizes incl. 6×9" | https://reedsy.com/studio/format-a-book (challenger) |
| Kindle Create | Amazon's free desktop tool for ebook and paperback | https://kdp.amazon.com/help/topic/GHU4YEWXQGNLU94T (challenger, search excerpt) |
| Podcast-to-book precedent | "The Rest Is History" turned into a written adaptation; no direct competitor selling French-history podcast transcripts found | https://www.businesspost.ie/article/book-review-bringing-wildly-successful-the-rest-is-history-podcast-to-book-pays-off/ (challenger) |
| French fixed book price law | Publisher sets an ebook price all sellers must respect for buyers in France | https://www.culture.gouv.fr/fr/thematiques/livre-et-lecture/pour-les-professionnels-de-l-economie-du-livre/regulation/prix-du-livre (challenger, search excerpt; self-publishing not addressed — A-033) |
| FLUX.1 [dev] (image model) | Non-commercial licence; revenue-generating use needs a paid self-hosted licence from Black Forest Labs | https://bfl.ai/legal/non-commercial-license-terms, https://help.bfl.ai/articles/9272590838-self-serve-dev-license-overview-pricing — A-028 |

## Problem and value
A solo podcaster spends hours after each episode writing show notes, chapters and finding artwork, and has no written product to sell from 3+ hours of researched content a month. Doing it by hand for 4 episodes a month competes with research and recording time (A-004). A local pipeline turns each finished episode into publish-ready text and a cover in one run, at no per-episode cost, and turns each quarter's transcripts into two sellable books — a new revenue line from work already done.

## Goals
| ID | Goal (an outcome, not a feature) | Measured how | Target |
|---|---|---|---|
| G-01 | Post-production of an episode's written material takes little of the owner's time | Owner's hands-on minutes per episode, from dropping the audio to approving the outputs (timed on 3 episodes); book proofreading counted separately per quarter | ≤ 30 min per episode (A-005) for notes, chapters, cover and a skim of the transcript; ≤ 10 h per quarter for proofreading the book (A-032) — together ≤ 3 h a month of the owner's 6 h a week once built (C-04) |
| G-02 | Transcripts are good enough to sell after one proofreading pass | Word error rate on a reference set of 3 hand-corrected episode excerpts (A-006), before and after the owner's correction | Machine transcript ≤ 8% WER and proper names (people, places) ≥ 95% correct after the glossary pass; book text ≤ 2% errors left after the owner's proofreading (Q-14) |
| G-03 | Every episode looks like part of one series | Owner judges each cover against the style reference sheet | ≥ 4 of every 5 covers accepted with no more than 2 regenerations each |
| G-04 | The quarterly books sell | Paid copies across Shopify and KDP in the first 60 days after each quarter's release | ≥ 20 copies for the first quarter (A-007) |

## Who it is for
- **The owner (operator)** — runs the pipeline after each episode, reviews and approves every output before it goes anywhere.
- **Listeners and readers (buyers)** — want a printable / e-reader version of the episodes to read, annotate or gift; read on Kindle, other e-readers, or paper (A-008).

## First version
| ID | Requirement (what, not how) | Must / should | Goal |
|---|---|---|---|
| R-001 | One command takes a finished episode audio file (WAV/MP3/FLAC) and produces all per-episode outputs into a folder named after the episode | must | G-01 |
| R-002 | Produce a clean transcript in the podcast's language (A-009): punctuated, paragraphed, filler words removed, proper names corrected from an owner-maintained glossary | must | G-02 |
| R-003 | Produce chapter markers (timestamp + title), as a text list and in a format podcast hosts accept (A-010) | must | G-01 |
| R-004 | Produce show notes: a summary, the chapter list, and the people, places and dates named in the episode | must | G-01 |
| R-005 | Produce one cover illustration per episode in a fixed engraving style, at the size podcast directories require (A-011), from the episode's topic | must | G-03 |
| R-006 | Show all outputs of an episode for the owner's review; nothing is final until the owner approves it, and any single output can be regenerated alone | must | G-01, G-02 |
| R-007 | After the episode pipeline works (C-07): every quarter, export that quarter's approved transcripts and covers as one manuscript, one chapter per episode, in a format an existing free book-formatting tool imports (Reedsy Studio or Kindle Create, A-037) | must | G-04 |
| R-008 | From that manuscript, the owner makes in the free tool a printable PDF booklet for KDP paperback (interior + full-wrap cover), a PDF for Shopify download and an EPUB; the files pass the channel checks (Q-10, Q-11) | must | G-04 |
| R-009 | Produce the listing text for each quarterly book (title, subtitle, description, keywords) for the owner to paste into Shopify and KDP | should | G-04 |
| R-010 | Each book adds content not available free: a short introduction per episode and a list of sources; the owner writes or approves it | should | G-04 |

## Not now
- Publishing or uploading anything automatically (podcast host, Shopify, KDP) — the owner uploads by hand; KDP has no public publishing API (A-012) and automated publishing is a known pitfall.
- Editing or mastering the audio itself — the input is the finished episode.
- Translations into other languages — doubles review work; later if the books sell.
- Audiobook or video versions — different channels and rules.
- A web interface or multi-user use — one operator on one PC.
- A custom PDF / EPUB / cover-wrap builder — the first books are made in an existing free tool (R-008); build one only if the books sell (S-01, S-04) and the manual step takes too long.
- Processing the whole back catalogue in the first version — only as the reference set and the first quarter; a back-catalogue run can follow once quality is proven.

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Everything runs on the owner's PC and GPU; no paid API, no rented compute, no per-use cost | Owner's description |
| C-02 | Hardware: one NVIDIA RTX 5090 with 32 GB of video memory, 64 GB of system memory; Linux or Windows with WSL2 (A-013) | Owner's answer |
| C-03 | Volume: about 4 episodes a month, 45–60 min each; one book pair per quarter (~12 episodes, ~100–130k words) (A-014) | Owner's description |
| C-04 | Owner's time on this project: about 6 hours a week (A-015) — about 24 hours to build the episode pipeline within C-07's first deadline | Owner's answer |
| C-05 | Sales channels already chosen: the owner's Shopify store and Amazon KDP (paperback + Kindle eBook) | Owner's description |
| C-06 | Only models, fonts and libraries whose licences allow commercial use of the outputs and of the model itself in a revenue-earning activity (FLUX.1 [dev] excluded unless paid for — conflicts with C-01) | Evidence: model licences |
| C-07 | The episode pipeline (R-001–R-006) works on real episodes by 12 December 2026 (4 weeks); the quarterly book work (R-007–R-010) comes after it — first book pair covers the Q1 2027 episodes, ready by 15 April 2027 (A-016) | Owner's answer (deadline, order); assumption (book date) |

## Quality requirements
| ID | Requirement (measurable) | Goal or constraint | How it is checked |
|---|---|---|---|
| Q-01 | A 60-minute episode is fully processed (transcript, chapters, notes, cover) in ≤ 45 minutes of unattended run time on the C-02 GPU | C-02, G-01 | Timed run log on 3 episodes |
| Q-02 | Transcript quality measured on a reference set of 3 hand-corrected 10-minute excerpts that are never used to tune prompts or the glossary; WER ≤ 8% | G-02 | Evaluation script on the reference set |
| Q-03 | Chapter markers: 5–15 chapters per episode, each start within 15 s of a topic change the owner marks on the reference set | G-01 | Comparison on the reference set |
| Q-04 | Show notes contain no person, place or date that does not appear in the transcript | G-02 | Automatic cross-check of named entities against the transcript |
| Q-05 | Re-running an episode never overwrites approved outputs; it writes a new version, and a run interrupted halfway leaves no partial file marked complete | C-01 | Re-run test and a killed-run test |
| Q-06 | Repeatable runs: model versions, weights checksums, prompts, seeds and settings recorded per output; configs under version control | G-03 | Run record compared across two runs of the same episode |
| Q-07 | A failed stage stops the run with a plain error in a run report naming the episode, the stage and the cause; no silent empty outputs | G-01 | Failure-path test (corrupt audio, out-of-memory) |
| Q-08 | Every model, library, font and image source has a recorded licence allowing commercial resale of its outputs; recorded before it is used | C-06 | Licence register reviewed at each item |
| Q-09 | Covers: 3000×3000 px square (A-011), JPEG/PNG RGB, under the host's file-size limit; a fixed style reference and seed policy so covers stay consistent | G-03 | File check + owner review against the style sheet |
| Q-10 | KDP paperback files match KDP's file setup calculator for the chosen trim size, paper and exact page count (bleed 0.125", margins, spine width) and pass KDP's previewer with no errors | G-04 | KDP previewer report |
| Q-11 | EPUB passes EPUBCheck with 0 errors and displays correctly in Kindle Previewer; PDF opens in Acrobat Reader and prints at the chosen trim | G-04 | EPUBCheck + Kindle Previewer + manual check |
| Q-12 | Each output folder records which run and which audio file (by checksum) produced it; source audio, transcripts and approved outputs kept indefinitely, intermediate files deleted after approval (A-017) | C-01 | Folder audit |
| Q-14 | Book text quality: after the owner's proofreading pass, ≤ 2% word errors remain, measured on the reference excerpts run through the same correction process | G-02 | Evaluation script on the reference set after correction |
| Q-13 | Books disclose AI-generated content where KDP requires it (covers and any AI-generated text), and carry a buyer licence (personal use, no redistribution) and a refund policy consistent with each channel | G-04 | Listing checklist before each upload |

Checklist lines covered elsewhere or not relevant:
- Platform terms, AI disclosure → Q-13, K-03, K-04 (facts A-020–A-023 unverified, check before the book items).
- Rights to inputs → K-05 (style references), the audio is the owner's own work (A-018).
- Rate limits, quotas, retries with back-off, secrets and tokens — not relevant: no remote API, no keys (C-01); uploads are manual. Local out-of-memory failures → Q-07.
- Running cost per output — electricity only, no usage billing (C-01); no spending cap needed.
- Sales tax / VAT → K-07. Consumer law for digital goods → K-08. Fees and royalties → K-09.
- File delivery: Shopify download limits → A-024; KDP file rules → Q-10, Q-11.
- Fonts → Q-08 (only fonts under the SIL Open Font Licence or similar allowing embedding in sold books).

## Risks
| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| K-01 | A local text model that fits in 32 GB writes show notes and chapter titles in French that are not good enough, or the stages together run slower than Q-01 | low | high | Run stages one after another, unloading each model; test the hardest stage (text model on a 60-min French transcript) first |
| K-11 | The RTX 5090 (Blackwell) needs recent CUDA and PyTorch builds; older pinned versions of speech, text or image tools may not run on it (A-038) | medium | medium | Check GPU support of each chosen tool before Plan settles versions; the first item runs every model once on the card |
| K-12 | The 4-week deadline leaves about 24 hours of the owner's time for six requirements | medium | high | Build the transcript first, then chapters and notes, then the cover; anything unfinished by 12 December is reported, not rushed |
| K-02 | Transcripts mishear historical names and old French terms; cleaning by a text model changes the owner's words | high | high | Owner glossary applied after recognition; cleaning limited to punctuation, paragraphs and filler removal, checked by a diff against the raw transcript; reference set measures it |
| K-03 | KDP refuses the books as "freely available content": Apple Podcasts auto-generates free transcripts for French shows (A-031) | high | high | Chosen response: the owner turns off Apple's auto-transcripts for the show in Podcasts Connect and keeps full transcripts off the host page and website; R-010 adds content not available free. Read KDP's rule before the book items (A-022, A-034) |
| K-04 | Selling the EPUB on Shopify blocks KDP Select (exclusivity), or enrolling in Select makes the Shopify sale a breach | medium | medium | Do not enrol the eBook in KDP Select; sell the paperback on KDP and the eBook on both (A-021) |
| K-05 | Engraving style copies a living artist or copyrighted engravings | low | high | Style built only from public-domain engravings (pre-1900, e.g. museum open-access collections) with their source recorded |
| K-06 | AI-generated covers on paid books get flagged or put off buyers | low | medium | Disclose as KDP requires; owner approves every cover |
| K-07 | VAT on digital sales from Shopify to EU buyers is not collected correctly | medium | medium | Use Shopify's tax settings and OSS; KDP collects VAT on its own sales; check before the Shopify listing (A-025) |
| K-08 | EU right of withdrawal on digital downloads leads to refunds if consent is not captured | low | low | Checkout consent wording and refund policy; check before the Shopify listing (A-029) |
| K-09 | KDP print cost and royalties on a ~300-page book leave little margin | medium | medium | Price from KDP's royalty calculator once page count is known; consider two volumes per quarter if too long |
| K-10 | Few buyers pay for transcripts of a free podcast | medium | high | Stop-if S-01; add value (sources, maps, the covers) before giving up |

## Stop if
| ID | Stop if | Tests which assumption | Checked by (date) |
|---|---|---|---|
| S-01 | Fewer than 10 paid copies (Shopify + KDP together) in the 60 days after the first quarterly release | Listeners will pay for the written version (A-007) | 15 June 2027 |
| S-02 | On the reference set, the best local setup cannot reach 12% WER or the owner still spends > 60 min per episode fixing outputs | Local models on the owner's GPU are good enough for French history content (A-013) | 12 December 2026 (end of the episode pipeline) |
| S-04 | Fewer than 5 Shopify pre-orders for the Q1 2027 book, announced in the December and January episodes | Listeners will pay for the written version, tested before any book work (A-007, A-030) | 31 January 2027 |
| S-03 | After 20 generated covers, fewer than half pass the owner's style review | A consistent engraving style is reachable locally without paid tools | 28 February 2027 |
