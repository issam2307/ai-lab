---
id: brief
type: brief
status: approved
version: 1.0
depends_on: [discovery, challenge]
last_updated: 2026-10-17
---

# Brief — podcast-pipeline

## Problem and value
The owner makes a solo French-history podcast, about 4 episodes a month of 45–60 min (intake, Q-001). Turning each finished episode into a transcript, chapter markers, show notes and a cover takes about 3 h by hand, so about 12 h a month (Q-003). A pipeline on the owner's own PC and GPU (Q-002, Q-018) should cut that to a review within the review target per episode — 30 min unless reset under C-04 (Q-004, Q-030) without letting wrong historical facts through ("I want the history to be right", intake). A second, gated bet is a transcript book series sold on Shopify and Amazon KDP. It is built only if the free Volume 1 waitlist passes (KC-04, GATE-1 condition 3, Q-031).

## Goals
| ID | Goal (outcome, not feature) | Horizon |
|---|---|---|
| G-01 | The owner's hands-on review per episode (transcript, chapters, show notes) stays within the review target — 30 min unless reset under C-04 — instead of about 3 h. | Per-episode pipeline working within 4 weeks of build start (Q-006) |
| G-02 | No wrong or invented historical fact (name, date, place, event) reaches anything the owner publishes. | From the first published episode output |
| G-03 | Every episode has a cover that listeners recognise as part of one engraving-style series. | End of build week 3 (KC-03) |
| G-04 | The back catalogue and new episodes earn money as transcript books, if listeners show they want them. | After the Volume 1 demand test (KC-04) |

