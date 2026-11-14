---
id: plan
type: plan
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-11-14
---

# Plan — Podcast pipeline

## Solution
<!-- Written by the architect. The simplest shape that meets every requirement and quality requirement in the brief within its constraints, in at most 10 lines; then one `###` subsection per component, stage or flow so items can link to it precisely. -->
One Python command-line tool, `podpipe`, runs on the Linux side of the owner's PC (D-01). It has no server, no database and no network use once the models are downloaded. It runs two flows:
- **Episode flow** (R-001–R-007): inbox audio → intake → transcribe → names → clean → chapters → notes → cover → review folder.
- **Quarter flow** (R-008–R-012): the quarter's approved episodes → book source → EPUB, download PDF, paperback interior and cover → file checks → listing drafts, release checklist, price sheet.

Each stage reads files and writes into a new run folder. A stage's output becomes current only once it is complete. Only one GPU model is loaded at a time. The owner reviews and runs `podpipe approve`. Nothing is uploaded, published or sent (R-006).
Models and tools: Whisper (D-02), Qwen3 through Ollama (D-04), Z-Image-Turbo through diffusers (D-05), and Pandoc with Typst (D-07). All are free and allow commercial use of outputs (C-01, C-02).
It deliberately leaves out a web interface, uploads, audio editing, a trained style model and any automatic deletion.

### Pipeline flow
| Stage | Input | Output (in `runs/<run-id>/<stage>/`) | Serves |
|---|---|---|---|
| intake | file in `inbox/` named `<episode number>…` (wav, mp3, m4a) + its row in `episodes.csv` | `input/` copy, `input.sha256`, `meta.json` (number, title, publish date) | R-001, Q-11 |
| transcribe | input audio | `raw.json`: segments with start, end, text, word times | R-001 |
| names | `raw.json` + `config/names.csv` (canonical spelling, known variants) | `named.json`, `name-flags.md` (close misses not in the list) | R-002 |
| clean | `named.json` | `transcript.md` (paragraphs, each tagged with its start time), `changes.md`, `quotes.md` | R-001, K-02 |
| chapters | `named.json` segments (numbered) | `chapters.json` (JSON chapters format, D-12), `chapters.md` | R-003 |
| notes | `transcript.md`, `quotes.md` (clean) + chapters | `shownotes.md`, `fact-flags.md` | R-004, K-06 |
| cover | `meta.json` (intake) only, from which the text model drafts a one-line subject | `cover-1..4.png`, 3000×3000 px, `cover.json` (prompt, seeds, settings) | R-005, G-03 |

- Commands: `podpipe run` processes every new inbox file; `podpipe run E042 --from chapters` or `--only cover` re-runs part of an episode (R-007); `podpipe approve`; `podpipe status`. Unattended runs: a Windows Task Scheduler entry calls `wsl.exe` to run `podpipe run` nightly (A-039).
- An episode number missing from `episodes.csv` fails intake with that reason. Column names are mapped in `config/pipeline.yaml` (A-035). The quarter comes from the publish date (A-036).
- **Clean rule** (A-040): the text model only deletes filler words, false starts and repeats, and adds punctuation, capitals and paragraph breaks. Chunks are about 1,200 words and cut at segment ends. A word-level diff checks every chunk. Any inserted or substituted word is rejected: the original wording is kept and the spot is listed in `changes.md`. Deleted spans are listed too, so the owner can scan them.
- **Chapters**: the model returns `{segment_index, title}` through a JSON schema (Ollama `format`). Start times are copied from the segment, never written by the model. The first chapter starts at 0.
- **Notes**: built from the transcript only. Every year, number and capitalised name in `shownotes.md` must appear in the transcript or `names.csv`; otherwise it goes to `fact-flags.md`. "Sources the owner names" come from `quotes.md`.
- **Quotes** (K-02, A-031): passages the model labels as quotations, plus cue phrases ("wrote", "in the words of"). Each is listed with its time for the owner to review.
- **Cover**: a fixed style recipe in `config/cover-style.yaml` plus the episode's subject, 4 candidates per run, seed = f(episode, attempt) (D-06). Generated at the model's native size, then resampled to 3000 px (A-043). Output is RGB with no transparency.

### Models, tools and licences
- Models are pinned in `config/models.yaml` (Hugging Face revision hash, Ollama digest). `podpipe models fetch` downloads them once; runs then set offline mode (`HF_HUB_OFFLINE=1`). Python packages are pinned by a lockfile, including the diffusers release that contains `ZImagePipeline` and PyTorch for CUDA 12.8 or newer (D-03). ffmpeg decodes audio.
- GPU memory: each stage frees its model before the next one loads. That means deleting Whisper and emptying the CUDA cache, then unloading the Ollama model with `keep_alive: 0`, then freeing diffusers. Peak use is the text model (19 GB file plus context) or the image model (vendor says it fits 16 GB), never both (Q-09, K-04).
- **Licence register** `config/licences.csv` (Q-02, Q-12) has the columns name, kind (model, library, tool, font, image), version, source URL, licence, commercial outputs allowed (yes/no) and date checked. `podpipe licences check` runs at the start of every run and every book build. It fails on anything in the lockfile, `models.yaml` or `fonts/` that has no row or a "no". The cover stage refuses any style image whose row is not "yes"; the Gallica files are registered as "no — K-11".

