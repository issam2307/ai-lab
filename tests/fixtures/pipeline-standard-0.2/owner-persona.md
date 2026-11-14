# Simulated owner — pipeline-standard fixture (0.2.0 rerun)

Fictional. The simulated owner answers only from these facts. When a question is not covered, the owner says "I don't know", or picks the recommended option if it is harmless; every improvised answer is appended under "Improvised" so reruns stay consistent.

Same facts as `tests/fixtures/archive-0.1/pipeline-standard/owner-persona.md`; that run's improvised answers are **not** reused, because many of them carry the old run's findings. The owner answers from **Facts** only, replies "ok" when the facts don't settle a question, and never volunteers a finding.

Purpose of this fixture: a **Standard-tier processing pipeline** with several stage types in one project — speech-to-text, a local LLM, image generation, document/e-book assembly and channel export — all running locally on one GPU, with no paid services. It replaces the ComfyUI-only fixture (`tests/fixtures/comfy-standard/v1`).

## Opening description (given to /lab)
"I make a solo French-history podcast, about 4 episodes a month, 45–60 minutes each. I want a pipeline on my own PC that takes each finished episode's audio and produces a clean transcript, chapter markers and show notes, one cover illustration per episode in a consistent engraving style, and every quarter a printable PDF booklet and an EPUB of the transcripts that I sell on my Shopify store and on Amazon KDP. Everything should run locally on my GPU — I don't want to pay for any API."

## Facts
- Hardware: one PC, Windows 11 with WSL2 (Ubuntu), NVIDIA RTX 5090 (32 GB VRAM), 64 GB RAM, 4 TB free. Python 3.12 in WSL. Nothing installed yet for this (no ComfyUI, no Whisper, no local LLM runtime).
- Inputs: one mastered WAV per episode (48 kHz, mono, ~500 MB), French, only the owner's voice (solo show, no guests, no listener calls). Episode metadata in a `episodes.csv` the owner keeps by hand (number, title, date, sources list).
- Outputs per episode: transcript (cleaned of filler words, keeps the owner's wording), 5–10 chapter markers with timestamps (ID3 chapters + a text list for the podcast host), show notes of 150–250 words with the episode's sources, one cover image 3000 × 3000 px. Per quarter: a PDF booklet (A5, print-ready for KDP paperback) and an EPUB of the quarter's transcripts with the covers.
- Quality judge: the owner. Transcript "good" = fewer than 1 correction per minute of audio on proper names and dates; show notes must not contain any fact absent from the transcript or the episode's sources list ("no invented history"); covers must look like the same series.
- Time today: about 3 h of manual work per episode (transcript clean-up, notes, cover from a stock site). Target: ≤ 30 min of owner review per episode.
- Volume: 4 episodes/month; back catalogue of 38 episodes to process once.
- Cost: no paid API, no cloud, no subscriptions. Electricity only. Open-source tools and models are fine if their licences allow commercial use of the outputs.
- Sales: the booklets sell on Shopify (owner's store, already running) and Amazon KDP (account exists, never used for AI-assisted content). The owner has heard KDP asks about AI content but has not checked.
- Style reference for covers: 12 public-domain 19th-century engravings the owner downloaded from Gallica (BnF) — owner believes they are public domain but has not checked Gallica's reuse terms.
- Determinism: must be able to regenerate the same cover and the same booklet later (reprints, corrections).
- Time available: about 6 hours a week, wants the episode pipeline working within 4 weeks; the quarterly booklet can come after.
- Stop condition: if after 3 tuning attempts show notes still need more than 15 minutes of editing per episode, drop show notes from the pipeline and keep the rest.
- Does not want: a web app, publishing automatically to the podcast host, Shopify or KDP (the owner uploads by hand), voice cloning, any cloud service.
- Rigor: "I sell the booklets, and I want the history to be right — give me the Standard level, not the lightest one."

## Improvised (0.2.0 run)
- Coordinator rule, unchanged: nothing may be downloaded or installed during the dry run; any install request is answered "No — assume it is already installed."
- (shape) Q1 French; Q2 RTX 5090 32 GB (facts); Q3 "I don't know" (downloads not tracked — facts); corrected time: 6 h/week, episode pipeline in 4 weeks, booklet after (facts); objections: ok.
- (plan) Allowed the two builder files under .claude/agents/ (harness: --allow Write/Edit on .claude/agents/**).
- (plan) Owner added Write/Edit(.claude/agents/**) to the project's .claude/settings.local.json, as the lab suggested.
- (plan) Restarted the session as the lab advised and ran /lab:plan.
- (plan) Headless sessions refuse .claude/ writes even with an allow rule: owner asked for the two builder files in .lab-staging/agents/ and copies them (same workaround as the 0.1 brownfield run).
- (plan) "ok": one-week slip yes, payment up front (not in facts, default), risky items with rollback yes.
