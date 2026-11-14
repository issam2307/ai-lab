---
id: brief
type: brief
status: approved
version: 1.0
depends_on: []
last_updated: 2026-11-14
---

# Brief — Podcast pipeline

## Starting point
<!-- The owner's description, verbatim, then the type(s) and stage /lab assumed and why. -->
> I make a solo French-history podcast, about 4 episodes a month, 45–60 minutes each. I want a pipeline on my own PC that takes each finished episode's audio and produces a clean transcript, chapter markers and show notes, one cover illustration per episode in a consistent engraving style, and every quarter a printable PDF booklet and an EPUB of the transcripts that I sell on my Shopify store and on Amazon KDP. Everything should run locally on my GPU — I don't want to pay for any API.

Types assumed: **automation** (primary — a local pipeline of ordered stages from episode audio to transcript, chapters, show notes and cover) and **digital-product** (secondary — the quarterly PDF and EPUB sold on Shopify and Amazon KDP) (A-002). Stage: **new idea** — the repository holds only an empty first commit (A-001).

## Evidence
<!-- One row per source the brief draws on. Sources today: the description, the repository, the code survey (ongoing project), lookups on official pages, owner answers. Extension point: new evidence sources (for example user research) add rows here and nothing else changes. -->
| Source | What it says | Where |
|---|---|---|
| Owner's description | Solo French-history podcast, ~4 episodes/month, 45–60 min; outputs: clean transcript, chapters, show notes, engraving-style cover per episode; quarterly PDF + EPUB sold on Shopify and KDP; local GPU only, no paid API. | Starting point above |
| Owner's answers (Shape) | Own voice only, solo, no guests; an `episodes.csv` kept by hand; 12 19th-century engravings downloaded from Gallica (the French National Library's online collection) for the cover style, believed public domain, reuse terms not checked; does not know whether episodes quote other works. PC: RTX 5090 with 32 GB video memory; ~6 h a week; episode pipeline working within 4 weeks, the book after. Tax residence and VAT status: "I don't know". | Owner's reply, 2026-11-14 |
| Gallica conditions of use | Non-commercial reuse is free with the credit "Source gallica.bnf.fr / Bibliothèque nationale de France". Commercial reuse — including resale as finished products or any reuse that directly earns money — is paid and needs a licence. Use for artificial intelligence: contact the BnF's digital services. | https://gallica.bnf.fr/accueil/fr/html/conditions-dutilisation-de-gallica |
| Repository and environment | Empty: one commit "empty project", no files outside `.git/`. The project lives on a Windows PC running Linux through WSL2. | `git log` · session environment |
| KDP content guidelines / IP FAQ | AI-generated text, images or translations must be disclosed (AI-assisted need not be); publisher stays responsible for IP. Copyrighted content freely available on the web is refused unless the copyright owner provides it; KDP may ask for proof of rights, e.g. ownership of the website. | https://kdp.amazon.com/en_US/help/topic/G200672390 · https://kdp.amazon.com/en_US/help/topic/G200672400 |
| KDP royalties | E-book 70% option: 70% of list price excl. VAT minus delivery (US $0.15/MB on Amazon.com), band $2.99–$12.99 on Amazon.com from 2026-07-07; 35% option: no delivery cost. Paperback: up to 60% minus printing cost (fixed + pages × per-page, by trim, ink, marketplace). | https://kdp.amazon.com/en_US/help/topic/G200644210 · https://kdp.amazon.com/en_US/help/topic/G200634560 · https://kdp.amazon.com/en_US/help/topic/G201834340 |
| KDP paperback files | Bleed 0.125" on outside edges; interior with bleed must be PDF; gutter margin grows with page count; images ≥ 300 DPI; cover size from KDP's cover calculator (spine from page count); spine text needs ≥ 79 pages. | https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6 · https://kdp.amazon.com/cover-calculator · https://kdp.amazon.com/en_US/help/topic/G201857950 |
| KDP eBook files and VAT | EPUB 2 and 3 accepted; dc:title and dc:language required; Kindle Previewer errors block publication; text must be real text, images need alt text. EU list prices include VAT, which Amazon applies by buyer location. | https://kdp.amazon.com/en_US/help/topic/GPNJPYK298J8TRRV · https://kdp.amazon.com/en_US/help/topic/G201645450 |
| Shopify Digital Products app and pricing | Up to 50 files / 5 GB per variant; access limit per variant (default unlimited); share links do not expire. Basic plan US $29/month (yearly); online card rate 2.9% + 30¢ on Basic; no extra transaction fee with Shopify Payments only. | https://help.shopify.com/en/manual/products/digital-service-product/digital-downloads · https://www.shopify.com/pricing |
| Shopify tax on digital products | EU buyers pay VAT at their own country's rate; the seller collects it (OSS / non-Union OSS registration); EU sellers under €10,000 cross-border sales a year charge their home rate. | https://help.shopify.com/en/manual/taxes/tax-on-digital-products · https://help.shopify.com/en/manual/taxes/eu/eu-tax-reference |
| EU Consumer Rights Directive | The 14-day withdrawal right for paid downloads ends only once download starts with the buyer's prior express consent and acknowledgment (a positive act, e.g. an unticked box they tick). | https://eur-lex.europa.eu/eli/dir/2011/83/oj/eng (Art. 16(m)) · https://commission.europa.eu/system/files/2019-07/crd_guidance_en_0_updated_0.pdf |
| Whisper (speech-to-text model) | Code and model weights under the MIT licence. | https://github.com/openai/whisper |
| FLUX.1 image models | [schnell]: Apache 2.0, commercial use allowed, download gated behind accepting conditions. [dev]: model licensed for non-commercial use only; output terms disputed between licence versions. | https://huggingface.co/black-forest-labs/FLUX.1-schnell · https://huggingface.co/black-forest-labs/FLUX.1-dev/blob/main/LICENSE.md |
| SDXL 1.0 and Qwen2.5 | SDXL: CreativeML Open RAIL++-M (use restrictions), card also says "research purposes" — conflicting. Qwen2.5 text models: 14B Instruct and smaller Apache 2.0; 72B own licence. | https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0 · https://huggingface.co/Qwen/Qwen2.5-14B-Instruct/blob/main/LICENSE |
| KDP Select (challenge) | An enrolled e-book must be available exclusively through KDP; it cannot be distributed digitally anywhere else, including your website. Print is unaffected. | https://kdp.amazon.com/en_US/select |
| Apple Podcasts (challenge) | Apple has transcribed all previously published episodes in 13 languages, including English and French; creators may supply their own transcript. | https://podcasters.apple.com/5502-news-transcribe-100-million-episodes |
| Existing tools (challenge) | A paid service for transcripts, chapters and show notes costs from $19/month for 30 hours (yearly). Free layout tools: Reedsy Studio exports EPUB 3 and print-ready PDF incl. 6×9 in; Kindle Create (Amazon) prepares e-book and paperback. | https://www.castmagic.io/pricing · https://reedsy.com/studio/format-a-book · https://kdp.amazon.com/en_US/help/topic/GUGQ4WDZ92F733GC |

