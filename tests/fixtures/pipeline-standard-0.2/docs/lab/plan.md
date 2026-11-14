---
id: plan
type: plan
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-11-14
---

# Plan — History podcast pipeline

## Solution
A Python command-line tool, `pod`, runs on the owner's PC (Linux or WSL2, D-01). `pod run <audio>` runs five stages in order: ingest, transcript, chapters, show notes, cover. Each GPU stage runs in its own process, so every model is unloaded before the next one starts (D-08, K-01). Speech recognition uses Whisper large-v3 through faster-whisper (D-02), text uses Mistral Small 3.2 served by Ollama on localhost (D-04), and images use SDXL 1.0 through diffusers (D-05). Transcript cleaning is rule-based: no text model rewrites the owner's words (D-03, K-02). Every run writes a new numbered run folder. `pod approve` copies the reviewed outputs into `approved/`, and no run ever writes there (D-07, Q-05). Each run leaves `run.json` (versions, checksums, prompts, seeds) and `review.md` (checks, times, errors). After 12 December (C-07), `pod book <quarter>` writes a DOCX manuscript, draft intros and listing text; it is tested on `2026Q4`, and channel files are made only for 2027Q1 (O-016). The owner makes the EPUB and PDFs in Reedsy Studio and the wrap in KDP Cover Creator (D-11, D-12). The tool never uploads, publishes, edits audio, changes store or tax settings or schedules anything, and has no web interface.
```
pod run AUDIO [--name SLUG] [--date YYYY-MM-DD]        # R-001; the date decides the book quarter (A-039)
pod regen EPISODE --only transcript|chapters|notes|cover
pod approve EPISODE [--only OUTPUT] [--cover N]
pod eval reference [--proofread] | pod eval chapters   # Q-02, Q-03, Q-14
pod audit | pod book QUARTER                           # Q-12 | R-007, R-009, R-010
```

### Pipeline flow
| Stage | Trigger | Input | Output | Runs on |
|---|---|---|---|---|
| ingest | `pod run` | WAV/MP3/FLAC | `source/` copy + sha256; 16 kHz mono WAV in `work/` (ffmpeg) | CPU |
| transcript | ingest done | WAV, glossary | `transcript.raw.json`, `paragraphs.json`, `transcript.md` | GPU process |
| chapters | transcript done | `paragraphs.json` | `chapters.txt`, `chapters.json` | Ollama |
| notes | chapters done | paragraphs, chapters | `shownotes.md`, `entities.json` | Ollama |
| cover | notes done | summary | `cover-1..4.jpg` candidates | Ollama, then GPU process |
| review | end of run | all of the above | `review.md` | CPU |

`regen --only X` reruns X and every stage after it that depends on X. It copies the unchanged earlier outputs, by checksum, from `approved/` or from the latest finished run.

### Episode folder and retention
Serves R-001, R-006, Q-12. The data root sits outside the git repo (`data_root` in `config/pipeline.toml`).
```
episodes/2026-12-03-jeanne-d-arc/
  source/<original file>     never modified; sha256 recorded in every run.json
  runs/r001/  run.json review.md transcript.* paragraphs.json chapters.* shownotes.md entities.json cover-*.jpg work/
  approved/   <approved files> approved.json (run id, checksums, date) · history/<date>/ earlier approved versions
```
Once every output of an episode is approved, `pod approve` deletes `work/` and the unchosen cover candidates from all runs. It keeps the source, the run records, the transcripts and the approved files (A-017).