## Success metrics
| ID | Metric | Target | Measured how | Goal |
|---|---|---|---|---|
| M-01 | Median owner review time per episode (transcript, chapters, show notes) on 4 held-out back-catalogue episodes, after tuning | ≤ 30 min, or the target as reset with the owner if the C-04 proofread exceeds 30 min; KC-01 uses the same value (Q-030) | Owner times each review; median of the 4 recorded in the evidence file | G-01 |
| M-02 | Owner editing time on the show notes of 2 held-out episodes, after the last tuning attempt | ≤ 15 min within 3 tuning attempts (KC-02) | Tuning attempts use tuning episodes only; the owner times the edit on the 2 held-out episodes only after attempt 3 (or earlier if tuning stops) | G-01 |
| M-03 | Unsupported claims in generated show notes and chapter titles (any name, date, place or event not stated in the episode's transcript) | 0 per episode (show notes hold only what the episode says, Q-019) | Owner marks each unsupported claim on the 4 held-out episodes | G-02 |
| M-04 | Historical errors found in pipeline outputs after publication (not counting errors the owner said on air) | 0 per quarter | Owner keeps an errata log (own finds and listener reports), counted each quarter | G-02 |
| M-05 | Covers the owner rejects as "not part of the series", out of 6 back-catalogue covers made with one fixed setup | ≤ 1 of 6 (KC-03) | Owner judges the 6 side by side at end of build week 3 | G-03 |
| M-06 | Free Volume 1 waitlist sign-ups within 3 weeks of announcing it in 2 episodes | ≥ 20 (KC-04, Q-017, Q-031) | Shopify waitlist count | G-04 |
| M-07 | Owner hours for one full book run: reviewing re-processed episodes (Volume 1: about 12 reviews, ≥ 6 h), book check, KDP previewer, listings on 2 channels, and the one-off manual setup (store pages, waitlist, legal checks, BnF deposit — C-17) | Hour limit set by the owner after KC-04 passes, before the first book build (C-12, Q-023) | Owner times the Volume 1 run (challenge C1) | G-04 |
| M-08 | KDP paperback royalty minus print cost per copy | Minimum margin per copy set by the owner with the price (Q-014) after KC-04 passes, before the first book build (C-12, Q-023) | Computed from the laid-out page count and KDP's pricing before listing (challenge B5) | G-04 |
| M-09 | Names, dates and numbers wrong in the transcript the owner receives for review, per 1,000 words, on the 4 held-out episodes | Set by the owner after the first 2 held-out episodes, before KC-01's check date (C-15, Q-033) | Counted automatically: word diff of the received transcript vs the owner's corrected one, keeping only changed tokens that are proper names (capitalised or in the names list), dates or numbers; filler, punctuation and paragraph changes ignored | G-02 |
| M-10 | Net revenue per book per quarter, excluding VAT: KDP royalties plus Shopify sales net of VAT, minus channel fees | Set by the owner with M-07 and M-08 after KC-04 passes, before the first book build (C-12) | KDP royalty report and Shopify payouts, summed each quarter | G-04 |

## Users and actors
- **Owner** (solo podcaster, sole operator) — runs the pipeline on their PC, reviews and approves every text output, picks covers, uploads everything by hand.
- **Listeners** — see the cover, chapters and show notes in their podcast app; may join the Volume 1 waitlist.
- **Book buyers** — buy the PDF/EPUB on Shopify, or the Kindle eBook and 5.5 × 8.5 in paperback on Amazon KDP.
- **Podcast host and podcast apps** — receive the MP3 with embedded ID3 chapters, the cover and the show notes the owner pastes in. Host not yet named (Q-032).
- **Shopify and Amazon KDP** — sales channels with their own file, content and listing rules.

## Requirements
| ID | Requirement | Priority (must/should/could) | Goal |
|---|---|---|---|
| R-001 | From one finished episode audio file, produce a French transcript with a timestamp at the start of each paragraph. | must | G-01 |
| R-002 | The transcript is "clean": words from the owner's filler list removed, the owner's wording otherwise kept, punctuated, split into paragraphs (Q-020, NFR-031). | must | G-01 |
| R-003 | The transcript flags, for the owner to check first, every word recognised below a confidence threshold fixed at design, every proper name not in the names list (R-004), and — on purpose — every date and number. | should | G-01, G-02 |
| R-004 | The owner keeps a list of proper names and terms (people, places, events). It steers recognition, and a spelling fix from the list is the only word replacement allowed in the clean transcript, each one logged in the run record (NFR-031). | should | G-01, G-02 |
| R-005 | Produce chapter markers for the episode: a title and a start time for each chapter, from the episode's content. | must | G-01 |
| R-006 | Write the approved chapters into the episode MP3 as embedded ID3 chapters (Q-011). | must | G-01 |
| R-007 | Produce a plain-text chapter list with timestamps that the owner pastes into the podcast host (Q-011). | must | G-01 |
| R-008 | Produce French show notes for the episode containing only what the episode says — a summary, the key people, dates and places, and the chapter list — with no outside facts (Q-019). Dropped if KC-01 or KC-02 fires (Q-030). | must | G-01, G-02 |
| R-018 | The show notes end with a sources section taken from the episode's row in the owner's hand-kept `episodes.csv` (columns: number, title, date, sources list — Q-024), copied as written, not generated (Q-019). Dropped with the show notes (R-008). | must | G-02 |
| R-009 | The owner reviews and edits transcript, chapters and show notes, then approves them; only approved versions count as final and feed the ID3 chapters and the books. | must | G-02 |
| R-010 | Produce one cover illustration per episode in the series' engraving style, from the episode's subject, in the format of NFR-014; any host-specific need is checked at first publish (Q-032). Dropped only if KC-03 fires; style references per C-13. | must | G-03 |
| R-011 | Offer 4 cover candidates per run and let the owner pick one or ask for 4 more. | should | G-03 |
| R-012 | Run all per-episode outputs for one episode with one command, and re-run any single output without redoing the others. | should | G-01 |
| R-013 | Process a list of back-catalogue episodes in one batch run. Release 1: only the tuning and held-out evaluation episodes. After KC-04 passes: the Volume 1 episodes, then the rest of the 38, each processed once (Q-021, Q-031). | should | G-01, G-04 |
| R-014 | Assemble a book's text from a given list of approved transcripts (Volume 1: about 12 back-catalogue episodes; then one book per quarter), wording kept, no rewriting (Q-013), with a title page, a colophon and a table of contents by episode. | should | G-04 |
| R-015 | Produce a print-ready PDF interior for the KDP paperback at 5.5 × 8.5 in trim (C-14); the same file is the PDF sold on Shopify (A-016). | should | G-04 |
| R-016 | Produce the paperback's wraparound cover, with the spine width computed from the page count. | should | G-04 |
| R-017 | Produce an EPUB of the book, for the Kindle eBook and for Shopify. | should | G-04 |
| R-019 | Produce the book's eBook front cover in the series style (portrait, a different shape from the square episode covers — NFR-023). | should | G-04 |

## Scope
- **Release 1 — per-episode pipeline:** R-001 to R-013 and R-018. Target: working within 4 weeks of build start (C-03). Cover work (R-010, R-011) starts once the replacement references are recorded (C-05, C-13). Back catalogue: tuning and held-out evaluation episodes only (R-013).
- **Release 2 — books (gated, priority should):** R-014 to R-017 and R-019 are planned in this delivery but built only when C-06 is met (Q-022). The first book is Volume 1: about 12 back-catalogue episodes, processed by the pipeline after KC-04 passes (C-16); then one book per quarter.

## Non-goals
- Editing the audio — the input is the finished episode (intake).
- Uploading or publishing anything to Shopify, KDP or the podcast host — the owner does it by hand (intake, C-10).
- Hosted or paid tools (Ausha, Castmagic, Podsqueeze) or any paid API or cloud service, including as a fallback — rejected at discovery (challenge C5, Q-018).
- Rewriting or editing the transcript's wording for the books (Q-013).
- Publishing the weekly transcripts free online — decided after the Volume 1 test (Q-016, C-11).
- Setting up the Volume 1 waitlist page or announcing it, and setting up the store's book pages — owner's manual work, not pipeline work (challenge A1, C-17).
- Paid pre-orders — the demand test is a free waitlist; no money is taken before KC-04 (Q-031).
- Tracking downloads or audience analytics (Q-005).
- Several speakers, guests or translation — solo French show (intake, Q-001).
- Installing or downloading tools and models — everything is already installed (A-005, C-08).

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Hard rule: no paid API, no cloud, everything runs locally on the owner's PC. An output that fails is dropped or cut back, never outsourced. | Q-018, challenge C5 |
| C-02 | Hardware: one RTX 5090 with 32 GB VRAM, 64 GB RAM. | Q-002 |
| C-03 | Owner time: about 6 h a week; per-episode pipeline working within 4 weeks of build start. If week 1 spends over 8 h on setup and the first transcript, the scope is re-planned. | Q-006, challenge A5 |
| C-04 | Before any build, the owner times one careful manual proofread of an existing back-catalogue transcript. Over 30 min → the review target (M-01, and KC-01 with it) is reset with the owner. | GATE-1 condition 1, A-015, Q-030 |
| C-05 | No cover work until the BnF reuse reply for commercial covers is recorded, or the reference engravings are replaced. | GATE-1 condition 2, A-012 |
| C-06 | No book PDF, EPUB or paperback build until KC-04 passes, the Q-009 extracts audit is done and the KDP Select / free-transcript choice is made. | GATE-1 condition 3, Q-016 |
| C-07 | Kill criteria KC-01 to KC-04 are binding on their check dates, with KC-01 as superseded below. | GATE-1 condition 4, Q-030 |
| C-08 | Tools and models: only those already installed on the owner's PC; none is downloaded or installed. Each tool's version and each model's hash is recorded at first run. (Reference images and fonts are data, governed by C-13.) | A-005 (owner statement) |
| C-09 | Input: finished French episode audio, about 4 a month, 45–60 min each; 38 back-catalogue episodes exist. | intake, Q-001, Q-007 |
| C-10 | Publishing to Shopify, KDP and the podcast host stays manual. | intake |
| C-11 | Weekly transcripts stay unpublished until after the Volume 1 demand test. | Q-016 |
| C-12 | The book hour limit (M-07), the minimum paperback margin per copy (M-08) and the net revenue target (M-10) are set by the owner after KC-04 passes and before the first book build; no book build starts without them. | Q-023, definition-audit-1 #10 |
| C-13 | No fees: the project pays for no licence, reference image, font, model or other asset. Cover style references are replaced now by engravings whose source allows free commercial reuse, with each source, its terms and the date recorded; the 12 Gallica/BnF engravings are not used. This meets C-05 by its "references replaced" route. | Q-027 |
| C-14 | Paperback trim is 5.5 × 8.5 in (13.97 × 21.59 cm), the KDP-supported size closest to A5; the Shopify PDF uses the same interior. | Q-026 |
| C-15 | The M-09 target is set by the owner after the first 2 held-out episodes are measured, and before KC-01's check date. | Q-033 |
| C-16 | Volume 1 is about 12 back-catalogue episodes in one book, built by the pipeline after KC-04 passes. The demand test is a free waitlist; no money is taken before KC-04. | Q-031 |
| C-17 | Before the first Shopify book sale, the owner sets up by hand: the product pages with the buyer licence text (NFR-032), the withdrawal-right consent (NFR-027, RISK-022), the VAT setting (RISK-017). Before the first book listing, the owner checks each legal reading of RISK-015 against its official source and records the result; free advice (e.g. a chamber of commerce) is used for any still unclear — no fee (C-13). A reading left open keeps its cautious default. These hours count in M-07. | definition-audit-1 #9, definition-audit-2 #4–#5, Q-035 |

Supersedes: [discovery Q-008](../01-discovery/discovery.md#interview-log) — "the A5 booklet must be print-ready for a KDP paperback" becomes a 5.5 × 8.5 in paperback and Shopify PDF, because KDP offers A5 only on Amazon Japan (https://kdp.amazon.com/help/topic/G201857950) (Q-026, 2026-10-17). To be confirmed in the owner's GATE-2 answer.

Supersedes: [challenge KC-01](../01-discovery/challenge.md#kill-criteria) — the threshold is the review target as reset under C-04 (30 min unless reset), and when KC-01 fires only the show notes are cut; transcript and chapters stay, and covers are judged by KC-03 alone (Q-030, 2026-10-17). To be confirmed in the owner's GATE-2 answer.

Supersedes: [challenge alternatives](../01-discovery/challenge.md#alternatives-considered) — the adopted "back-catalogue Volume 1 laid out by hand and sold on pre-order" becomes a free waitlist for Volume 1, and a Volume 1 built by the pipeline after KC-04 passes (C-16); KC-04's threshold is unchanged (Q-031; confirmed by the owner in Q-035, 2026-10-17). To be confirmed in the owner's GATE-2 answer.

## Assumptions carried
| ID | Assumption | If false |
|---|---|---|
| A-001 | Local transcription of French history narration is good enough for a review within the review target (30 min unless reset under C-04). | KC-01 → show notes cut (Q-030). |
| A-002, A-011 | A local LLM writes show notes without invented facts, editable in ≤15 min. | KC-02 → show notes dropped (R-008). |
| A-003 | Listeners want the book (waitlist as the signal). | KC-04 → release 2 not built. |
| A-006 | One fixed setup keeps a recognisable engraving style. | KC-03 → covers dropped (R-010, R-011). |
| A-007 | ~24 owner-hours build the per-episode pipeline. | C-03 → scope re-planned after week 1. |
| A-009 | Read extracts in episodes raise no rights problem for a sold book. | Q-009 audit fails → extracts removed or release 2 blocked (C-06). |
| A-010 | A print-ready 5.5 × 8.5 in interior and cover can be made for each book without manual layout. | Manual layout cost counts against M-07. |
| A-012 | The Gallica/BnF engravings may be used for commercial covers. | Settled at definition: the BnF requires a fee, so the references are replaced (C-13). |
| A-018 | Free-for-commercial-use engravings can be found that give the series style, within the week-1 time budget (C-03). | Sourcing hours count against C-03; KC-03 judges the style. |
| A-013 | Quarterly books built from weekly episodes the owner already approved need no new review pass (Volume 1's re-processed episodes do get a full review, counted in M-07). | Extra review time counts against M-07. |
| A-015 | A careful proofread of one transcript plus show notes fits in 30 min. | C-04 → review target reset. |
| A-016 | The PDF sold on Shopify is the same 5.5 × 8.5 in interior as the KDP paperback (confirmed by the owner, Q-026, C-14). | A separate Shopify PDF layout is added to release 2. |
| A-017 | Episode audio arrives as MP3, since chapters are embedded as ID3 (inferred from Q-011); checked at first run. | A conversion step or another chapter format is needed. |

## Open questions
<!-- optional -->
| ID | Question | Blocks | Owner |
|---|---|---|---|
| Q-009 | Do episodes read extracts from works still under copyright, and how long are they? | Release 2 (C-06) | owner |
| Q-005 | How many downloads does an episode get? | Nothing in release 1; sizes demand | owner |
| Q-014 | List price of the Kindle eBook and the paperback? | M-08 | owner |
| Q-015 | Has the Shopify store sold anything to listeners? | Nothing; evidence for A-003 | owner |
| Q-024 | What is the path of `episodes.csv`, and how are several sources separated inside the sources cell? Owner checks at first run. | The R-018 work item only (it reads the real file first) | owner |
| Q-032 | Which podcast host does the owner upload to? Owner gives it at first run. | The first-publish checks of NFR-014, NFR-015 and RISK-018 only | owner |

**Answered at definition** (rounds: brief Q-019–Q-023 · NFR Q-024–Q-028 · risks Q-029 · audit Q-030–Q-034):
| Q | Question | Answer | Date |
|---|---|---|---|
| Q-019 | What should the show notes contain? | Only what the episode says, plus the sources list from `episodes.csv` for the sources section; no outside facts. | 2026-10-17 |
| Q-020 | What goes into the weekly "clean" transcript? | Fillers removed, the owner's wording kept, punctuated paragraphs with timestamps. | 2026-10-17 |
| Q-021 | Which back-catalogue episodes go through the pipeline, and when? | Only the tuning and held-out evaluation episodes now; the rest of the 38 once Volume 1 passes KC-04 (processed once, later). | 2026-10-17 |
| Q-022 | Priority of the quarterly books? | Should — planned in this delivery, built only once C-06 is met. | 2026-10-17 |
| Q-023 | When are the quarterly hour limit and paperback margin set? | After KC-04 passes, before the first quarterly build. | 2026-10-17 |
| Q-024 | Where is `episodes.csv` and what are its columns? | Hand-kept file on the owner's PC; columns number, title, date, sources list, in that order. Path and in-cell separator unknown — open, checked at first run. | 2026-10-17 |
| Q-025 | Run-time target per 60-min episode? | Up to 1 hour. | 2026-10-17 |
| Q-026 | Paperback trim size (A5 is Japan-only on KDP)? | Supersede — 5.5 × 8.5 in for the paperback and the Shopify PDF ("it keeps the A5 look and nothing else is weakened"). | 2026-10-17 |
| Q-027 | Cover style references, given the BnF fee? | Replace them now with engravings whose source allows free commercial reuse, recording source, terms and date. "No fee: I pay for nothing." | 2026-10-17 |
| Q-028 | Are the PC's files backed up today? | "I don't know" — superseded by the Q-029 decision, so nothing waits on it. | 2026-10-17 |
| Q-029 | How should approved outputs be protected? | Copy approved outputs, names list and run records to a second local drive, named at first run. | 2026-10-17 |
| — | Risk acceptances | Accept RISK-012 only. RISK-015 not accepted: the three legal readings are checked before the first book is listed. "I pay for nothing" (C-13) also covers fonts and models. | 2026-10-17 |
| Q-030 | KC-01 if the C-04 proofread resets the review target? | Supersede — KC-01's threshold follows the reset target; when it fires only the show notes are cut; covers judged by KC-03 alone. "The reset was already GATE-1 condition 1, so no requirement is weakened." | 2026-10-17 |
| Q-031 | What is Volume 1, and what does the demand test take? | About 12 back-catalogue episodes, built after KC-04 passes; the test is a free waitlist. | 2026-10-17 |
| Q-032 | Which podcast host? | Not named — open, given at first run. | 2026-10-17 |
| Q-033 | How is transcript accuracy measured before publishing? | Add M-09, counted automatically on the 4 held-out episodes; owner sets the target after the first 2 held-out episodes. | 2026-10-17 |
| Q-034 | Apply the remaining audit fixes? | Apply all of them. | 2026-10-17 |
| Q-035 | Remaining definition-audit-2 findings? | Fix now — apply all, then open GATE-2; confirms the Supersedes line for the challenge's Volume 1 (free waitlist, pipeline-built book). | 2026-10-17 |