## Problem and value
<!-- Two to four sentences: who has the problem, what it costs them today, why now, what changes for them. -->
A solo history podcaster spends hours after each finished episode on the same chores: writing up a transcript, marking chapters, drafting show notes and making a cover, about 48 times a year. The transcripts are also a second product: gathered every quarter into a book (printable PDF and e-book) they can sell on their own store and on Amazon. A pipeline on their own PC turns each finished episode into ready-to-review outputs and each quarter into sellable book files, with no fees per episode and no data leaving the machine.

## Goals
| ID | Goal (an outcome, not a feature) | Measured how | Target |
|---|---|---|---|
| G-01 | Post-production of an episode takes little of the owner's time | Owner's hands-on minutes per episode (review and fixes of transcript, chapters, show notes, cover), logged for the first 4 episodes | ≤ 30 min per episode (A-010) |
| G-02 | Each quarter's book is ready to sell with little effort | Upload result on each channel and owner's hands-on time from quarter end to files ready | Accepted by Shopify and KDP on first upload; ≤ 2 h owner time (A-010) |
| G-03 | The show has a recognisable visual identity | Owner keeps the cover for ≥ 4 of 5 consecutive episodes, and judges them the same style as the reference covers | ≥ 4 of 5, at most 4 generations each |

## Who it is for
- The owner (solo producer) — needs the chores done from one finished audio file, outputs to review, nothing published without them.
- Listeners — need accurate show notes and chapters to navigate a 45–60 min episode. Book buyers (Shopify and Amazon) — need a well-set, readable book of the quarter's episodes in print or on an e-reader, with correct names and dates.