### Safe re-runs, failures and off switch
Serves Q-05, Q-07.
- One `.lock` file (with the PID) per episode: a second run on it refuses to start.
- Files are written as `<name>.part`, then renamed; `run.json` is rewritten atomically, last. A stage is done only when its validator passed and `run.json` marks it `done`. A killed run stays `incomplete` and can never be approved.
- Validators: transcript ≥ 60 words per minute of audio (A-041); chapters as in [Chapters stage](#chapters-stage); notes sections not empty; cover file spec D-10. Text-model stages retry at most twice (validator message passed back, seed + 1), then fail.
- On a failure: exit code ≠ 0, and `review.md` opens with the episode, the stage and the cause in plain words (ffprobe error, CUDA out of memory, Ollama not running, validator message).
- `approve` refuses chapters, notes or cover from a run whose `paragraphs.json` checksum (kept in `run.json` inputs) differs from the approved `paragraphs.json`. `transcript.md` is never compared, so the owner's edits to it never block an approval (O-017).
- Ctrl-C is the off switch. Nothing runs in the background.

### Transcript stage
Serves R-002, Q-02, K-02.
- faster-whisper with large-v3, language `fr`, float16, beam 5, VAD on, word timestamps on. The prompt is seeded with the glossary names. The engine sits behind `transcribe(wav, language, prompt) -> list[Segment(start, end, text, words)]`, so openai-whisper on PyTorch can replace it (D-02, A-047).
- Glossary, `config/glossary.toml`: `"Du Guesclin" = ["du guesclin", "du gay clin"]`. Replacement is whole-word and ignores case and accents. Every hit is logged.
- Cleaning, rule-based only (D-03): remove standalone fillers listed in `config/fillers.txt`; collapse immediate repeats ("le le"); new paragraph at a pause ≥ 1.5 s or after 6 sentences (config, tuned on `eval/dev/` only). Punctuation comes from Whisper.
- Guard: the word diff from raw to clean may contain only filler deletions, repeat collapses and glossary substitutions. Anything else fails the stage. The counts go into `review.md` as a separate number from WER (A-045).
- `paragraphs.json` (`{id, start, end, text}`) is what chapters, notes and the approval check use. Name fixes go into `config/glossary.toml`, then `pod regen EPISODE --only transcript`. Hand edits to `transcript.md` before approval change only the book text: the manuscript uses the approved `transcript.md`, and approval records its checksum (O-017).

### Chapters stage
Serves R-003, Q-03.
- The text model gets the numbered paragraphs with their start times and returns `{"chapters":[{"paragraph":int,"title":str}]}`, enforced by Ollama's JSON-schema `format`. Times come from `paragraphs.json`; the model never writes them.
- Validator: 5–15 chapters, the first at paragraph 0, strictly increasing, French titles of ≤ 70 characters.
- Outputs (D-09): `chapters.txt` (`HH:MM:SS Titre`) and `chapters.json` in Podcasting 2.0 JSON chapters `"version":"1.2.0"` (`startTime` in seconds, `title`). ID3 chapter tags (only ever on a copy of an MP3 input) are cut from this version and wait for the host (A-066, A-010).

### Show notes stage
Serves R-004, Q-04.
- The model writes a 150–250-word French summary, plus people, places and dates in `entities.json`. Each entity comes with its paragraph id and a verbatim quote. The chapter list is copied from `chapters.json`, not rewritten.
- Cross-check: each entity must appear in its quoted paragraph, after normalising case, accents and glossary forms. Every capitalised name and every number in the summary must appear in the transcript. Failing entities are dropped and listed in `review.md`. A failing summary is retried, then flagged. This check is a filter only; the owner's review is the factual check (O-015).

### Cover stage
Serves R-005, Q-09, G-03, K-05.
- The model writes a one-line English scene (subject, period, setting; no text, no living person) from the summary. It goes into the fixed template `prompts/cover.txt`, which holds the style words and the negative prompt.
- SDXL base 1.0 (D-05) with a fixed scheduler, steps and guidance, at 1024×1024. Each run makes 4 candidates; seeds come from slug + run number and are recorded. Regenerating draws the next seeds (A-043).
- Post-processing: Real-ESRGAN x4plus ×4 (D-06), Lanczos down to 3000×3000, then one fixed ink-tone curve shared by every cover, saved as a JPEG to the D-10 spec.
- `style/` holds 6–10 public-domain engravings from before 1900, each with its source URL and licence (K-05). It is the sheet the owner judges against (G-03). The first version has no image-prompt adapter; adding one needs a new decision with a licence check.

### Review and approval
Serves R-006.
- `review.md` lists every output path and every check result: diff counts, glossary hits, chapters, dropped entities, the cover file check and the stage times. It also gives the exact approve and regen commands, and a field for the owner's hands-on minutes (G-01).
- `approve` copies files into `approved/` and moves the earlier approved version to `history/`. Nothing leaves the folder: uploads stay manual.
- Approving the transcript records the checksums of `paragraphs.json` and the (possibly hand-edited) `transcript.md`. Chapters, notes and cover from the same run then approve, because only `paragraphs.json` is compared ([Safe re-runs](#safe-re-runs-failures-and-off-switch)). A later name fix is a glossary change plus `regen --only transcript`, and the later outputs are approved again.

### Run record and licences
Serves Q-06, Q-08.
- `run.json` records the git commit and dirty flag, the `uv.lock` hash; Python, torch, CUDA and driver versions; per model the Hugging Face revision or Ollama digest and the weight files' sha256; each prompt file's sha256, the seeds, every setting, the stage times and the input and output checksums. Configs (`config/`) and prompts (`prompts/`) are in git. Models are pinned by revision, never `latest`.
- `LICENCES.md` at the repo root has one row per package, model, tool, font and image source: version, licence, URL, whether commercial outputs are allowed, and the date checked. The row is written before the thing is first used.

### Quality measure and reference set
Serves Q-02, Q-03, Q-14, G-02.
- `eval/reference/` holds 3 excerpts of 10 minutes, the owner's corrected text written to the cleaning rules (A-045), and the owner's topic-change marks for the 3 full episodes the excerpts come from (A-042).
- Glossary and prompt tuning uses `eval/dev/` only; `pod eval` refuses to run if any dev audio checksum matches a reference one. Normalisation is frozen before the first measurement: lowercase, punctuation stripped, apostrophes and hyphens unified, digits kept as written (D-13). Name accuracy counts each glossary name in the reference as correct if the hypothesis has it at the aligned position.

### Quarterly manuscript and extra content
Serves R-007, R-009, R-010. Built after C-07's first deadline. These commands are tested on the test quarter `2026Q4`; nothing made from it goes to a channel (O-016, A-057).
- `pod book QUARTER` takes the episodes dated in the quarter whose transcript and cover are approved. If any are missing it lists them and stops.
- Per episode, the text model drafts an intro into `book/<quarter>/intros/<ep>.md`, marked AI-drafted until the owner's edit changes its checksum. The owner writes `sources.md` in the episode folder; it is never generated.
- Pandoc writes `manuscript.docx`: a Heading 1 per episode, then the intro, a grayscale cover at 1800 px, the approved `transcript.md` (with the owner's edits) and the sources. The file stays under Reedsy's 50 MB import limit (D-11).
- `listing.md` holds the title, subtitle, description and keywords. `ai-content.md` lists which parts are AI-generated (Q-13, A-020).

### Book formats and packaging per channel
Serves R-008, Q-10, Q-11, Q-13, K-04. Done only on the first real book, 2027Q1, in 1–15 April 2027 next to the last proofreading (O-016). No KDP draft is ever opened for `2026Q4`: a KDP ISBN, once assigned, stays (A-059).
- Pre-order terms (O-018, A-067): Shopify pre-orders take payment up front, so before the first pre-order announcement in December 2026 the owner settles the EU VAT setting (A-025), the checkout consent to immediate digital delivery that ends the withdrawal right (A-029) and the refund policy. Facts are checked at the official sources; the wording goes in `<data_root>/book/terms.md`. The tool never changes store or tax settings; the owner does.
- The owner imports into Reedsy Studio at 6×9" (A-044) and exports EPUB 3 and a print PDF. The copyright page carries Reedsy's required acknowledgment.
- KDP paperback: the Reedsy PDF is the interior. The wrap comes from KDP Cover Creator, with a quarter cover at ≥ 300 DPI as the front (D-12). The spine comes from KDP's calculator.
- KDP eBook: the EPUB, not enrolled in KDP Select (K-04). Shopify: the same EPUB plus a PDF; whether that is one zip or two products is settled after A-024.
- `book/<quarter>/checklist.md`, rendered from a template, lists: EPUBCheck, Kindle Previewer, the KDP previewer, AI disclosure, buyer licence, refund policy, VAT setting and Apple auto-transcripts off (K-03).

## Decisions
<!-- Choices that are expensive to reverse, constrain several items, or carry cost or licence weight. Prices, limits and licence terms come with a source URL, or are logged as unverified in assumptions.md. -->
| ID | Decision | Chosen | Alternative considered | Why | Cost / licence | Source |
|---|---|---|---|---|---|---|
| D-01 | Runtime (C-01, C-02, K-11) | Python 3.12 CLI, uv lockfile, PyTorch ≥ 2.7 with CUDA 12.8 wheels, on Linux or WSL2 Ubuntu | A Docker image per stage | Fewest moving parts for one operator. PyTorch 2.7 is the first release with Blackwell support and CUDA 12.8 wheels | Free; licences recorded in `LICENCES.md` at first use | https://pytorch.org/blog/pytorch-2-7/ |
| D-02 | Speech recognition (R-002, Q-01, Q-02) | faster-whisper + Whisper large-v3 behind `transcribe()` | openai-whisper on PyTorch: same weights, no built-in VAD | Built-in Silero VAD, and the fastest of the two. It is swapped out if CTranslate2 fails on the card (A-047) | faster-whisper MIT; Whisper code and weights MIT (HF card says Apache-2.0) | https://github.com/SYSTRAN/faster-whisper · https://github.com/openai/whisper/blob/main/LICENSE · https://huggingface.co/openai/whisper-large-v3 |
| D-03 | Transcript cleaning (R-002, K-02) | Rule-based cleaning plus a word-diff guard | A text model rewrites the transcript | The owner's words cannot change silently, and the rule can be tested | None | brief K-02 |
| D-04 | Text model and server (R-003, R-004, R-009, R-010, K-01) | Mistral Small 3.2 24B Instruct 2506 in Ollama: pinned digest, temperature 0, fixed seed, `num_ctx` 32768, `keep_alive` 0 | Ministral 3 14B Instruct 2512 (French listed; fits in 24 GB in FP8) | Larger model for French writing. Ollama supports compute 12.0 (RTX 5090), JSON-schema output, seed and unloading. Tested first (A-040) | Apache-2.0 (both); Ollama MIT. Mistral deprecated 3.2 on its own API; local weights are unaffected | https://huggingface.co/mistralai/Mistral-Small-3.2-24B-Instruct-2506 · https://huggingface.co/mistralai/Ministral-3-14B-Instruct-2512 · https://github.com/ollama/ollama/blob/main/docs/gpu.mdx · https://github.com/ollama/ollama/blob/main/docs/api.md · https://docs.mistral.ai/getting-started/models |
| D-05 | Image model (R-005, C-06, G-03) | SDXL base 1.0 via diffusers, with a fixed template and seed policy | FLUX.1 [schnell] (Apache-2.0, 12B) | Named in the brief's evidence. The licence grants royalty-free use, claims no rights in outputs, and none of its use restrictions covers this use | CreativeML Open RAIL++-M; diffusers Apache-2.0 | https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md · https://github.com/huggingface/diffusers |
| D-06 | Upscaling to 3000 px (Q-09) | Real-ESRGAN x4plus loaded with spandrel | Plain Lanczos from 1024 px (soft engraving lines) | Line detail at 3000 px | Repo BSD-3-Clause, weights licence not stated (A-048); spandrel MIT | https://github.com/xinntao/Real-ESRGAN · https://github.com/chaiNNer-org/spandrel |
| D-07 | Storage and versions (Q-05, Q-12, R-006) | Plain folders, numbered runs, `approved/` copies, JSON records | SQLite database | The owner opens and checks the files directly (A-019), and atomic rename covers Q-05 | None | — |
| D-08 | GPU stage isolation (K-01, Q-01, Q-07) | One subprocess per GPU stage; Ollama unloads after each call | One long-running process | Process exit frees all video memory, so an out-of-memory error cannot spill into the next stage | None | — |
| D-09 | Chapter formats (R-003, Q-12) | `chapters.txt` + Podcasting 2.0 JSON chapters 1.2.0; ID3 tags not in this version, and later only on a copy of an MP3 input (A-066) | Writing ID3 tags into the source MP3 | The source stays unchanged and its checksum holds (no audio editing) | None in this version | https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/examples/chapters/jsonChapters.md |
| D-10 | Episode art file (Q-09) | 3000×3000 RGB JPEG, no alpha channel, no text | PNG | Apple: square, 1400–3000 px, PNG or JPG, no transparency, avoid text. JPEG stays small for the unknown host limit (A-049) | — | https://podcasters.apple.com/support/5516-episode-art-template |
| D-11 | Book formatting tool (R-007, R-008, C-01) | Reedsy Studio, fed a Pandoc DOCX | Kindle Create (not checked whether it exports an EPUB for Shopify) | Imports DOCX/ODT ≤ 50 MB, exports EPUB and PDF for both channels, free | Free; acknowledgment of Studio on the copyright page; Pandoc GPL-2.0+ (a tool only) | https://reedsy.com/faq/studio-app/about-reedsy-studio/find-studio-app · https://reedsy.com/faq/studio-app/common-questions/formatting-options · https://github.com/jgm/pandoc |
| D-12 | Paperback cover wrap (R-008, Q-10) | KDP Cover Creator with a quarter cover as the front | KDP cover template + GIMP | No custom wrap builder (Not now). Images need ≥ 300 DPI, which a 3000 px cover gives on a 6×9" front | Full wrap and cost unverified (A-050) | https://kdp.amazon.com/en_US/help/topic/G201953020 |
| D-13 | WER measurement (Q-02, Q-14) | jiwer with a frozen French normalisation | A self-written edit distance | Standard, small and testable | Apache-2.0 | https://github.com/jitsi/jiwer |

## How it is checked
<!-- For each quality requirement and each kind of requirement: how it is proven (test, tool, sample, measurement). Items turn these into Verify lines. -->
| What | Checked by | Evidence |
|---|---|---|
| Card support (K-11, A-047) | First item: load each model once on the RTX 5090 (faster-whisper, Ollama model, SDXL, Real-ESRGAN) and print the device and versions | Run log |
| Q-01 run time | `pod run` on 3 real episodes of about 60 min; stage times read from `run.json` | ≤ 45 min total per run |
| Q-02 transcript WER, G-02 names | `pod eval reference` on the 3 reference excerpts | WER ≤ 8%, names ≥ 95%, plus raw WER and the cleaning change count |
| R-002 cleaning keeps the owner's words | Unit tests on the filler, repeat and paragraph rules; guard test with a planted word change | The stage fails on the planted change |
| Q-03 chapters | `pod eval chapters` against the owner's marks on 3 full episodes | 5–15 chapters, each start within 15 s of a mark |
| R-003 formats | Check `chapters.json` fields (version, `startTime`, `title`) and `chapters.txt` lines; source sha256 unchanged | Test output |
| Q-04 entities, R-004 notes | Cross-check unit test with a planted invented name and date; run on 3 episodes | Planted items dropped; 0 unchecked entities in approved notes; the owner confirms each section is present |
| Q-05 safe re-run | Approve, re-run, compare the `approved/` checksums; SIGKILL during transcript and during cover | Approved files unchanged; new run folder; killed run `incomplete`, no `.part` promoted |
| Q-05, R-006 approval after a transcript edit (O-017) | Edit `transcript.md` in a run, approve the transcript, then approve chapters and notes from the same run; then try chapters from a run whose `paragraphs.json` differs | Same-run approvals succeed; the edited `transcript.md` is the approved one; the mismatched run is refused with the reason |
| Q-06 repeatable | Two runs of the same episode, then diff the two `run.json` files | Equal apart from run id and times |
| Q-07 failures | Corrupt audio, Ollama stopped, forced out-of-memory (test flag that fills video memory) | Exit ≠ 0; `review.md` names episode, stage and cause; nothing marked done |
| Q-08 licences | Script compares `uv.lock` top-level packages, model ids, tools and `style/` sources against `LICENCES.md` | No missing row |
| Q-09 covers, G-03 | File check: 3000×3000, RGB, no alpha, JPEG, size printed; the owner judges against `style/` | Pass; acceptance and regen counts per episode |
| Q-12 records | `pod audit` | Every `approved.json` matches the source sha256 and a run; no `work/` left after full approval |
| R-001, R-006 end to end | One real episode through `run`, then `regen --only` for each output in turn | Other outputs untouched; `review.md` complete |
| G-01 owner time | Minutes field in `review.md` on 3 episodes | ≤ 30 min per episode |
| R-007 manuscript | `pod book 2026Q4` on 3 approved episodes, one with a hand-edited `transcript.md`; import into Reedsy (no export) | DOCX < 50 MB; one chapter per episode in Reedsy; the hand edit is in the DOCX |
| R-009, R-010 | `pod book 2026Q4`: `listing.md` fields present and within channel limits (A-052); intro and sources present per episode | Checklist |
| Q-10 paperback | On 2027Q1, 1–15 April 2027: KDP previewer on the interior and cover PDFs; spine against KDP's calculator | No errors; no KDP draft exists for `2026Q4` |
| Q-11 EPUB and PDF | On 2027Q1, 1–15 April 2027: EPUBCheck; Kindle Previewer; the PDF opened in Acrobat Reader and test-printed at trim | 0 errors; owner check |
| Q-13 disclosure | `checklist.md` completed before each upload; `ai-content.md` matches the KDP disclosure answers | Checklist |
| Q-13 pre-order terms (O-018) | Before the first December pre-order announcement: A-025 and A-029 checked at the official sources; refund policy and checkout consent wording written in `book/terms.md`; the owner applies the store and tax settings | A-025, A-029 verified with URLs; `terms.md` dated before the announcement; the owner confirms |
| Q-14 book text | The owner proofreads the reference excerpts as for the book, then `pod eval reference --proofread` | ≤ 2% word errors |

## Done rules
<!-- Every item meets these before it is accepted. The base lines, plus the type profile's "Done additions", plus one line per quality requirement items must prove. -->
| ID | Rule | Evidence expected |
|---|---|---|
| DONE-1 | Every acceptance criterion's Verify command ran and passed | evidence record |
| DONE-2 | No test or check weakened or removed | the diff |
| DONE-3 | Re-running the stage causes no duplicate effect and never overwrites an approved output (Q-05) | re-run test or dry run in the evidence |
| DONE-4 | A sample run on a real or reference episode was executed | its run log or sample outputs in the evidence |
| DONE-5 | The failure path was tested: the run report names episode, stage and cause, and nothing half-done is marked complete (Q-07) | failure-path test output |
| DONE-6 | Where outputs are judged, the quality measure is reported against its threshold on the reference set, never on tuning samples (Q-02 WER ≤ 8%, names ≥ 95%; Q-03 within 15 s; Q-14 ≤ 2%) | eval script output |
| DONE-7 | No model, dataset, library, font, tool or image source added without a row in `LICENCES.md` naming its licence and source (Q-08) | licence check output |
| DONE-8 | Versions pinned in `uv.lock`, model ids and weight checksums recorded in `run.json` (Q-06) | the diff and a `run.json` |
| DONE-9 | Files meant for a channel open in the target tool and pass that channel's checks (Q-09 cover file check; Q-10 KDP previewer; Q-11 EPUBCheck 0 errors + Kindle Previewer) | check output or the owner's screenshot |
| DONE-10 | Listing text and preview images match what is delivered; AI-content disclosure matches what was generated (Q-13) | checklist |
| DONE-11 | Any item whose outputs depend on an unverified outside fact does not start until that fact is verified at its source | the fact's row set to verified in `assumptions.md` |
| DONE-12 | Stage run time recorded; a full 60-minute episode stays within 45 minutes (Q-01) | `run.json` stage times |

## Shared rules
<!-- Written by the planner: every format, naming rule or interface more than one item relies on, written once. Items link here instead of restating it. -->
| Rule | Definition | Used by |
|---|---|---|
| Commands | Tests: `uv run pytest -q`. Tool: `uv run pod <command>` (entry point `pod` in `src/pod/cli.py`; `pod --version` prints the `pyproject.toml` version). Licence check: `uv run python scripts/check_licences.py`. Card check: `uv run python scripts/smoke_gpu.py`. Everything runs from the repo root; Ollama runs as a local service. | all items |
| Code layout | Package `src/pod/`. `cli.py` holds every subcommand. `runfolder.py`: episode id, run numbers, lock, atomic write. `runner.py`: stage order, run record, failure handling, `run_child`. `stages/<stage>.py`: one file per stage. Model code: `asr.py`, `llm.py`, `imagegen.py`. Evaluation: `eval.py`, `normalise.py`. Also `approve.py`, `audit.py`, `regen.py`, `review.py`. Book code in `src/pod/book/`. Tests in `tests/`, settings in `config/`, prompts in `prompts/`, text templates in `templates/`. | all code items |
| Settings | `config/pipeline.toml` holds `[paths] data_root` (outside the repo) and the `[models]` pins: Whisper large-v3 revision, Ollama model digest, SDXL base 1.0 revision, Real-ESRGAN x4plus weights sha256. Never `latest`. One table per stage: `[transcript]`, `[chapters]`, `[notes]`, `[cover]`, `[book]`. Code reads every tunable value from here and copies the values it used into `run.json`. Tuning uses `eval/dev/` only. | WI-001–WI-011 |
| Episode id and folders | `EPISODE` is the folder name `<YYYY-MM-DD>-<slug>` under `<data_root>/episodes/`. The date comes from `--date` (default today, A-039). The slug comes from `--name`, otherwise the audio file name, lowercased ASCII with hyphens (`jeanne-d-arc`). Runs are `runs/r001`, `r002` and so on, never reused. Ingest writes `work/audio-16k.wav`. Layout as in [Episode folder and retention](#episode-folder-and-retention). | WI-002–WI-010 |
| Output names | `--only` and approval use four outputs. `transcript` = `transcript.raw.json`, `paragraphs.json`, `transcript.md`. `chapters` = `chapters.txt`, `chapters.json`. `notes` = `shownotes.md`, `entities.json`. `cover` = candidates `cover-1.jpg` to `cover-4.jpg`, approved as `approved/cover.jpg`. Dependency order: transcript → chapters → notes → cover. | WI-003, WI-005–WI-010 |
| Atomic writes | Every file is written as `<name>.part`, then renamed (helper in `runfolder.py`). `run.json` is rewritten atomically and last. A stage is `done` only after its validator passed and `run.json` says so ([Safe re-runs](#safe-re-runs-failures-and-off-switch)). | WI-002–WI-011 |
| Stage contract | Each `stages/<stage>.py` exposes `run(ctx)`. `ctx` gives the run folder, the settings and the input paths. The stage writes its outputs and runs its validator. It returns outputs, settings, seeds, models and prompts for the run record. On failure it raises `StageError(cause)` with the cause in plain words. The runner runs ingest, transcript, chapters, notes and cover in that order and stops at the first failure. | WI-002, WI-003, WI-005, WI-006, WI-008, WI-009 |
| Run record | `run.json` fields: `run_id`, `episode`, `status` (`incomplete` · `done` · `failed`), `source_sha256`, `env.git_commit`, `env.git_dirty`, `env.uv_lock_sha256`, `env.python`, `env.torch`, `env.cuda`, `env.driver`. Per stage, under `stages.<stage>`: `status`, `seconds`, `inputs` and `outputs` (file → sha256), `models` (id, revision or digest, weights sha256), `prompts` (file → sha256), `seeds`, `settings`, `retries`, `prompt_tokens` (text stages), `cause`. Contents as in [Run record and licences](#run-record-and-licences). | WI-002–WI-009 |
| GPU child process | GPU model code runs only in a child process started by `runner.run_child(module, request_path)`, as `python -m pod.asr` or `python -m pod.imagegen` (D-08). The child writes its result JSON atomically and exits. Exit ≠ 0 or no result fails the stage, with the child's last error line as the cause; a CUDA out-of-memory error becomes the cause `CUDA out of memory`. Test switch: env `POD_TEST_FILL_VRAM=1` makes the child fill the free video memory before loading its model (Q-07 test). | WI-002, WI-003, WI-008, WI-009 |
| Text-model call | `llm.generate(prompt_file, variables, schema, validator)` calls Ollama on localhost with the pinned digest, `format` set to the JSON schema, temperature 0, the configured seed, `num_ctx` 32768 and `keep_alive` 0 (D-04). If the validator fails, it retries at most twice, adding the validator message and using seed + 1, then raises `StageError`. If Ollama cannot be reached, the cause is `Ollama not running`. It returns the parsed JSON plus the digest, prompt sha256, seeds and prompt token count. | WI-005, WI-006, WI-008, WI-011 |
| Run report | Each run has a `review.md`. On failure its first line is `FAILED: <episode> · <stage> · <cause>` and `pod` exits 1. After that come one `## <stage>` section per stage (outputs, check results, seconds), then `## Commands` (the exact approve and regen lines) and `## Owner minutes` (left blank for the owner). Each stage item adds its own section. Book commands print `FAILED: <quarter> · <step> · <cause>` to stderr and exit 1. | WI-002–WI-011 |
| Licence register | `LICENCES.md` columns: Thing · Kind (package, model, tool, font, image) · Version · Licence · URL · Commercial outputs allowed · Checked (date). A row is written before first use; rows not yet verified say `unverified (A-nnn)`. `scripts/check_licences.py` exits 1 when a `pyproject.toml` dependency, a `[models]` pin or a `style/SOURCES.md` entry has no row. Tools (ffmpeg, Ollama, Pandoc, EPUBCheck, Kindle Previewer, Reedsy Studio) are checked by eye at each item. | all items |
| Evaluation sets | `eval/reference/<id>` audio (a 10-minute excerpt: WAV, MP3 or FLAC). With it go `<id>.ref.txt` (owner-corrected, written to the cleaning rules, A-045) and `<id>.proofread.txt` (the owner's book-style proofread, Q-14). `eval/reference/marks/<EPISODE>.txt` holds one `HH:MM:SS` topic change per line for each of the 3 full episodes (A-042); those episodes are run with `pod run`. `eval/dev/` holds tuning and sample audio only (A-055). Nothing in `eval/reference/` is used for tuning, and `pod eval` refuses to run when a dev file's sha256 equals a reference one. | WI-001, WI-003–WI-006, WI-008, WI-010 |
| Book quarter folder | The quarter id is `YYYYQn`, and an episode belongs to the quarter of its date. Files live under `<data_root>/book/<quarter>/`: `manuscript.docx`, `intros/<EPISODE>.md`, `listing.md`, `ai-content.md`, `checklist.md`, `exports/` (Reedsy EPUB and print PDF), `paperback/` (KDP interior, front image, wrap PDF) and `shopify/` (download files). Files the owner edited (`intros/`, `checklist.md`) are never overwritten. The test quarter `2026Q4` (A-057) is used only by WI-010 and WI-011; `exports/`, `paperback/` and `shopify/` exist only for `2027Q1`, and no KDP draft is opened for `2026Q4` (O-016). Store-wide, not per quarter: `<data_root>/book/terms.md` (dated refund policy, checkout consent wording, the owner's Shopify settings checklist), written by WI-015, reused unchanged by WI-014. | WI-010–WI-015 |
| Channel checklist | `pod book` renders `checklist.md` once from `templates/checklist.md`. It has one line `- [ ] <check> — evidence:` for each of: EPUBCheck, Kindle Previewer, KDP previewer, AI disclosure, buyer licence, refund policy, VAT setting, Apple auto-transcripts off ([Book formats](#book-formats-and-packaging-per-channel)). An item ticks a line and writes the evidence path next to it. | WI-010, WI-012–WI-014 |
| Owner-only actions | Uploading, publishing, store or tax settings, assigning an ISBN, and sending anything to other people stay with the owner, and the default is no (brief Not now). Items prepare the files and the checklist line; the owner acts. | WI-012–WI-015 |

## Item order
<!-- Written by the planner: in dependency order; the first items test the riskiest assumption. -->
| # | Item | Size | Hours | Depends on | Risky because |
|---|---|---|---|---|---|
| 1 | [WI-001 Set up the project and run every model once on the card](items/WI-001-setup-and-gpu-smoke-test.md) | M | 2.5 | plan | First test of card support (K-11, A-047: CTranslate2 on the RTX 5090 is unverified) |
| 2 | [WI-002 Create the run folder and ingest the episode audio](items/WI-002-run-folder-and-ingest.md) | M | 3 | WI-001 | Every later stage relies on its safe re-run and failure rules (Q-05, Q-07) |
| 3 | [WI-003 Produce the clean transcript with glossary names](items/WI-003-transcript-stage.md) | M | 3.5 | WI-002 | The owner's words must not change (K-02) |
| 4 | [WI-004 Measure transcript quality on the reference set](items/WI-004-reference-evaluation.md) | S | 2 | WI-003 | First reading of the stop-if S-02 (12% WER); needs the owner's reference set first (A-054) |
| 5 | [WI-005 Produce chapter markers with the local text model](items/WI-005-chapters-stage.md) | M | 3 | WI-003, WI-004 | Hardest stage: text model on a full French episode (K-01, A-040, A-046) |
| 6 | [WI-006 Produce show notes with checked names, places and dates](items/WI-006-show-notes-stage.md) | M | 2.5 | WI-005 | Invented facts in notes (Q-04) |
| 7 | [WI-007 Review and approve outputs, and audit the episode folders](items/WI-007-review-and-approval.md) | M | 3 | WI-006 | Deletes intermediate files after full approval (irreversible) |
| 8 | [WI-015 Write the pre-order sales terms before the announcement](items/WI-015-pre-order-sales-terms.md) | S | 1 | plan | Due before the first December pre-order announcement (O-018, A-067, A-070); A-025, A-029 unverified. Not book work (A-058 does not hold it); shares no files |
| 9 | [WI-008 Generate four engraving-style cover candidates per episode](items/WI-008-cover-stage.md) | M | 3.5 | WI-006, WI-007 | Cannot start until A-048 and A-049 are checked; style consistency (G-03, S-03) |
| 10 | [WI-009 Regenerate one output alone and prove the pipeline end to end](items/WI-009-regenerate-and-end-to-end-check.md) | M | 2.5 | WI-007, WI-008 | Q-01 run time on real 60-minute episodes |
| 11 | [WI-010 Build the quarterly manuscript for Reedsy Studio](items/WI-010-quarterly-manuscript.md) | M | 3 | WI-009 | Starts only if the 31 January 2027 pre-order check passes (S-04, A-058); tested on `2026Q4` |
| 12 | [WI-011 Draft episode intros, the listing text and the AI-content list](items/WI-011-intros-and-listing-text.md) | M | 3 | WI-010 | Unverified listing and disclosure facts (A-020, A-023, A-033, A-052); tested on `2026Q4` |
| 13 | [WI-012 Make the EPUB and the print PDF in Reedsy Studio and pass their checks](items/WI-012-epub-and-print-pdf.md) | M | 3 | WI-011 | Sends the `2027Q1` manuscript to an outside service; A-051 unverified |
| 14 | [WI-013 Prepare the KDP paperback and pass KDP's previewer](items/WI-013-kdp-paperback.md) | M | 2.5 | WI-012 | KDP draft and ISBN choice, `2027Q1` only (external party, irreversible); A-035, A-050, A-059 unverified |
| 15 | [WI-014 Package the Shopify download, apply the buyer terms and close the checklist](items/WI-014-shopify-package-and-terms.md) | M | 2 | WI-012, WI-013, WI-015 | A-021, A-024 unverified; last item, bumps the version |

**Total:** 40 h. WI-007, WI-012, WI-013, WI-014 and WI-015 each carry a Rollback section (A-068).
- **Episode pipeline and pre-order terms (WI-001–WI-009, WI-015):** 26.5 h of items plus about 3 h of the owner's reference-set work (A-054), so about 29.5 h against about 24 h by 12 December 2026 (C-04, C-07, A-015). WI-001 to WI-007 and WI-015 (20.5 h, 23.5 h with the reference set) fit before 12 December: transcript, chapters, notes, approval and the pre-order terms. WI-008 and WI-009 (6 h) land in the week of 14 December (A-066). K-12: the gap is reported, not rushed.
- **Book items (WI-010–WI-014):** 13.5 h. WI-010 and WI-011 (6 h) are tested on `2026Q4` between 1 February and 31 March 2027, against about 40 h after proofreading and episode reviews. WI-012 to WI-014 (7.5 h) run on `2027Q1` in 1–15 April 2027 next to the last proofreading (O-016): about 12 h, less about 3 h of proofreading for the March episodes (A-069) and 1 h of episode reviews, leaves about 8 h. No slack.

## Coverage
<!-- One row per requirement in the brief: the items that deliver it, or "not now — reason" only when the brief already says so. -->
| Requirement | Items |
|---|---|
| R-001 one command, one folder per episode | WI-002, WI-009 |
| R-002 clean transcript with glossary | WI-003, WI-004 |
| R-003 chapter markers | WI-005 (`chapters.txt` and JSON chapters; ID3 tags on an MP3 copy cut, A-066: Not in this version) |
| R-004 show notes | WI-006 |
| R-005 engraving-style cover | WI-008 |
| R-006 review, approval, regenerate one output | WI-007, WI-009 |
| R-007 quarterly manuscript for a free tool | WI-010, WI-012 |
| R-008 PDF, EPUB and paperback files pass channel checks | WI-012, WI-013, WI-014 |
| R-009 listing text (should) | WI-011 |
| R-010 intros and sources (should) | WI-010 (sources), WI-011 (intros) |
| Q-01 run time ≤ 45 min | WI-009 (stage times recorded from WI-002 on) |
| Q-02 WER ≤ 8%, names ≥ 95% | WI-003, WI-004 |
| Q-03 chapters within 15 s | WI-005 |
| Q-04 no invented entities | WI-006 |
| Q-05 safe re-runs | WI-002, WI-007 |
| Q-06 repeatable runs | WI-001, WI-009 |
| Q-07 named failures | WI-002, WI-003, WI-005, WI-009 |
| Q-08 licence register | WI-001, WI-008 (every item via DONE-7) |
| Q-09 cover file spec | WI-008 |
| Q-10 KDP paperback files | WI-013 |
| Q-11 EPUB and PDF checks | WI-012, WI-014 |
| Q-12 records and retention | WI-002, WI-007 |
| Q-13 disclosure, buyer licence, refund policy | WI-011, WI-012, WI-013, WI-014, WI-015 (pre-order terms) |
| Q-14 ≤ 2% after proofreading | WI-004, WI-010 |

## Not in this version
<!-- optional -->
<!-- Items cut to fit the time available, with the hours each saves. -->
| Cut | Hours saved | Requirement affected |
|---|---|---|
| ID3 chapter tags written to a copy of an MP3 input (plan § Chapters stage, D-09; cut by A-066) | 1 | R-003: chapters are still delivered as `chapters.txt` and Podcasting 2.0 `chapters.json`; tags wait until the host is named (A-010) |
