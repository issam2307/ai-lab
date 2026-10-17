---
id: design
type: design
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# Solution design — podcast-pipeline

## Overview
One small Python CLI, `pod`, runs inside WSL2 Ubuntu with Python 3.12 (Q-036). It drives three installed engines one after another on the GPU (C-08, NFR-002): faster-whisper (transcript), `llama-server` (local LLM) and ComfyUI with SDXL (covers). Deterministic code does the clean-up, chapter placement, fact grounding, ID3 tagging and file checks; the LLM only proposes. The owner tunes only config and text files (Q-037), reviews Markdown files in their own editor and runs `pod approve` in the enforced order (Q-038, [ADR-0005](../decisions/ADR-0005-review-files-and-approval.md)). Nothing leaves the PC (C-01, NFR-011, Q-048). Books are a separate `pod book` group that refuses to run until C-06 and C-12 are recorded ([release 2](#release-2--books-gated-by-c-06)). Not done: uploading (C-10), audio editing, analytics, any web UI. Commands: [ADR-0001](../decisions/ADR-0001-orchestration-and-workspace.md).

```mermaid
flowchart LR
  A[episode MP3] --> S0[preflight] --> S1[transcribe] --> S2[clean + flags] --> S3[chapters LLM] --> S4[notes LLM]
  S3 --> S5[cover scene: title + chapter titles] --> S6[covers ComfyUI]
  S2 --> AT([approve transcript]); S3 --> AC([approve chapters]) -. titles differ: candidates stale, rebuilt by next pod run via S0 .-> S5
  AT & AC & S4 --> AN([approve notes]); AC & S6 --> AV([approve cover n / series])
  AT & AC & AN & AV --> APP[approved/] --> BK[(backup: every approve)]
  APP -. owner uploads by hand .-> HOST[podcast host]
  APP -. release 2, gated .-> BOOK[pod book] -.-> KDP & SHOP[Shopify]
```

## Components
| Component / step | Responsibility | Implements | Owned data |
|---|---|---|---|
| `pod` CLI and step runner | Commands, step manifests, resume, `--only`, re-run from record, batch report, config auto-commit ([ADR-0001](../decisions/ADR-0001-orchestration-and-workspace.md)) | R-012, R-013, NFR-006, NFR-007, NFR-008, NFR-012 | `runs/`, `work/*.done.json` |
| Preflight and doctor | Disk (WSL and host drive), VRAM, WSL memory limit, tool, driver and CUDA versions, model SHA-256, libraries and fallbacks, update gate, input copy and hash, MP3 check | NFR-002, NFR-006, NFR-009, NFR-013, A-017 | run record |
| Transcriber | faster-whisper large-v3, steered by the names list ([ADR-0002](../decisions/ADR-0002-speech-to-text-and-clean-transcript.md)) | R-001, R-004 | `raw.json` |
| Cleaner and flagger | Filler deletion, names-list fixes, paragraphs, flags, NFR-031 self-check | R-001–R-004, NFR-031 | `clean.json`, `review/transcript.md`, `received/` |
| Chapterer | LLM proposes paragraph numbers and titles; code validates and times them ([ADR-0004](../decisions/ADR-0004-grounded-generation.md)) | R-005 | `review/chapters.md` |
| Notes writer | LLM summary and entity proposals, grounding check, verbatim sources, notice line | R-008, R-018, NFR-005, NFR-018 | `review/notes.md` |
| Cover maker | Scene prompt from title + chapter titles, ComfyUI workflow, 4 (or 4 more) candidates, export and check ([ADR-0006](../decisions/ADR-0006-cover-generation.md)) | R-010, R-011, NFR-014 | `config/cover-prompts/`, `review/cover-NN.png` |
| Approver | Order, validation, grounding re-check, strip marks, `approved/`, ID3 copy, chapter list, stale marks, backup on every approve, clean-up ([ADR-0005](../decisions/ADR-0005-review-files-and-approval.md)) | R-006, R-007, R-009, NFR-007, NFR-010, NFR-015, NFR-019 | `approved/`, `approved/approvals.json` |
| Evaluator | Automated metrics over the evaluation lists | M-03 support, M-09, NFR-003, NFR-004, NFR-031 | `eval/` results |
| Book builder (release 2) | Gate check, assembly, wording diff, PDF, EPUB, covers, sheets ([ADR-0007](../decisions/ADR-0007-book-production-toolchain.md)) | R-014–R-017, R-019 | `books/` |

## Data
**Repository** (git, no remote — C-11). It holds the code (`pipeline/`), `config/`, `workflows/cover.json`, `assets/references/` (the style reference images, so every backup copies them), `eval/`, `registers/licences.md`, `registers/references.md`, `registers/errata.md` (M-04, [evaluation](#evaluation)) and `runbook.md`. **Data folder** `<data>` = `~/podcast-data` in the WSL home, outside git and OneDrive, with an Explorer shortcut (Q-039). It holds `episodes/<ep>/{work,review,received,approved}/`, `runs/<ep>/<run-id>.yaml` and `books/<vol>/`. `<ep>` is `e` plus the 3-digit `episodes.csv` number, e.g. `e039` — not `EP-`, which names epics.

### Owner-tunable files
The config files the owner tunes (Q-037), all in the repository's `config/`, so they are under version control (auto-committed before each run, ADR-0001) and in the backup set (NFR-010); `.toml` instead of `.yaml` if PyYAML is missing (Q-051): `paths.yaml` (data folder, `episodes.csv` path — Q-024, backup drive — Q-029, `vhdx_drive`), `tools.yaml` (engine executables and interpreters), `run.yaml` ([output modes](#output-modes), preflight thresholds), `names.yaml` (canonical → variants), `filler.txt`, `transcript.yaml` (paragraph pause, number words; the R-003 threshold is fixed in ADR-0002), `llm.yaml` + `prompts/*.txt`, `chapters.yaml`, `cover.yaml` (style prompt, references, seeds, node allow-list), `cover-prompts/<ep>.txt` (the episode's scene line, [S5](#s5-cover-prompt-and-s6-cover-candidates)), `release2-gate.yaml`, `books/<vol>.yaml` (the `book.yaml` of ADR-0007).

### Run record
One file per run (YAML, or JSON without PyYAML): run id, episode, the owner's original audio path and its SHA-256, wall and GPU time per step (feeds NFR-030), tool versions (faster-whisper, llama.cpp build, ComfyUI and node commits, Python packages, `wsl --version`), NVIDIA driver and CUDA version (from `nvidia-smi`), active library fallbacks, SHA-256 of every model file (cached by path, size and mtime; always the file's hash), seeds, parameters, config git commit plus copies of config and workflow files, the cover prompt used with its hash and an `edited` mark, names-list fixes, `--confirm` tokens, LLM request/response hashes, WSL memory limit, peak VRAM/RAM/disk per step, output paths with SHA-256 (lineage, NFR-010).

### Episode files
`raw.json` (words with start, end, probability); `clean.json` (paragraphs with start time, text, flags: `low-confidence`, `unknown-name`, `date-number`, `unsupported`). `approved/` (every file named by episode, NFR-010): `<ep>-transcript.md`, `<ep>-chapters.txt`, `<ep>-notes.md`, `<ep>-notes.txt`, `<ep>-cover.jpg` (`.png` without Pillow), `<ep>-cover-notice.txt`, `<ep>.mp3` with ID3 chapters, `raw.json` and the `received/` copy kept for the metrics, and `approvals.json` (per approved file: SHA-256, the input hashes it was approved from, and any stale mark with its reason). **Retention:** everything in `approved/` is kept for good. Clean-up runs once every output *enabled* for the episode is approved and none is stale: it deletes the input copy, the unpicked cover candidates and `work/tmp/` (NFR-010). The rest of `work/` (manifests, `clean.json`, `work/llm/`, a few MB) is kept for good, so a later `pod run` re-runs only steps whose inputs changed. **Audio after clean-up:** `pod rerun`, and an ID3 rewrite after `approve chapters --replace`, re-hash the file at the original path in the run record and refuse if it is missing or its SHA-256 differs, asking for `--audio FILE` with the recorded hash (NFR-006, NFR-009). The pipeline holds no personal data (see the NFR "Not applicable" section).

## Integrations
| External party | Purpose | Interface | Limits / terms | Failure handling |
|---|---|---|---|---|
| `episodes.csv` (owner's file) | Sources section (R-018), episode title for the cover scene | Read-only CSV; delimiter and encoding detected and recorded at first run | Columns: number, title, date, sources (Q-024). In-cell separator unknown, so the cell is copied as written (NFR-005) | No row → no sources section and a cover scene from chapter titles only, both flagged (NFR-005) |
| Podcast host (manual, C-10) | Receives MP3, cover, chapter list, notes | Owner uploads the `approved/` files | Not named (Q-032); its cover and chapter rules are checked at first publish | ID3 stripped → paste the plain chapter list (R-007, RISK-018) |
| Podcast apps | Read ID3 chapters and cover | ID3v2 CHAP + CTOC frames (https://id3.org/id3v2-chapters-1.0), via mutagen's `CHAP`/`CTOC` classes (https://mutagen.readthedocs.io/en/latest/api/id3_frames.html) or the own writer ([fallbacks](#models-and-assets)) | NFR-014, NFR-015 (Apple pages cited in the NFR document) | Manual check in two apps on the first publish |
| Backup drive (Q-029) | Copy of the NFR-010 backup set | Python copy, then SHA-256 compare, on every `approve` and on `pod backup` | Drive named at first run | Mismatch or missing drive → `approve` warns, and the next run refuses until `pod backup` succeeds (RISK-020) |
| Style reference source | Cover references (NFR-017) | Downloaded by the owner before cover work, never during runs; committed in `assets/references/` | Rijksmuseum public-domain / CC0 only, commercial use free (https://data.rijksmuseum.nl/policy; Q-042) | Terms change → the reference is replaced; the register keeps the date |
| Shopify, KDP (release 2, manual) | Book sales | Owner uploads `books/<vol>/` | NFR-020–NFR-028, NFR-032, NFR-033, NFR-035 | As in the NFR third-party table |

## Pipeline graph
GPU steps run one at a time (NFR-002): the LLM server runs for S3–S5 and stops before S6; ComfyUI is freed after S6. Each step writes into `work/tmp/`, renames its outputs into place, then writes a done-manifest of its input and config hashes. `pod run <ep>` runs, unattended, every step whose manifest no longer matches (NFR-007, R-012); `--only <output>` limits it to one output.

### Output modes
- `config/run.yaml` records which outputs are enabled. `notes: on | off` — `off` after KC-01 or KC-02 fires (R-008, R-018 dropped): S4 and `approve notes` are skipped; the notice line still comes with every AI cover (NFR-018).
- `cover: generated | series` — `series` after KC-03 fires, or while ComfyUI is broken (NFR third-party table): S5–S6 are skipped, and the fixed series cover named in `series_cover` reaches `approved/` only through `pod approve <ep> cover series`, once per episode (NFR-019, [ADR-0006](../decisions/ADR-0006-cover-generation.md#consequences)).
- **"All outputs approved"** means every output enabled for the episode is approved and none is stale: transcript, chapters, notes if on, and the cover (an approved candidate, or the series cover approved for that episode). Changing a switch never touches approved files.

### S0 preflight
- **Disk (NFR-002):** free space is the lower of the data folder's and the Windows drive holding the WSL virtual disk (`vhdx_drive`, default `/mnt/c`), because WSL's `df` shows the virtual disk's 1 TB maximum even when the Windows drive has less (https://learn.microsoft.com/en-us/windows/wsl/disk-space). It must be ≥ 3 × the last run's recorded use; on the first run, 3 × `first_run_disk_gb` (default 2 GB, above the estimated ≤ 0.6 GB for the input copy, the ID3 copy and eight 3000 × 3000 candidates).
- **VRAM and RAM:** free VRAM ≥ `min_free_vram_gb` (default 28 of 32 GB, leaving ≤ 4 GB to Windows and other apps; the LLM quant is picked to peak under it, [ADR-0003](../decisions/ADR-0003-local-llm-runtime-and-model.md)). WSL2 gets 50 % of Windows memory by default, so about 32 of the 64 GB (https://learn.microsoft.com/en-us/windows/wsl/wsl-config): the limit seen in WSL is recorded and RAM peaks are judged against it; raising it is a WSL setting, not an install (C-08).
- **Update gate (NFR-013, RISK-014):** tool versions, the NVIDIA driver and CUDA version (`nvidia-smi`) and every model SHA-256 are compared with the last held-out evaluation record; on any difference, `pod run` and `pod batch` refuse episodes outside the evaluation lists until a held-out re-run with the new set is recorded. **Input:** copied when a step that reads audio must run, SHA-256 recorded (NFR-009), MP3 checked (A-017); a pending backup failure blocks the run.

### S1 transcribe
faster-whisper large-v3 with `language="fr"`, `word_timestamps=True`, `temperature=0` and beam 5. `hotwords` and `initial_prompt` come from `names.yaml`. Output: `raw.json`.

### S2 clean and flag
Deterministic ([ADR-0002](../decisions/ADR-0002-speech-to-text-and-clean-transcript.md)): punctuation comes from Whisper; each paragraph is stamped with its first word's start (R-001). A self-diff checks NFR-031; any violation fails the step. Writes `review/transcript.md` and the frozen `received/transcript.md`.

### S3 chapters
The LLM gets the numbered paragraphs and returns JSON. Code validates it, sets the times (chapter 1 at 00:00:00) and runs the grounding check ([ADR-0004](../decisions/ADR-0004-grounded-generation.md)).

### S4 show notes
Sections: Résumé (LLM) · Personnes, dates et lieux (code, plus LLM proposals that pass grounding) · Chapitres (code) · Sources (`episodes.csv`, copied as written) · "Illustration générée par IA" (fixed line, NFR-018).

### S5 cover prompt and S6 cover candidates
The scene line comes from the episode title and the chapter titles — never the notes (Q-050): in the unattended run, the validated S3 titles (Q-052); once chapters are approved, the approved titles. S5 writes `config/cover-prompts/<ep>.txt`, stamped with the SHA-256 of the chapter titles it used; ComfyUI makes 4 seeded candidates, each recording that hash and the prompt's. **Owner edits** (the file's hash differs from what S5 wrote) are never overwritten: if the titles then change, S5 writes its new proposal to `<ep>.proposed.txt` and S6 waits until the owner merges it and deletes it; S5 then re-stamps the file. **Rebuild:** `approve chapters` never runs S5–S6. When the approved titles differ from the candidates' hash, it marks them stale and prints `pod run <ep>`; that run passes S0 (disk, VRAM, update gate, pending backup), and the S5 manifest, keyed on the chapters hash, rebuilds the candidates in place of the stale ones. An S6 failure there is an ordinary step failure with its resume command. Only a candidate built from the approved titles can be approved ([ADR-0006](../decisions/ADR-0006-cover-generation.md)).

### Approve stage
Per [ADR-0005](../decisions/ADR-0005-review-files-and-approval.md). Order: transcript and chapters in either order; `approve notes` needs both and re-runs the grounding check against the approved transcript; `approve cover <n>` needs approved chapters and a candidate built from them; `approve cover series` works only in series mode. **Every approve runs the backup** (NFR-010); only clean-up waits for the last enabled output with nothing stale.
- **Chapters approved:** ID3 frames written to a copy of the MP3 (NFR-009) and read back, plain chapter list, chapter section re-rendered in `review/notes.md` only, candidates from other titles marked stale ([S5](#s5-cover-prompt-and-s6-cover-candidates)).
- **Stale, never rewritten (NFR-007):** `approve chapters --replace` replaces the chapter list and ID3 copy it produces (old files to `approved/replaced/<date>/`, each listed on screen) and marks stale any approved notes or cover built from the old titles, printing `pod approve <ep> notes --replace`, and `pod run <ep>` then `pod approve <ep> cover <n> --replace`. A transcript `--replace` marks approved notes stale the same way. When the transcript is approved or replaced and an approved chapter title fails the re-check ([ADR-0004](../decisions/ADR-0004-grounded-generation.md)), the chapters, ID3 copy, chapter list and any approved cover are marked stale, and `approve notes` and `approve cover` refuse until `approve chapters --replace` succeeds.

### Batch
`pod batch <list>` runs `pod run` per episode, continuing past failures, and reports success or the failed step with its resume command. It checks every expected file exists and is non-empty, and the last segment ends within 60 s of the audio duration (NFR-008).

## Models and assets
| Engine / model / library / dataset | Source | Hash / version | Licence |
|---|---|---|---|
| faster-whisper · Whisper large-v3, CTranslate2 conversion of openai/whisper-large-v3 · Silero VAD (off by default; `vad_filter` only during tuning) | https://github.com/SYSTRAN/faster-whisper · https://huggingface.co/Systran/faster-whisper-large-v3 · https://github.com/snakers4/silero-vad | version and SHA-256 recorded by `pod doctor` at first run | MIT · MIT · MIT (LICENSE file, "Copyright (c) 2020-present Silero Team", checked 2026-10-17) |
| llama.cpp `llama-server` | https://github.com/ggml-org/llama.cpp | build number at first run | MIT |
| Mistral Small 3.2 24B Instruct 2506, GGUF quant (Q-040) | https://huggingface.co/mistralai/Mistral-Small-3.2-24B-Instruct-2506, plus the quantiser's URL (recorded) | SHA-256 at first run | Apache-2.0 |
| ComfyUI | https://github.com/comfyanonymous/ComfyUI | git commit at first run | GPL-3.0 (per the NFR document) |
| SDXL base 1.0 | https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0 | SHA-256 | CreativeML Open RAIL++-M |
| ComfyUI_IPAdapter_plus | https://github.com/cubiq/ComfyUI_IPAdapter_plus | commit pinned (maintenance-only, RISK-014) | GPL-3.0 |
| IP-Adapter plus SDXL vit-h · CLIP-ViT-H-14-laion2B-s32B-b79K | https://huggingface.co/h94/IP-Adapter · https://huggingface.co/laion/CLIP-ViT-H-14-laion2B-s32B-b79K | SHA-256 | Apache-2.0 · MIT |
| PyYAML · mutagen · Pillow — each optional (Q-051) | their PyPI pages | presence and version checked by `pod doctor` at first run | MIT · GPL-2.0-or-later · MIT-CMU |
| Style references (3–5 engravings) | Rijksmuseum only (Q-042); `registers/references.md`, one row per file in `assets/references/` | file SHA-256 | Public domain / CC0 (NFR-017) |
| *Release 2:* Pandoc · LuaLaTeX (TeX Live) · EB Garamond | https://github.com/jgm/pandoc · TeX Live · https://github.com/octaviopardo/EBGaramond12 | version at the first book build | GPL-2.0-or-later · free-software licences, output unrestricted (assumption A-019) · SIL OFL 1.1 |

| Assumption | Statement | If false |
|---|---|---|
| A-019 | *(release 2)* TeX Live's licensing puts no restriction on selling documents typeset with it. Unverified: https://tug.org/texlive/copying.html returned HTTP 403 on 2026-10-17; checked and recorded in `registers/licences.md` before the first book build (NFR-016). | The interior PDF is built with another installed PDF engine. |

Each row is copied into `registers/licences.md` before first use. `pod doctor` refuses any model file that is not in the register (NFR-016). FLUX.1 [dev] and any non-commercial upscaler are excluded. **Library fallbacks** (built-in Python only, nothing downloaded or installed — C-08, Q-051; table in [ADR-0001](../decisions/ADR-0001-orchestration-and-workspace.md#decision)): no PyYAML → TOML configs read by `tomllib`, JSON run records; no mutagen → own ID3v2 CHAP/CTOC writer (R-006, NFR-015); no Pillow → ComfyUI's PNG as `<ep>-cover.png` after a stdlib header check (3000 × 3000, 8-bit, colour type 2 = RGB, no `tRNS`), text chunks dropped (NFR-014).

## Compute budget
One RTX 5090 (C-02); no API or cloud spend, so €0 and no spending cap (C-01, NFR-030). Ceiling 1 h per 60-min episode, unattended, from audio to transcript, chapters, notes and cover candidates (NFR-001): `pod run` covers S0–S6 in one pass; a cover rebuild after the approved titles differ runs in a later `pod run`, outside that hour, and is timed separately in its run record. Each step's share is first measured on a 60-min tuning episode; an overrun is cut in cover settings (sampler steps, upscale passes) **before** the cover workflow is frozen, never after it ([ADR-0006](../decisions/ADR-0006-cover-generation.md)). Peak VRAM ≤ `min_free_vram_gb` per step; GPU steps never overlap. Batches run sequentially; the post-KC-04 back-catalogue batch (~30 episodes) takes ≤ ~30 h (NFR operating cost). Electricity = run-record GPU time × 575 W × tariff, after the first 8 episodes (NFR-030).

## Evaluation
**Lists (NFR-003)**, committed in `eval/` before the first tuning run: `tuning-text.txt` (3), `heldout-text.txt` (4), `tuning-covers.txt` (2), `heldout-covers.txt` (6, may include the 4 text held-out). No held-out episode is ever a tuning episode. The owner picks the numbers (Q-043); the text held-out set should include name- and date-dense episodes. **Tuning attempt (KC-02):** one committed change to the notes prompt (`config/prompts/notes*.txt`) or `llm.yaml`, tagged `tune-N`, run on tuning episodes only; chapter prompt and `chapters.yaml` changes are not KC-02 attempts. Held-out runs use a tagged config. KC-03 is judged on the candidates of the unattended run. Results go to `docs/lab/evidence/` and name the held-out episodes they used. KC-03 is checked at the end of week 3, and KC-01 and KC-02 at the end of week 4 (C-07). The C-04 proofread comes before any build. **Errata log (M-04, RISK-023):** `registers/errata.md` in the repository, so versioned and backed up with it; one row per error found after publication — date, episode, output, wrong text, correction, found by (owner or listener); a missed name or date also goes into `names.yaml`.

| Measure | Threshold | Computed by | Reviewer |
|---|---|---|---|
| Review time (M-01) | ≤ the review target (C-04) | Owner's timer; median written to evidence | owner |
| Notes edit time (M-02) | ≤ 15 min after at most 3 attempts | Owner's timer, on 2 held-out episodes | owner |
| Unsupported claims (M-03) | 0 | Owner marks every unsupported claim in the generated chapter titles and notes as written to `review/`, flagged by the check or not (the approved M-03); `pod eval` reports the flagged/unflagged split for information only | owner |
| Published errors (M-04) | 0 per quarter | Rows of `registers/errata.md` dated in the quarter, excluding errors said on air | owner |
| Cover rejections (M-05) | ≤ 1 of 6 | Owner's side-by-side judgement, frozen workflow | owner |
| Transcript errors (M-09) | Set after 2 held-out episodes (C-15) | `pod eval m09`: token diff of `received/` vs `approved/`, keeping names, dates and numbers | automatic |
| Names spelling (NFR-004) | 100 % | `pod eval names` | automatic |
| Clean-only changes (NFR-031) | Only the allowed edits | Word diff of `raw.json` vs the clean transcript | automatic |
| Sources verbatim (NFR-005) | Identical | String compare with the `episodes.csv` cell | automatic |

## Asset production
### Release 2 — books (gated by C-06)
Release 1 assets are the episode outputs ([pipeline graph](#pipeline-graph)); this section covers the books. Code in `pipeline/book/`; no release 1 step imports it. Order: (1) Volume 1 episodes re-processed with `pod batch` and approved by the owner (R-013, C-16); (2) `pod book build config/books/vol01.yaml` checks the gate file — C-06 (including the free-transcript decision, Q-016), C-12, NFR-035 reading ([ADR-0007](../decisions/ADR-0007-book-production-toolchain.md)); (3) approved transcripts assembled in listed order — title page, colophon, contents by episode, one chapter per episode, wording unchanged, timestamps dropped (R-014, Q-046), then a wording diff against the approved transcripts; (4) Pandoc + LuaLaTeX interior PDF with a two-pass gutter (R-015) and Pandoc EPUB3 (R-017), with the NFR-035 accessibility additions unless exempt; (5) one portrait master art from ComfyUI → eBook cover JPG (R-019) and wraparound PDF (R-016), spine = pages × 0.0025 in (cream paper, Q-047), 0.125 in bleed (NFR-022); (6) metadata/listing and price sheets from the book file (NFR-026, NFR-033), and M-08 via `pod book margin`.

### Listing content and preview images (release 2)
`<vol>-listing.md` is generated from the book file and pasted by hand on both channels (C-10): title, subtitle, volume, author, language, description, keywords, categories (NFR-033), the KDP AI declaration (NFR-020) and, for Shopify, the buyer licence (NFR-032). The description is the owner's text and names only what the files contain (episodes, page count, formats). Preview images for the Shopify page: the eBook cover JPG plus the first interior pages rendered from the final PDF, if `pod doctor` finds an installed rasteriser; otherwise the owner screenshots the KDP previewer. Previews and sheets are rebuilt from the final files' SHA-256, so they match the delivered asset.

## Formats and packaging
| Asset | Format | Channel | Check |
|---|---|---|---|
| Episode cover | `<ep>-cover.jpg`, 3000 × 3000, RGB, no alpha (`<ep>-cover.png` without Pillow) | Host, apps | Pillow mode and size check, or the PNG header check (NFR-014) |
| Cover notice | `<ep>-cover-notice.txt`: "Illustration générée par IA" | Pasted into the description | Exists with every approved AI cover, with or without notes (NFR-018) |
| Chapters | ID3v2 CHAP + CTOC frames in `<ep>.mp3`; `<ep>-chapters.txt` with `hh:mm:ss Titre` lines (format string in config, because the host is unknown — Q-032) | Host | Tag read-back (NFR-015) |
| Show notes | `<ep>-notes.md` for review, `<ep>-notes.txt` for pasting | Host | Grounding re-check, sources compare |
| Transcript | `<ep>-transcript.md`, never published (C-11) | — | Validated by `approve` |
| *R2* Interior | `<vol>-interior.pdf`, 5.5 × 8.5 in, fonts embedded, ≥ 7 pt | KDP paperback, Shopify (A-016) | KDP print previewer (NFR-021); ≤ 500 MB (NFR-028) |
| *R2* Wrap cover | `<vol>-cover-wrap.pdf`, one page, images at 300 DPI, one colour space: CMYK through Pillow's `convert("CMYK")` when installed, else RGB ([ADR-0007](../decisions/ADR-0007-book-production-toolchain.md#consequences)) | KDP paperback | KDP cover calculator and previewer (NFR-022) |
| *R2* EPUB and eBook cover | `<vol>.epub`, EPUB3 with lang `fr`; `<vol>-ebook-cover.jpg`, 1600 × 2560 RGB < 50 MB | KDP, Shopify | KDP upload and previewer (NFR-023) |
| *R2* Listing sheet | `<vol>-listing.md` | Pasted on KDP and Shopify | Matches the file (NFR-033) |

## Licensing and attribution
Every engine, model, node and font is in `registers/licences.md`, every reference image in `registers/references.md` ([models and assets](#models-and-assets); NFR-016, NFR-017, C-13). GPL engines (ComfyUI, the IP-Adapter node, mutagen, Pandoc) run locally and are not distributed. **Reading, not legal advice:** that places no GPL obligation on the covers, tags or books, because GPL-3.0 §2 says "You may make, run and propagate covered works that you do not convey, without conditions" and output is covered "only if the output, given its content, constitutes a covered work" (https://opensource.org/license/gpl-3-0), and GPL-2.0 §0 says "The act of running the Program is not restricted" and its output is covered "only if its contents constitute a work based on the Program" (https://opensource.org/license/gpl-2-0). The FSF FAQ (https://www.gnu.org/licenses/gpl-faq.html) returned HTTP 429 on 2026-10-17 and is not cited. The Rijksmuseum asks for (does not require) credit — a colophon line is the owner's option. Books carry the buyer licence (NFR-032), the AI notice (NFR-018), the copyright-page mentions (NFR-024, NFR-025); KDP listings declare AI-generated covers and text (NFR-020).

## Security
No logins or secrets: one local operator (NFR "Not applicable"). `llama-server` and ComfyUI listen on 127.0.0.1 only, in offline mode, with ComfyUI's paid partner nodes disabled; `pod` sets `HF_HUB_OFFLINE=1` and passes local model paths. NFR-011 is applied as the owner's reading (Q-048): no connection leaves the PC; loopback calls to the local engines are allowed. NFR-011's text and its network-off test are unchanged, so a run with the network disabled must still pass. Unpublished transcripts (C-11): the data folder is outside git and OneDrive (Q-039); the repository has no remote.

## Verification strategy
All runs happen on the owner's PC in WSL2. Evidence goes to `docs/lab/evidence/<WI>-n.md`, with the run-record path.

| Area | IDs | Level and method | Evidence |
|---|---|---|---|
| Deterministic code | R-001 (every paragraph stamped with its first word's start, times rising), R-002–R-004, R-005 (chapter validation and timing), R-007, NFR-005, NFR-031, the three library fallbacks | unit-test on fixture `raw.json`, CSV and MP3 files (pytest if installed, otherwise `unittest`); R-001 also sample-review of 5 timestamps against the audio | Test output, sample notes |
| Approval, order, stale, modes | R-009, NFR-007, NFR-018, NFR-019, output modes | test: `approve notes` refused before transcript and chapters; `cover <n>` refused for a stale candidate; `approve chapters` with changed titles marks candidates stale and runs no GPU step; `--replace` of chapters leaves approved notes and cover byte-identical and marked stale; a title failing the later re-check marks chapters, ID3 copy, list and cover stale and blocks `approve notes` and `approve cover`; an edited cover prompt survives a rebuild; `cover series` refused outside series mode and needed per episode; ID3 and book inputs read only `approved/`; with `notes: off` and `cover: series`, notice line present and clean-up after the last enabled output | Test output, SHA-256 |
| One command, single output | R-012, R-011, R-010 | reproducible-run on a tuning episode: one `pod run` gives all enabled outputs, cover candidates included; `--only cover` leaves the other outputs' SHA-256 and manifests unchanged; `pod cover --more` adds `cover-05`–`08` with seeds `base+5…8` | Run records, hashes |
| Timing, resources, cost | NFR-001, NFR-002, NFR-030 | reproducible-run on one 60-min held-out episode; runs with a nearly full host drive and with low free VRAM must stop before S1; after 8 episodes, run-record GPU time × 575 W × tariff | Run-record times and peaks, computed figure |
| Repeatability, updates, failure, batch | R-013, NFR-006, NFR-007, NFR-008, NFR-012, NFR-013 | `pod rerun <run-id>` after clean-up (original audio re-hashed; a changed file refused), text and chapter titles diffed, the owner judges the cover; after a simulated tool, driver/CUDA or model-hash change, `pod run` refuses a real episode until the held-out re-run is recorded; kill mid-S3 and re-run; batch of the tuning episodes with one corrupted MP3; the owner runs an episode from the runbook alone | Diff, judgement, refusal; `approved/` hashes unchanged; batch report |
| Data integrity, offline | NFR-009, NFR-010, NFR-011 | Input SHA-256 before and after; lineage trace; backup SHA compare after each kind of approve, `config/cover-prompts/` and `registers/errata.md` included; one full run with the Windows network turned off | data-check output, run record |
| Formats, licences, safety | R-006, NFR-014–NFR-019 | format-validation by code; on first publish, manual check in Apple Podcasts and one other app; manual-check of the registers before first use; approval recorded per cover | Check output, screenshots, register rows |
| Quality metrics | R-008 (M-02, M-03), R-010 (M-05), M-01, M-04, M-09, NFR-003, NFR-004 | eval-metric and sample-review on the held-out lists ([evaluation](#evaluation)); M-04 counted each quarter from the errata log | Metric vs threshold, samples |
| Waitlist (before it opens, ahead of KC-04) | NFR-034 | manual-check of the Shopify form (email only, unticked consent box) and the first announcement email (sender, one-click unsubscribe), the retention rule written in the runbook | Screenshots |
| *R2* book text, files, listings | R-014–R-017, R-019, NFR-020–NFR-026, NFR-028, NFR-032, NFR-033 | data-check: word diff of the book text (front matter and headings excluded) vs the listed approved transcripts, timestamps removed — identical (R-014); format-validation: KDP print previewer for the interior (R-015), cover calculator and previewer for the wrap cover (R-016), KDP upload and previewer for the EPUB (R-017), size and RGB check of the eBook cover (R-019), file sizes; qa-checklist of the copyright page, listing and price sheets | Diff, previewer results, checklist |
| *R2* legal checks | NFR-027, NFR-029, NFR-035 | manual-check: a test purchase shows consent, acknowledgement and confirmation email (owner's mechanism, C-17); gate check that the extracts list exists, then every kept extract's source and rights status checked before listing; recorded reading 5 result, or the EPUB checked against the identified requirements (EPUBCheck if installed) | Screenshots, gate output, checklist |

## Operability
- **Deployment:** repository cloned in WSL; nothing installed (C-08); `pod doctor` records versions (driver and CUDA included), hashes, active fallbacks and the WSL memory limit, and checks paths and registers. **Runbook:** `runbook.md`, one page — run, review and approval order, stale outputs, re-run, restore (NFR-012). **Monitoring:** console progress per step plus the run record; a failure prints the step and the `pod run <ep>` resume command.
- **No auto-updates (NFR-013):** off for Windows Update drivers, NVIDIA app, Microsoft Store app updates (WSL itself is a Store app; `wsl --update` only by hand), Ubuntu `unattended-upgrades` (CUDA, Python packages) and ComfyUI Manager. After any deliberate update, `pod run` refuses real episodes until the held-out re-run is recorded ([S0](#s0-preflight)).
- **Backup/restore:** on every approve and on `pod backup` (NFR-010); restore = copy back, then `pod doctor`. **Rollback:** `git revert` for config; engines cannot be rolled back offline — RISK-012 accepted, manual process as fallback.

## Decisions
| ADR | Decision | Status |
|---|---|---|
| [ADR-0001](../decisions/ADR-0001-orchestration-and-workspace.md) | One `pod` Python CLI, file-based step state, data folder outside git, stdlib fallbacks for missing libraries | draft |
| [ADR-0002](../decisions/ADR-0002-speech-to-text-and-clean-transcript.md) | faster-whisper large-v3; deterministic clean-up and flags | draft |
| [ADR-0003](../decisions/ADR-0003-local-llm-runtime-and-model.md) | `llama-server` + Mistral Small 3.2 24B GGUF, 32k context, offline | draft |
| [ADR-0004](../decisions/ADR-0004-grounded-generation.md) | The LLM proposes; code places the chapters and grounds every claim | draft |
| [ADR-0005](../decisions/ADR-0005-review-files-and-approval.md) | Markdown review files with `⟦…⟧` flags; approval per output in a fixed order; stale marks instead of rewrites; backup on every approve | draft |
| [ADR-0006](../decisions/ADR-0006-cover-generation.md) | ComfyUI + SDXL + IP-Adapter from Rijksmuseum references, scene from title + chapter titles, rebuilt by `pod run` | draft |
| [ADR-0007](../decisions/ADR-0007-book-production-toolchain.md) | Release 2: Pandoc + LuaLaTeX PDF, EPUB3, gate check that refuses to build | draft |

## Open design questions
<!-- optional -->
| Q | Question | Answer | Date |
|---|---|---|---|
| Q-036 | What OS runs the pipeline? | Windows 11 with the pipeline inside WSL2 (Ubuntu); Python 3.12 in WSL. | 2026-10-17 |
| Q-037 | How comfortable is the owner with Python code? | "A little" (owner's chosen safe option): everything the owner tunes — prompts, thresholds, filler list, names list, cover settings — lives in plain text or YAML config files; code stays out of the owner's way. | 2026-10-17 |
| Q-038 | How does the owner review, edit and approve text outputs (R-009, R-003)? | Plain text/Markdown files in the owner's own editor, then one `approve` command; no web app. | 2026-10-17 |
| Q-039 | Where does the data folder live (ADR-0001)? | D1: WSL home `~/podcast-data`, with an Explorer shortcut; ADR-0001 accepted | 2026-10-17 |
| Q-040 | Which LLM (ADR-0003)? | Mistral Small 3.2 24B Instruct GGUF; ADR-0003 accepted | 2026-10-17 |
| Q-041 | Inline `⟦…⟧` flag marks plus the top list, or the top list only (ADR-0005)? | Inline marks plus the list at the top; `approve` strips the marks; ADR-0005 accepted | 2026-10-17 |
| Q-042 | Which free-commercial source(s) for the style references (ADR-0006)? | Rijksmuseum public-domain / CC0 images; ADR-0006 accepted | 2026-10-17 |
| Q-043 | How are the back-catalogue episodes chosen for each evaluation list? | The design's [evaluation](#evaluation) rule; the owner picks the numbers at the first evaluation work item, before any tuning run, and commits them in `eval/` | 2026-10-17 |
| Q-044 | Book toolchain and font (ADR-0007)? | Option A accepted: Pandoc + LuaLaTeX, Pandoc EPUB3, EB Garamond (SIL OFL 1.1) | 2026-10-17 |
| Q-045 | Which ADRs not raised as owner decisions are accepted as recommended? | ADR-0002 and ADR-0004, both as recommended | 2026-10-17 |
| Q-046 | Drop paragraph timestamps from the book text? | Yes, dropped (they are not wording; R-014) | 2026-10-17 |
| Q-047 | Paperback paper colour? | Cream; spine = pages × 0.0025 in (NFR-022) | 2026-10-17 |
| Q-048 | How does NFR-011 treat loopback calls to local engines? | Owner's reading: "no connection leaving the PC; loopback to local engines is allowed". NFR-011's text and its network-off test are unchanged. | 2026-10-17 |
| Q-049 | Response to design-audit-1 findings with a single fix (#1, #3, #4, #6, #8–#12) and the minors | Fix all nine plus the 15 minors in one architect revise pass | 2026-10-17 |
| Q-050 | What feeds the cover prompt when the show notes are dropped (design-audit-1 #2)? | The episode title plus the approved chapter titles | 2026-10-17 |
| Q-051 | What if PyYAML, mutagen or Pillow are not installed (design-audit-1 #7)? | `pod doctor` checks at first run; built-in-Python fallbacks (TOML via `tomllib`, own ID3 CHAP/CTOC writer, PNG export from ComfyUI); C-08 unchanged — nothing is downloaded or installed | 2026-10-17 |
| Q-052 | Does the unattended `pod run` build the first cover candidates from the validated proposed chapter titles (so NFR-001 and R-012 hold), with only candidates built from the approved titles approvable? | Yes ([ADR-0006](../decisions/ADR-0006-cover-generation.md#decision)) | 2026-10-17 |
| Q-053 | Response to the design-audit-2 findings (3 majors, 8 minors) | Fix all 11 now in one revise pass with the audit's recommended resolutions, then open GATE-3 without a third audit | 2026-10-17 |
| Q-054 | On `approve chapters --replace`, replace or only mark stale the approved chapter list and ID3 copy (ADR-0005)? | Replace them in the same command, keeping the old files in `approved/replaced/<date>/`; approved notes and covers from the old titles are only marked stale | 2026-10-17 |

## Risks accepted in this phase
<!-- optional -->
<!-- New risks found in this phase and accepted by the owner (Q-nnn). The approved risk register is not edited; release-readiness reads these sections too. -->
| ID | Risk | Likelihood | Impact | Response (owner answer) |
|---|---|---|---|---|