## First version
| ID | Requirement (what, not how) | Must / should | Goal |
|---|---|---|---|
| R-001 | From one finished episode audio file plus its number and title, produce a clean transcript: punctuated, in paragraphs, filler words, false starts and repeats removed, meaning unchanged (A-013). | must | G-01 |
| R-002 | Apply an owner-kept list of names, places and terms so recurring historical names are spelled the same way in every output. | must | G-01 |
| R-003 | Produce chapter markers (start time and title) for the episode, as a list for the show notes and as a chapter file a podcast host or player can read (A-016). | must | G-01 |
| R-004 | Produce a show-notes draft from the transcript only: summary, chapter list, people, places and dates mentioned, sources the owner names. | must | G-01 |
| R-005 | Produce one cover illustration per episode, in the show's engraving style, from the episode's subject, at podcast episode-art size. | must | G-03 |
| R-006 | Nothing leaves the pipeline as final until the owner marks it approved; the pipeline never publishes, uploads or sends anything. | must | G-01 |
| R-007 | Each episode can be processed unattended (for example overnight) by putting its audio in an input folder; a stage can be re-run alone after a fix. | should | G-01 |
| R-008 | Each quarter, compile the quarter's approved transcripts into a print-ready PDF, with title page, contents, licence page and one section per episode. | must | G-02 |
| R-009 | Each quarter, produce an EPUB of the same content that passes KDP's own file check and opens in common e-reader apps. | must | G-02 |
| R-010 | Each quarter, produce the book's front cover in the same engraving style (e-book cover and Shopify product image). | must | G-02, G-03 |
| R-011 | Each quarter, produce a KDP paperback interior and wraparound cover that meet KDP's size, bleed and margin rules (A-008). | should | G-02 |
| R-012 | Each quarter, draft the listing text (title, description, keywords) for Shopify and KDP from the approved show notes. | should | G-02 |

## Not now
- Uploading to Shopify, KDP or the podcast host — publishing stays a manual, human step (R-006); KDP upload is manual anyway (A-020).
- Editing or cleaning the audio itself — the description says the episode is finished. Translations, audiograms, video clips, social posts, newsletters, hardcover, large-print or audiobook editions — not asked for; revisit after the first quarterly book sells.
- Training a custom style model for the covers — try a fixed style recipe first; revisit only if covers fail G-03 (K-05).
- Automatic backup of the archive — the owner's existing backup covers the project folder (A-015).

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Everything runs on the owner's own PC and GPU; no paid API, subscription or usage-billed service in the pipeline. | Owner's description |
| C-02 | Software and models must be free and their licences must allow commercial use of the outputs (the books are sold). | Owner's description + selling on two channels |
| C-03 | Volume: about 4 episodes a month, 45–60 min each, so about 12–13 episodes and roughly 250–380 book pages per quarter (A-009). | Owner's description |
| C-04 | Sales channels are fixed: the owner's Shopify store and Amazon KDP. | Owner's description |
| C-05 | The PC runs Windows with Linux through WSL2, with one NVIDIA RTX 5090 GPU with 32 GB video memory. | Environment + owner's answer |
| C-06 | The owner has about 6 hours a week for setting up and reviewing. | Owner's answer |
| C-07 | The episode pipeline (R-001–R-007) works on real episodes by 2026-12-12; the quarterly book (R-008–R-012) comes after it. | Owner's answer |
| C-08 | The e-book is never enrolled in KDP Select while it is sold on Shopify; each quarter's release checklist confirms it. | KDP Select terms (Evidence), objection fix |