### Safe re-runs and retries
```
<data>/episodes/E042/
  input/          audio copy, read-only, + input.sha256
  runs/<run-id>/  everything a run writes, one folder per stage, each closed by a done.json (output checksums)
  current.json    which run each stage points to; written to a temp file, then os.replace
  review/         owner-editable copies     approved/  snapshot made by approve
  report.md, report.json
```
- A stage without `done.json` counts as failed, and nothing downstream reads it (Q-03). Re-running a stage makes a new run folder and marks stale only the stages that read its output, directly or through a stage it makes stale (O-020). Each stage declares what it reads, as in the Input column of [Pipeline flow](#pipeline-flow): transcribe ← intake; names ← transcribe; clean ← names; chapters ← names; notes ← clean, chapters; cover ← intake. So re-running names, clean or notes leaves the cover and its seeds current, and the episode stays approvable once the stale stages are re-run. `--from X` runs X and then every stage it made stale; `--only X` runs X alone and leaves its readers stale (R-007).
- A `review/` file is replaced only if its hash still matches the generated version. If the owner has edited it, the new draft stays in `runs/` and the report says so. Owner edits are never overwritten.
- The intake ledger `inbox/.ledger` maps sha256 to episode, so the same file dropped twice is skipped. A known number with different audio fails unless `--replace-audio` is given; the old copy is kept either way. Inbox files are never moved or deleted (Q-11).
- There is no automatic retry, because no outside service is involved. A failed or out-of-memory stage reports its reason, and the next run retries it.
- Atomic rename and read-only flags on the Windows drive (D-11) are tested in the first item.

### Points approved by a person
- `podpipe approve E042 --cover N` copies `review/` and the chosen cover into `approved/` with checksums. An earlier snapshot is kept as `approved-<date>/`. The book reads only `approved/` (R-006).
- `podpipe approve-book 2027Q1` is run after the release checklist is ticked, including every flagged-quote line. The files are left in `books/2027Q1/release/` for manual upload (A-020). The code contains no upload or send function, and the configuration holds no account or key (Q-10).

### Quality measure and reference set
- `reference/` holds 3 episodes: the owner's hand-corrected clean transcript and the owner's chapter marks. `tuning.txt` lists the episodes used to tune prompts. `podpipe score` refuses to run if any reference episode appears in it (Q-05).
- Word error rate is computed with jiwer after lowercasing and stripping punctuation. Name accuracy is the share of `names.csv` entries in the reference that are spelled exactly in the output. A chapter passes when the generated start is within 15 s of the owner's nearest mark (Q-06).
- `data/review-log.csv` has one row per episode: minutes spent, cover attempts, cover kept, chapter titles changed and show-notes minutes. It feeds G-01, G-03, Q-07, S-02 and S-04.

### Monitoring and off switch
- `report.md` and `report.json` for each run give each stage's status (ok, failed or skipped), duration, reason and peak GPU memory. `data/STATUS.md` holds one line per episode (new, running, failed, ready for review, approved) and is rewritten at the end of every run (Q-08).
- If `data/PAUSE` exists, `podpipe run` exits before starting an episode; a stage already running finishes. The exit code is non-zero when any stage failed, so Task Scheduler's history shows it.

### Data stored and for how long
- The data folder sits on the Windows drive, inside a folder the owner's backup covers (D-11, A-034). The owner does not know which folder that is, so the default `Documents\podcast-pipeline` is kept and the first item checks that a test file there reaches the backup. Code lives in a git repository and models in the Linux cache, which can be downloaded again.
- Everything is kept: original audio, runs, approved snapshots and book builds. The pipeline deletes nothing (Q-11, K-07).

### How each asset is produced
- `podpipe book 2027Q1` takes the episodes whose publish date falls in the quarter and that have `approved/`, ordered by number, each once (Q-03). It builds `book.md`: title page, copyright and buyer-licence page (Q-13), contents, then one section per episode (number, title, date, transcript without timestamps).
- Layout uses its own Typst template and EPUB stylesheet (D-07). The paperback takes two passes: count the pages, then set the gutter from KDP's table (24–150 pages 0.375 in · 151–300 0.5 · 301–500 0.625 · 501–700 0.75 · 701–828 0.875; outside margin ≥ 0.25 in without bleed), then lay out again.
- The quarter cover uses the same style recipe in portrait format. Title, quarter and author are set by Typst in the book font, never drawn by the image model (A-041).
- The wraparound cover is 0.125 + 6 + spine + 6 + 0.125 in wide and 9.25 in high. The spine is pages × 0.002252 in on white paper. Spine text appears only from 79 pages. The back text comes from the listing draft. The barcode area is left clear (size: A-030).

### Formats, sizes and variants per channel
| File | Channel | Rules |
|---|---|---|
| `book-<q>.epub` | Shopify, KDP e-book | EPUB 3; dc:title, dc:language `en` (A-004); real text; alt text on every image; cover embedded |
| `book-<q>-a4.pdf` | Shopify download | A4, even margins, cover as page 1, fonts embedded, linked contents (A-037) |
| `interior-<q>-6x9.pdf` | KDP paperback | 6×9 in, no bleed, mirrored margins, black ink on white paper, 24–828 pages, fonts embedded (A-038) |
| `cover-<q>-wrap.pdf` | KDP paperback | sizes as above; images ≥ 300 DPI at placed size |
| `cover-<q>.jpg` | KDP e-book cover, Shopify product image | 1600×2560 px, RGB JPEG |
| episode `cover-N.png` | podcast host | 3000×3000 px, square, RGB, no transparency, no text |

### Packaging and delivery per channel
- `books/<q>/release/shopify/` holds the EPUB, the A4 PDF, the product image and `listing-shopify.md`. `release/kdp/` holds the EPUB, the interior, the wraparound cover, the e-book cover and `listing-kdp.md`. Next to them sit `release-checklist.md` and `price-sheet.md`.
- The Shopify download setup, the EU consent box (Q-14, A-021) and the withdrawal button (A-046) are store settings the owner makes. The release checklist checks them; the pipeline does not build them.
- The checklist is generated with one line each for: KDP Select not enrolled (C-08), AI-disclosure answers (Q-01, A-019), proof of ownership (K-01), licence register all "yes" (Q-12), licence page and refund text (Q-13), test purchase (Q-14), file-check results (Q-15), the accountant's VAT answer and Shopify tax settings (Q-16), and the price sheet (Q-17).
- **Flagged quotes** (K-02, A-031, O-018): the checklist also gets one tick line per item in the `approved/quotes.md` of every episode in the book, giving the episode, its time and the quoted text. The owner ticks a line only once that quote is short or comes from a work out of copyright; otherwise they shorten or cut it in the episode and re-approve it. `approve-book` refuses while any quote line is unticked. A quarter with no flagged quotes gets one line saying so.
- The price sheet reads `config/fees.yaml`. Each fee and VAT rate carries its source URL and the date checked, and is re-checked every quarter. The sheet computes each channel's minimum price from page count, file size and the fees (D-08). It searches by cent, because the paperback rate steps with price (O-019):
  - KDP paperback (.com, .de, .fr): royalty = rate × net price − print cost. The rate is 50% at or below 9.98 USD / 9.98 EUR and 60% at or above 9.99.
  - Net price is the list price on .com. For EU sales (Amazon .de/.fr, Shopify EU buyers, KDP e-book) it is the price minus VAT, that is price ÷ (1 + rate). Shopify card fees are charged on the full price paid.
  - VAT rates come from `fees.yaml` (A-079). If a rate is missing or not checked, the sheet marks that channel's figure "unchecked" and the checklist price line stays open. Whether Amazon's EU paperback list price already includes VAT is A-081; until checked, the sheet uses the lower result, where the price includes VAT.
  - Shopify fees and currency follow the store's country. The owner does not know it, so the default is an EU country selling in euros (A-080), confirmed from the store settings before the price sheet is built.

### Listing content
- `podpipe listing 2027Q1` drafts, from approved show notes only: the Shopify title and description, and the KDP title, subtitle, description (≤ 4,000 characters including markup) and up to 7 keyword phrases (A-048). It runs the same fact check as the notes (K-06). Format and page count come from the built files, and the only preview image is the quarter cover, so the listing matches what is delivered.

## Decisions
<!-- Choices that are expensive to reverse, constrain several items, or carry cost or licence weight. Prices, limits and licence terms come with a source URL, or are logged as unverified in assumptions.md. -->
| ID | Decision | Chosen | Alternative considered | Why | Cost / licence | Source |
|---|---|---|---|---|---|---|
| D-01 | How the pipeline runs (R-007, Q-03) | One Python command-line tool, state in folders and files, started by hand or by Windows Task Scheduler | A workflow tool (n8n, Prefect) | One PC, about 4 runs a month; the folder layout gives safe re-runs, so no server is needed | own code; Task Scheduler is part of Windows | design |
| D-02 | Speech-to-text (R-001, Q-05) | openai-whisper, `large-v3` weights; `turbo` only if Q-09 fails | faster-whisper (faster; RTX 50 support not checked) | Accuracy first; shares the PyTorch stack with the image stage | MIT, code and weights | https://github.com/openai/whisper · https://huggingface.co/openai/whisper-large-v3 |
| D-03 | GPU software (C-05, Q-09) | Stable PyTorch built for CUDA 12.8 or newer | Building PyTorch from source | Maintainers state these builds support RTX 50 cards from 2.7 (A-045) | BSD-style | https://discuss.pytorch.org/t/support-for-nvidia-rtx-5090-cuda-sm-120/223683 · https://github.com/pytorch/pytorch |
| D-04 | Text model (R-001, R-003, R-004, R-012) | Qwen3-30B-A3B-Instruct-2507 `q4_K_M` (19 GB) on Ollama, temperature 0, fixed seed, JSON-schema output | Qwen2.5-14B-Instruct (Apache 2.0) | Fits 32 GB with room for context; only 3.3B of 30.5B parameters active, so fast; Ollama supports compute capability 12.0 | Apache 2.0 (model), MIT (Ollama) | https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507 · https://ollama.com/library/qwen3/tags · https://github.com/ollama/ollama · https://docs.ollama.com/gpu |
| D-05 | Image model (R-005, R-010, C-02) | Z-Image-Turbo (6B) through diffusers, 8 steps, guidance 0 | FLUX.1 [schnell] (12B, Apache 2.0, download behind login and conditions) | Fits 16 GB; download not gated; clear licence. Excluded: FLUX.1 [dev] (non-commercial) and SDXL (unclear, A-024) per K-03 | Apache 2.0 (model and diffusers) | https://huggingface.co/Tongyi-MAI/Z-Image-Turbo · https://github.com/huggingface/diffusers |
| D-06 | Cover style (G-03, Q-04, Q-07, K-11) | Fixed text style recipe + episode subject + recorded seeds; no style images; no lettering in generated images | Gallica engravings as reference images | K-11 blocks the Gallica files; text plus seed repeats on the same PC; Apple says no text in episode art | €0 | https://podcasters.apple.com/support/5516-episode-art-template |
| D-07 | Book build (R-008, R-009, R-011) | Pandoc → EPUB 3; Pandoc → Typst → PDF, with own templates and stylesheet | Reedsy Studio (free, web, manual each quarter) | Rebuilt from files each quarter, offline, two-pass gutter; Kindle Create not used, so A-028 is moot | Pandoc GPL-2.0+, used as a tool (A-047); Typst Apache 2.0 | https://github.com/jgm/pandoc · https://github.com/typst/typst · https://pandoc.org/MANUAL.html |
| D-08 | Variants per channel (R-008, R-011, Q-15, Q-17) | EPUB for both; A4 PDF for Shopify; 6×9 in, white paper, no-bleed interior plus wraparound cover for KDP | One PDF for every channel | Print and home-printing rules differ; no image runs to the edge, so no bleed | KDP print, 110–828 pages, black ink: US$1.00 + $0.012/page (.com), €0.75 + €0.012/page (.de, .fr). Paperback royalty on .com, .de, .fr: 50% at or below 9.98 USD / EUR, 60% at or above 9.99, maximum 250 | https://kdp.amazon.com/en_US/help/topic/G201834340 · https://kdp.amazon.com/en_US/help/topic/G201834330 · https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6 · https://kdp.amazon.com/en_US/help/topic/G201953020 |
| D-09 | Book font (Q-12) | EB Garamond | Another free serif under the same licence | Book serif; the licence allows use in books | SIL Open Font Licence | https://github.com/google/fonts/tree/main/ofl/ebgaramond · https://openfontlicense.org/ |
| D-10 | File checks (Q-15, R-009) | EPUBCheck 5.x on Linux, then Kindle Previewer on Windows; own PDF checks | Find out on upload | KDP blocks publication on Kindle Previewer errors | EPUBCheck BSD-3 (needs Java); Kindle Previewer free | https://github.com/w3c/epubcheck · https://kdp.amazon.com/en_US/help/topic/G202131170 |
| D-11 | Where data lives (Q-11, K-07) | Episode and book folders on the Windows drive, in a backed-up folder; code and models on the Linux side | Everything in the Linux home (faster, but backup tools may not see it) | Originals and approved files must be inside the owner's backup (A-015, A-034) | €0 | design |
| D-12 | Chapter file (R-003, Q-11) | JSON chapters file + text list; an MP3 copy with embedded chapters only if the host needs it | Embedding chapters into the original | Host unknown (A-023); originals never modified | open format | https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/examples/chapters/jsonChapters.md |

## How it is checked
<!-- For each quality requirement and each kind of requirement: how it is proven (test, tool, sample, measurement). Items turn these into Verify lines. -->
| What | Checked by | Evidence |
|---|---|---|
| R-001, Q-05 transcript quality | `podpipe score` on the 3 reference episodes: word errors ≤ 3%, names ≥ 98% | score report |
| R-001 clean rule | Unit test: a planted substituted name or date is rejected and listed in `changes.md` | test output |
| R-002 names list | Unit test: known variants replaced; a close miss lands in `name-flags.md` | test output |
| R-003, Q-06 chapters | `podpipe score`: starts within 15 s of the owner's marks; `chapters.json` passes a schema check (version present, startTime ascending) | score report |
| R-004, K-06 show notes | Unit test: a planted wrong year in the notes is flagged; owner minutes in `review-log.csv` (S-04) | test output, log |
| R-005, Q-07 covers | Image check: 3000×3000, RGB, no transparency; owner review of 5 consecutive episodes | check output, `review-log.csv` |
| R-006, Q-10 nothing sent, €0 | Full sample run with no network (`unshare -rn`); scan of the config for keys or accounts | run report |
| R-007 unattended, partial re-run | File dropped in the inbox and processed by the scheduled run; `--only cover` changes only the cover outputs (other checksums unchanged) | run reports, checksums |
| Q-03 safe re-runs | Kill a run mid-stage: status shows failed, `current.json` unchanged, re-run completes; a book with an episode approved twice lists it once | test output |
| Q-03, R-007 targeted staleness (O-020) | Test: after a full run, re-run notes. Only notes is new; the cover stays current with the same run id, seeds and checksums; no stage is left stale; `review/` is refreshed (owner edits kept) and `podpipe approve` succeeds. Re-running names marks clean, chapters and notes stale, never the cover | test output, `current.json` before and after |
| Q-04 repeatable | Re-run a cover with its recorded seed and settings: identical image hash (same PC, drivers, versions); manifest lists versions, prompts, seeds | hashes, manifest |
| Q-08 failures visible, pause | Corrupt audio: report gives the reason, `STATUS.md` says failed, nothing in `review/`; with `PAUSE` present, no episode starts | test output |
| Q-09 time and memory | Timed run on a real 60-min episode: total ≤ 2 h, peak GPU memory per stage under 32 GB | run report |
| Q-11 originals untouched | sha256 of the inbox file and `input/` copy before and after a run; every output's manifest names its run | checksums |
| Q-02, Q-12 licences | `podpipe licences check` passes; adding an unregistered package makes it fail | test output |
| R-008, Q-15 PDFs | PDF check script: page size, fonts embedded, page count 24–828, gutter matches the KDP table, images ≥ 300 DPI at placed size | check output |
| R-009, Q-15 EPUB | EPUBCheck with no errors; Kindle Previewer with no errors; opens in Calibre's viewer and Thorium Reader (A-042) | tool output, screenshots |
| R-010, R-011 covers | E-book cover 1600×2560 RGB; wraparound size equals the formula and matches KDP's cover-calculator template for the page count | check output |
| R-012 listings | Description ≤ 4,000 characters, ≤ 7 keyword phrases, fact flags reviewed | check output |
| Q-17 price sheet (O-019) | Unit test against hand-checked values: 300 pages, white paper, black ink on .com, print $4.60, so the minimum is about $9.20 at the 50% rate (not $7.67 at 60%); at $9.98 the rate is 50%, at $9.99 it is 60%. On .de, with a test VAT rate of 10%, net price = price ÷ 1.10 and the minimum is about €9.57. A missing or unchecked VAT rate shows "unchecked" and leaves the price line open | test output, `price-sheet.md` |
| K-02 flagged quotes (O-018) | Test: a quarter whose approved episodes have 3 items in `quotes.md` gets 3 quote lines with episode, time and text; `approve-book` refuses with one unticked and succeeds once all are ticked; a quarter with none gets the "no flagged quotes" line | test output, `release-checklist.md` |
| Q-01, Q-13, Q-14, Q-16, Q-17, C-08, K-02 release | Each quarter's release checklist ticked with evidence: disclosure answers, licence page, test purchase, accountant's answer, price sheet, KDP Select off, every flagged quote | `release-checklist.md` |

## Done rules
<!-- Every item meets these before it is accepted. The base lines, plus the type profile's "Done additions", plus one line per quality requirement items must prove. -->
| ID | Rule | Evidence expected |
|---|---|---|
| DONE-1 | Every acceptance criterion's Verify command ran and passed | evidence record |
| DONE-2 | No test or check weakened or removed | the diff |
| DONE-3 | Re-running the stage or build causes no duplicate effect and no overwrite of owner edits (Q-03) | test or dry run in the evidence |
| DONE-4 | A sample run was executed on real or reference audio (or a real quarter's approved episodes); its log or samples are in the evidence | run report, sample files |
| DONE-5 | The failure path was tested: the stage reports the reason, `STATUS.md` shows failed, and nothing half-done is marked current or ready (Q-08) | test output |
| DONE-6 | Where outputs are judged, the quality measure is reported against its threshold on the reference set, never on tuning episodes (Q-05, Q-06, Q-07) | `podpipe score` report or `review-log.csv` rows |
| DONE-7 | No model, dataset, library, tool, font or image added without a row in `config/licences.csv` with source, version and commercial use "yes"; `podpipe licences check` passes (Q-02, Q-12) | check output, the diff |
| DONE-8 | Book files open correctly in their target tool and pass their checks: EPUBCheck and Kindle Previewer with no errors, PDF check script passes (Q-15) | tool output |
| DONE-9 | Preview images and listing text match what is delivered (format, page count, cover) | listing check output |
| DONE-10 | Original audio is unchanged after the item's sample run: sha256 before and after match (Q-11) | checksums |
| DONE-11 | Nothing is uploaded, published or sent, and no account or key is configured; the sample run works with no network (R-006, Q-10) | offline run report |
| DONE-12 | GPU stages report peak memory and duration; a 60-min episode stays within 2 h in total (Q-09) | run report |

## Shared rules
<!-- Written by the planner: every format, naming rule or interface more than one item relies on, written once. Items link here instead of restating it. -->
| Rule | Definition | Used by |
|---|---|---|
| Commands | Run from the repository root as `uv run podpipe …` and `uv run pytest …` (A-049). | all items |
| Pipeline config | `config/pipeline.yaml`: `data_root` (default: A-034's folder, seen from Linux under `/mnt/c/…`), `episodes_csv` (path), `columns` (number, title, publish date — A-035), `date_format` (default `%Y-%m-%d`, A-050), `author` (owner's name for copyright lines, A-056). | WI-002, WI-008, WI-011, WI-013, WI-015 |
| Data root layout | `<data>` is `data_root`; the plan's `data/` means the same. `<data>/inbox/` (+ `.ledger`), `<data>/episodes/E042/` laid out as in [Safe re-runs and retries](#safe-re-runs-and-retries), `<data>/STATUS.md`, `<data>/PAUSE`, `<data>/review-log.csv`, `<data>/books/<quarter>/`. | all items |
| Episode ID | `E` + the number zero-padded to 3 digits (`E042`), from the leading digits of the inbox file name (A-050). | all items |
| Run ID | UTC start time of the run, `YYYYMMDDTHHMMSSZ`. One run folder per `podpipe run` per episode, holding one folder per stage that run executed. | WI-002 and every stage |
| Stage contract | One module `podpipe/stages/<stage>.py` with an entry `run(ctx)`; `ctx` gives the episode folder, this stage's output folder `runs/<run-id>/<stage>/`, and the current output folder of each stage it reads (from `current.json`). A stage reads only current outputs of the stages in its `reads` list and writes only its own folder. On success the runner writes `done.json` (`stage`, `run_id`, `started`, `finished`, `outputs` {file: sha256}, `settings`: model ids and revisions, prompt sha256, seeds, package versions — Q-04) and then points `current.json` at it. On failure the stage raises with a one-line reason; no `done.json`. Stages are registered in order in `STAGES` in `podpipe/runner.py`, each with its `reads` list as in [Safe re-runs and retries](#safe-re-runs-and-retries): intake (none), transcribe ← intake, names ← transcribe, clean ← names, chapters ← names, notes ← clean + chapters, cover ← intake. `podpipe run E042 --from X` runs X, then every stage X made stale, in `STAGES` order; `--only X` runs X alone and leaves its readers stale (O-020). | WI-002–WI-010; WI-011–WI-017 reuse the `done.json` fields (Book build) |
| current.json | `{"<stage>": {"run_id": "…", "state": "current" or "stale"}}`, written to a temp file in the same folder then `os.replace`. When a stage's new output becomes current, only the stages that read it — directly, or through a stage this marks stale (Stage contract `reads`) — are set `stale`; every other entry, run id included, is left as it was. So re-running names marks clean, chapters and notes stale; re-running clean or chapters marks notes stale; re-running notes or cover marks nothing; only intake (`--replace-audio`) reaches the cover. A stale stage is current again once it is re-run successfully. A failed or killed stage changes nothing in `current.json`. Failed or stale outputs are never read downstream nor copied to `review/`. In a book folder there is one key per step, and a build replaces them all at once (Book build). | WI-002, WI-009, WI-010, every stage; WI-011–WI-017 (Book folder) |
| Run report | `runs/<run-id>/report.json`: a list of {`stage`, `status` (ok, failed, skipped), `duration_s`, `reason`, `peak_gpu_mib`}; `report.md` shows the same as a table; the latest pair is copied to the episode's `report.md` / `report.json`. `<data>/STATUS.md`: one line per episode — `E042 · <state> · <run id> · <reason>`, states as in [Monitoring and off switch](#monitoring-and-off-switch). | WI-002, every stage, WI-009; WI-011–WI-017 (Book build) |
| GPU discipline | Helpers in `podpipe/models.py`. One GPU model at a time. A PyTorch stage deletes its model and empties the CUDA cache before returning; a text-model stage unloads the Ollama model (`keep_alive: 0`) before returning. Peak memory = whole-card use sampled with `nvidia-smi` during the stage (A-051). Model ids and revisions only from `config/models.yaml`. | WI-003, WI-006–WI-008, WI-010, WI-013, WI-016 |
| Text model calls | `podpipe/llm.py`: local Ollama only; model and `seed` from `config/models.yaml`; temperature 0; structured replies through a JSON schema (`format`); prompts in `prompts/<name>.md`, their sha256 in `done.json`. Prompts are tuned only on episodes in `reference/tuning.txt`, never on reference episodes. | WI-006–WI-008, WI-010, WI-013, WI-016 |
| Timestamps | In Markdown files `hh:mm:ss`, zero-padded; in JSON, seconds as a number. | all text outputs |
| Segments | `raw.json` and `named.json`: `{"segments": [{"index", "start", "end", "text", "words": [{"word", "start", "end"}]}]}`; `index` from 0 and the same in both files. | WI-003, WI-004, WI-006, WI-007 |
| Transcript format | `transcript.md`: paragraphs separated by one blank line, each starting `[hh:mm:ss] ` — the start of its first segment. Scoring and the book strip the tags. | WI-005, WI-006, WI-008, WI-011 |
| Names list | `config/names.csv`, UTF-8, columns `canonical,variants`; variants separated by a vertical bar (`\|`); matching is whole-word and ignores case. | WI-004, WI-005, WI-008, WI-016 |
| Flag files | `changes.md`, `quotes.md`, `name-flags.md`, `fact-flags.md`: one Markdown list item per finding, starting `[hh:mm:ss]` when a time is known, then what was found and why. `quotes.md` items add the source when the transcript names one. | WI-004, WI-006, WI-008, WI-009, WI-017 (quote lines) |
| Chapters list | `chapters.md`: one line per chapter, `hh:mm:ss Title`. `chapters.json`: JSON chapters format (D-12), `version` + `chapters[{startTime, title}]`. | WI-005, WI-007, WI-008 |
| Reference set | `reference/<E>/transcript.md` (owner-corrected clean text; tags optional), `reference/<E>/chapters.txt` (one `hh:mm:ss Title` per line), `reference/tuning.txt` (one episode ID per line). The owner supplies the 3 episodes (A-059). | WI-005, WI-006, WI-007 |
| Fact check | `podpipe/factcheck.py`: every year, number and capitalised name in a generated text must appear in the source transcript(s) or `names.csv`; others go to `fact-flags.md` with their sentence (Notes bullet in [Pipeline flow](#pipeline-flow)). | WI-008, WI-016 |
| Review set | Copied to `review/` at the end of a run where every registered stage is current: `transcript.md`, `changes.md`, `quotes.md`, `name-flags.md`, `chapters.md`, `chapters.json`, `shownotes.md`, `fact-flags.md`, `cover-1..4.png`, `cover.json`, plus `review/.generated.json` (sha256 of each generated file, for the owner-edit check). `approved/` = the review files + the chosen `cover.png` + `manifest.json` (sha256 and source run id per file). The book reads only `approved/`. | WI-009, WI-010, WI-011, WI-016, WI-017 |
| Review log | `<data>/review-log.csv`: `episode,approved_on,minutes_spent,cover_attempts,cover_kept,chapter_titles_changed,notes_minutes`. `approve` fills the computed columns; the owner types the minutes (A-055). | WI-009, WI-010 |
| Cover seeds | seed = episode number × 1000 + attempt × 10 + candidate (1–4); attempt = the episode's count of cover runs (A-054); recorded in `cover.json`. Quarter cover: the same formula with the quarter key (year × 10 + quarter, `2027Q1` → 20271) in place of the episode number; attempt = the folder number in `covers/` (A-062). | WI-010, WI-013 |
| Licence register | Columns and check as in [Models, tools and licences](#models-tools-and-licences). `podpipe licences check` runs first in `podpipe run` and `podpipe book`. Any new package, model, tool, font or image gets its row in the same item. | all items |
| Quarter | ID `YYYYQn` (`2027Q1`); Q1 = January–March, Q2 = April–June, Q3 = July–September, Q4 = October–December. An episode belongs to the quarter of its `episodes.csv` publish date (A-036). Printed label: `January–March 2027`. | WI-011–WI-017 |
| Book folder | `<data>/books/<q>/`: `builds/<run-id>/<step>/` — one build folder per `podpipe book` or `podpipe listing` run (Run ID format), one subfolder per step, each closed by a `done.json` with the Stage contract fields; `builds/<run-id>/report.md` / `report.json` (Run report format, `step` in place of `stage`); `covers/<attempt>/` (quarter cover candidates and `cover.json`) and `covers/choice.json`; `current.json` (current.json rule, one key per step); `release-checklist.md` (owner-editable, WI-017); `release/` (made only by `approve-book`). Nothing here is deleted. | WI-011–WI-017 |
| Book build | `podpipe book <q> [--cover N] [--new-cover]` runs `podpipe licences check`, then the steps registered in order in `BOOK_STEPS` in `podpipe/book.py`: source (WI-011), cover (WI-013), epub (WI-011), pdf-a4 (WI-012), interior, wrap (WI-015), prices (WI-014), checklist (WI-017); each item adds its own step in this place. A step fails with a one-line reason and no `done.json`; the next steps are skipped. `current.json` is updated once, after every step is ok (Q-03); a failed build leaves the previous build current. `<data>/STATUS.md` gains one line per quarter, `2027Q1 · <ok or failed> · <run id> · <reason>`; exit code non-zero on any failure. `podpipe listing <q>` is a separate command with the single step `listing` (WI-016); it needs a current build. | WI-011–WI-017 |
| Book data | The source step writes `book.md` and `book.json`: `{"quarter", "label", "title", "subtitle", "author", "language": "en", "episodes": [{"id", "number", "title", "date", "words"}], "words", "skipped": [episode ids of the quarter without approved/]}`. Each step that produces a book file adds `facts` `{<file>: {"pages", "bytes"}}` to its `done.json`. Titles, author and counts are read only from these, never retyped. | WI-011–WI-017 |
| Book templates | `templates/book/`: `front.md` (metadata, title page, copyright and buyer-licence page — WI-011), `epub.css` (WI-011), `a4.typ` (WI-012), `cover.typ` (WI-013), `interior-6x9.typ` and `wrap.typ` (WI-015). PDFs are made by `pandoc -t typst --template <file>` then `typst compile --font-path fonts`; fonts live in `fonts/EBGaramond/` with their licence file. | WI-011–WI-015 |
| PDF checks | `podpipe/pdfcheck.py`, using poppler-utils (`pdfinfo`, `pdffonts`, `pdfimages -list`, `pdftotext -bbox`): page size, page count, every font embedded, each image's DPI at placed size, colour, text inside the margins, wraparound size. Results are written to the step's `check.md`; any failed check fails the step. | WI-012, WI-013, WI-015 |

## Item order
<!-- Written by the planner: in dependency order; the first items test the riskiest assumption. -->
| # | Item | Size | Hours | Depends on | Risky because |
|---|---|---|---|---|---|
| 1 | [WI-001](items/WI-001-setup-project-licences-gpu.md) Set up the pinned project, licence register and GPU check | S | 2 | plan | Tests the riskiest technical assumption first: PyTorch on the RTX 5090 (A-045); NVIDIA wheel licences may block the register |
| 2 | [WI-002](items/WI-002-episode-store-intake.md) Build the episode store, intake stage and run report | M | 4 | WI-001 | Every later stage relies on its safe-rename and read-only behaviour on the Windows drive (D-11) |
| 3 | [WI-003](items/WI-003-transcribe-stage.md) Add model pinning and the transcribe stage | M | 3 | WI-002 | First timed real episode: the time half of stop-if S-01 |
| 4 | [WI-004](items/WI-004-names-stage.md) Add the names stage | S | 1.5 | WI-003 | — |
| 5 | [WI-005](items/WI-005-score-reference-set.md) Add the reference set and the scoring command | S | 2 | WI-004 | First word-error measurement: the quality half of S-01; waits on the owner's reference set (A-059) |
| 6 | [WI-006](items/WI-006-clean-stage.md) Add the clean stage with its word-change guard | M | 4 | WI-004, WI-005 | The sold text must keep its meaning (A-040); Q-05 target |
| 7 | [WI-007](items/WI-007-chapters-stage.md) Add the chapters stage | S | 2 | WI-005, WI-006 | — |
| 8 | [WI-008](items/WI-008-notes-stage.md) Add the show-notes stage and its fact check | M | 2.5 | WI-007 | Stop-if S-04 is judged here (3 tuning attempts) |
| 9 | [WI-009](items/WI-009-review-and-approval.md) Add the review folder and owner approval | M | 3 | WI-008 | Owner edits must never be overwritten (Q-03) |
| 10 | [WI-010](items/WI-010-cover-stage-end-to-end.md) Add the cover stage and prove the whole episode flow offline | M | 3.5 | WI-009 | Q-09 total time and memory; repeatable covers (Q-04) |
| 11 | [WI-011](items/WI-011-book-source-epub.md) Build the quarter's book source and EPUB | M | 4 | WI-009 | A-047 (Pandoc licence of output), A-027 and A-019 checked first; EPUBCheck and Kindle Previewer |
| 12 | [WI-012](items/WI-012-a4-download-pdf.md) Lay out the A4 download PDF | M | 3.5 | WI-011 | Font licence (Q-12) |
| 13 | [WI-013](items/WI-013-quarter-cover.md) Make the quarter cover and embed it in the EPUB and PDF | M | 3 | WI-010, WI-012 | Lettering set by layout, never by the image model (A-041) |
| 14 | [WI-014](items/WI-014-fees-price-sheet.md) Produce the fees file and price sheet | S | 2.5 | WI-011 | Must come before the paperback (K-09); the paperback rate steps at 9.98 / 9.99 and EU earnings are net of VAT (O-019); A-074, A-075, A-079, A-080, A-081 checked first |
| 15 | [WI-015](items/WI-015-paperback-interior-wrap.md) Lay out the paperback interior and wraparound cover | M | 4 | WI-013, WI-014 | A-030 (identifiers, barcode area) checked first; KDP size rules |
| 16 | [WI-016](items/WI-016-listing-drafts.md) Draft the listing texts | S | 2.5 | WI-013, WI-015 | A-026, A-048 checked first; invented facts (K-06) |
| 17 | [WI-017](items/WI-017-release-folder-approve-book.md) Package the release folder and checklist, add `approve-book`, bump the version | M | 3.5 | WI-014, WI-015, WI-016 | A-019, A-021, A-027, A-046 must be resolved before any upload; KDP Select off (C-08); no book is released with an unconfirmed flagged quote (K-02, O-018) |

The order is strictly sequential: each item's sample run uses the outputs of the one before.

**Total:** 50.5 h — episode flow (WI-001–WI-010) 27.5 h, book flow (WI-011–WI-017) 23 h — against 6 h a week (C-06). By 2026-12-12 (C-07) that is 24 h: WI-001–WI-009 (24 h) fit, so transcript, names, chapters, show notes and approval work on real episodes by the date; the cover item lands in the week of 2026-12-14 (A-061). The owner's hand-correction of the 3 reference episodes is extra to these hours (A-059). The book flow then has about 15 weeks (~90 h, minus about 2 h a month of episode reviews) before the first quarter ends on 2027-03-31.

## Coverage
<!-- One row per requirement in the brief: the items that deliver it, or "not now — reason" only when the brief already says so. -->
| Requirement | Items |
|---|---|
| R-001 clean transcript | WI-002 (intake), WI-003 (transcribe), WI-006 (clean); measured by WI-005 |
| R-002 names list | WI-004; measured by WI-005 |
| R-003 chapter markers | WI-007 |
| R-004 show-notes draft | WI-008 |
| R-005 episode cover | WI-010 |
| R-006 nothing final without approval, nothing sent | WI-009 (approval), WI-010 (offline run, no send function); WI-017 (`approve-book`, manual upload, offline check) |
| R-007 unattended run, re-run one stage | WI-002 (`--from`, `--only`, stale only the readers), WI-010 (unattended offline run, `--only cover`); nightly scheduled start: Not in this version |
| R-008 print-ready PDF | WI-011 (book source), WI-012 (A4 PDF) |
| R-009 EPUB passing KDP's check | WI-011 |
| R-010 quarter front cover | WI-013 |
| R-011 KDP paperback interior and wraparound cover | WI-015 |
| R-012 listing drafts | WI-016 |
| Q-01 AI disclosure recorded | WI-017 |
| Q-02, Q-12 licence register | WI-001; every later item adds its rows (WI-011 build tools, WI-012 fonts and Typst); WI-017 checklist line |
| Q-03 safe re-runs | WI-002 (targeted staleness rule), WI-009 (re-running notes keeps the cover current and the episode approvable), WI-010 (same on the real cover stage); book once per episode and all-at-once builds in WI-011 |
| Q-04 repeatable runs | WI-003, WI-010, WI-013 |
| Q-05 transcript quality | WI-005, WI-006 |
| Q-06 chapter quality | WI-005, WI-007 |
| Q-07 cover quality | WI-010; owner's review log from WI-009; quarter cover in WI-013 |
| Q-08 failures visible, pause | WI-002; failure path in every stage item |
| Q-09 time and memory | WI-003, WI-010 |
| Q-10 €0 running cost | WI-010, WI-017 |
| Q-11 originals untouched, traceable outputs | WI-002, WI-009; WI-017 (`manifest.json` per release) |
| Q-13 buyer licence and refund text | WI-011 (licence page), WI-017 (checklist line) |
| Q-14 EU consent box | WI-017 (checklist line; store setting is the owner's) |
| Q-15 channel file checks | WI-011 (EPUB), WI-012 (A4 PDF), WI-015 (interior, wraparound) |
| Q-16 VAT set-up | WI-017 |
| Q-17 prices cover fees | WI-014 (50% / 60% paperback rate by list price, EU earnings net of VAT, unchecked rates shown); WI-017 (checklist line) |
| K-02 quoted works (risk response) | WI-006 (`quotes.md`), WI-009 (approved with the episode), WI-017 (one checklist line per flagged quote; `approve-book` gate) |

## Not in this version
<!-- optional -->
| Cut | Hours saved | Requirement affected |
|---|---|---|
| Nightly Windows Task Scheduler entry that starts `podpipe run` (A-039) | 1 | R-007 (should): episodes still run unattended when the owner starts `podpipe run` before bed; add later as a change |