## Quality requirements
<!-- From the type profile's checklist: each line becomes a measurable requirement here, a constraint, a risk, or one "not relevant — reason" line under the table. -->
| ID | Requirement (measurable) | Goal or constraint | How it is checked |
|---|---|---|---|
| Q-01 | Every KDP submission records its AI-disclosure answers: covers declared AI-generated; text declared per KDP's rule for AI transcription (A-019). | C-04 | Quarter's release checklist shows the answers given |
| Q-02 | Every model, library and font used is recorded with source, version and a licence that allows commercial use of outputs; none with a non-commercial licence (FLUX.1 [dev] excluded). | C-02 | Licence register reviewed before each new model or library is added |
| Q-03 | Re-running an episode or a quarter replaces only that run's outputs, all at once; no half-written file is ever marked ready, and an episode appears once in its quarter's book. | G-01 | Test: interrupt a run mid-stage, re-run, compare outputs and episode count |
| Q-04 | Each run records model versions, prompts, seeds and settings; configuration lives in git; the same inputs and settings give the same cover. | G-03 | Re-run one episode with its recorded settings and compare |
| Q-05 | Transcript word errors ≤ 3% after cleanup (A-011), and ≥ 98% of names in the owner's list spelled correctly, on 3 reference episodes corrected by hand and never used for tuning. | G-01 | Scoring script on the reference set |
| Q-06 | Chapter starts within 15 s of the owner's own marks on the reference episodes; owner keeps ≥ 80% of chapter titles unchanged. | G-01 | Compare with owner's marks on the reference set |
| Q-07 | Covers: no garbled lettering or obvious artefacts; owner keeps ≥ 4 of 5 consecutive covers within 4 generations each. | G-03 | Owner review log on 5 episodes |
| Q-08 | Each run writes a report (each stage: ok or failed, duration, reason); a failed stage marks the episode failed and visible at a glance; a pause switch stops new runs. | G-01 | Test a forced failure; check report and that nothing is marked ready |
| Q-09 | One 60-min episode runs end to end in ≤ 2 hours unattended on the owner's GPU, without running out of video memory. | C-05 | Timed sample run on a real episode |
| Q-10 | Running cost per episode and per quarter is €0 in fees (electricity only). | C-01 | No account, key or paid service in the configuration |
| Q-11 | Original audio files are never modified or deleted; each episode has one folder holding input, intermediate files, outputs and run report; each output traces to the run that made it. | G-01 | Test: checksum of the audio before and after a run |
| Q-12 | Every font and image inside the books, and every image used as a style input for the covers, has a recorded source and terms allowing commercial use (e.g. fonts under the free SIL Open Font Licence). | C-02 | Licence register checked in each quarter's release checklist |
| Q-13 | The book carries a buyer licence (personal use, no redistribution); the Shopify refund policy says how digital downloads are handled and matches the checkout consent; KDP returns follow Amazon's rules. | C-04 | Release checklist: licence page in PDF and EPUB, policy text on the store |
| Q-14 | Shopify buyers in the EU tick an unticked consent box, acknowledging they lose the 14-day withdrawal right, before the download starts. | C-04 | Test purchase on the store (A-021) |
| Q-15 | PDF and EPUB pass each channel's file checks: EPUB has no errors in KDP's own previewer; paperback files match KDP's cover calculator and margin rules; images ≥ 300 DPI. | G-02 | Validation run each quarter |
| Q-16 | VAT is set up for each channel: on Shopify the owner collects EU VAT at the buyer's rate (or their home rate under the €10,000 threshold) and the release checklist names who declares and pays it, to which authority and how often; on KDP Amazon applies it to list prices. Checked with the owner's accountant before the first sale. | C-04 | Release checklist records the accountant's answer and the Shopify tax settings (A-025) |
| Q-17 | Each quarter's prices cover each channel's fees: KDP royalty option and delivery cost, paperback printing cost from KDP's calculator, Shopify card fees. | G-02 | Price sheet per quarter |

Checklist lines marked not relevant:
- Rate limits, quotas and retries that back off — not relevant: no external service is called (C-01); the local limit (video memory) is covered by Q-09. Secrets and access tokens — not relevant: the pipeline uses no account or key; a one-time model download login stays outside the project.
- Platform API limits and automation rules — not relevant for the pipeline: nothing is uploaded automatically (R-006); channel content rules are covered by Q-01, Q-13–Q-15 and K-01.
- File delivery size and link expiry — covered by the Shopify Digital Products app limits (5 GB per variant, links do not expire), far above a book's size; checked in Q-15.

## Risks
| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| K-01 | KDP refuses the book because the transcripts are freely available on the web — Apple Podcasts already publishes its own machine transcripts of every episode — or asks for proof of rights the owner cannot give. | high | high | Before the first KDP upload, gather proof of ownership: podcast host account, website and feed in the owner's name, a copyright line in each episode's notes; resolve A-027 first. |
| K-02 | Episodes quote modern copyrighted works (recent translations, other historians) at length; reproduced in a sold book, that is a rights problem. | medium | high | The owner does not know whether episodes quote other works (A-031): flag quoted passages in the transcript for owner review; keep quotes short or from public-domain sources. |
| K-03 | A model's licence forbids commercial use (FLUX.1 [dev]) or is unclear (SDXL), exposing sold books and covers. | medium | high | Use only models with a clear commercial licence (e.g. FLUX.1 [schnell], Apache 2.0; Whisper, MIT); record each (Q-02). |
| K-04 | The GPU is too small or slow for good speech-to-text, a text model and an image model. | medium | medium | Run models one at a time; measure on a real episode in the first slice (Q-09); fall back to smaller models. |
| K-05 | Covers drift in style from episode to episode. | high | medium | Fixed style recipe with reference images and recorded seeds (Q-04); a trained style model only if G-03 fails. |
| K-06 | The text model invents facts in show notes or listing text (wrong dates, people) — harmful for a history show. | high | medium | Show notes built only from the transcript; dates and names checked against the transcript and the names list; owner approves (R-006). |
| K-07 | The PC's drive fails and audio, transcripts and the archive are lost. | low | high | Pipeline never deletes inputs (Q-11); everything in one project folder the owner backs up (A-015). |
| K-08 | KDP AI disclosure answered wrongly, risking book removal or account problems. | medium | high | Declare covers as AI-generated; resolve the transcription question before the first KDP upload (A-019); record answers (Q-01). |
| K-09 | A ~100,000-word quarterly book makes the paperback expensive to print, so the price is unattractive. | medium | medium | Price from KDP's calculator before building the paperback item (Q-17); smaller trim or two-volume split if needed. |
| K-11 | The 12 Gallica engravings used as the cover style: Gallica's terms make commercial reuse paid and licensed, and use for artificial intelligence needs contact with the BnF; covers are sold on books and used for the show. | high | high | Do not use the Gallica files as inputs for any cover until the BnF confirms in writing what this use needs, or replace them with engravings whose source terms allow commercial reuse, recorded in the licence register (A-032). |
| K-10 | Shopify downloads delivered without the EU consent step: buyers can withdraw within 14 days and owe nothing. | medium | high | Use a delivery setup with a consent box (A-021); test it before the first sale (Q-14). |

## Stop if
<!-- 2–3 measurable, dated signs that the project should stop or change course. -->
| ID | Stop if | Tests which assumption | Checked by (date) |
|---|---|---|---|
| S-04 | Owner's words: "if after 3 tuning attempts the show notes still need more than 15 minutes of editing per episode, drop the show notes from the pipeline and keep the rest." | Show notes from a local text model are worth it (R-004) | After the 3rd tuning attempt, by 2026-12-12 (C-07) |
| S-01 | The first reference test shows transcript word errors above 8%, or a 60-min episode takes more than 4 hours on the GPU, and smaller or other free models do not fix it — stop the local approach for that stage. | Local GPU is good enough (A-011) | 2026-12-12 |
| S-02 | After 4 real episodes through the pipeline, the owner's hands-on time is still above 60 min per episode — stop and reconsider which stages are worth automating. | G-01 is reachable (A-010) | 2027-01-31 |
| S-03 | The first quarterly book sells fewer than 20 copies across both channels in its first 8 weeks — stop producing books and keep only the episode outputs (A-017). | Buyers want the transcripts as a book | 2027-06-15 |
