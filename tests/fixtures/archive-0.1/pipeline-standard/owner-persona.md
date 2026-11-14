# Simulated owner — pipeline-standard fixture

Fictional. The simulated owner answers only from these facts. When a question is not covered, the owner says "I don't know", or picks the recommended option if it is harmless; every improvised answer is appended under "Improvised" so reruns stay consistent.

Purpose of this fixture: a **Standard-tier processing pipeline** with several stage types in one project — speech-to-text, a local LLM, image generation, document/e-book assembly and channel export — all running locally on one GPU, with no paid services. It replaces the ComfyUI-only fixture (`tests/fixtures/comfy-standard/v1`).

## Opening description (given to /ai-lab:start)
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

## Improvised
- (run p6, all skills) Coordinator rule: nothing may be downloaded or installed during the dry-run. Assume every tool and model the design picks (Whisper/faster-whisper, the local LLM runtime and model, ComfyUI and its models, Pandoc/LaTeX or any PDF/EPUB tool) is already installed and working on the PC; treat versions and hashes as "to be recorded at first run". Any download/install/model-pull request is answered "No — assume it is already installed."
- (discover r1) Q-001 French; Q-002 24 GB or more (RTX 5090, 32 GB); Q-003 by hand 2–5 hours (about 3 h); Q-004 review every transcript and show notes (target <= 30 min); Q-005 "I don't know" (downloads not tracked).
- (discover r2) Q-006 6 h/week (3–8); Q-007 38 episodes (12–50); Q-008 Kindle eBook + paperback (persona says print-ready for KDP paperback); Q-009 "not sure" (never checked quotes from other works); Q-010 covers-style kill criterion + persona stop condition (show notes >15 min after 3 tunings); no sales-number threshold ("I don't know").
- (discover r3) Q-011 ID3 chapters + text list pasted by hand into host (host field format unknown); Q-012 the 12 Gallica engravings (reuse terms unchecked); Q-013 reviewed transcript, fillers removed, no rewriting; Q-014 price not decided; Q-015 "I don't know" (store running, sales unknown).
- (discover challenge A/B) A1–A5 and B1–B5: all "1 Test it first" (demand, review time, show-notes invention, Gallica licence, 24 h budget, cover consistency, quoted extracts, KDP Select, KDP AI disclosure, paperback margin).
- (discover challenge C) C1 test first; C2 accept verdict (quarterly books gated); C3 decide after demand test (not in persona, recommended); C4 20 sign-ups in 3 weeks (recommended); C5 "no paid API" is a HARD rule (persona: no paid API, no cloud, no subscriptions); keep KC-01..KC-04.
- (discover GATE-1) 1 Go with conditions.
- (define r1) Q-019 show notes = only what the episode says + sources list; Q-020 fillers removed/wording kept/timestamps; Q-021 back catalogue: only tuning+held-out episodes now, rest after KC-04 (recommended; persona's 38 episodes still processed once later); Q-022 Should; Q-023 hour limit/margin set after KC-04.
- (define r2) Q-024 episodes.csv columns number/title/date/sources, path and separator unknown; Q-026 supersede A5 -> 5.5x8.5 in (no requirement weakened); Q-027 replace Gallica references with free-commercial-reuse engravings (no fee, recommended); Q-025 pipeline <= 1 h per episode (recommended; not in persona); Q-028 backup "I don't know".
- (define r3) Q-029 copy approved outputs to a second local drive (recommended); accept RISK-012 only, RISK-015 stays a mitigation (checked before first listing); "pay for nothing" also covers fonts and models.
- (define audit) Q-030 supersede KC-01 (follows reset, only show notes cut); Q-031 Volume 1 ~12 episodes, free waitlist; Q-032 podcast host "I don't know" (not in persona; left open); Q-033 add M-09, target set after 2 held-out episodes; Q-034 apply all fixes.
- (define audit 2) Q-035 fix now, confirm Volume 1 supersede.
- (define GATE-2) Approve; three Supersedes confirmed.
- (design r1) Q-036 Windows 11 + WSL2 Ubuntu (persona); Q-037 "I don't know" -> "A little" (harmless); Q-038 Markdown files + approve command (persona: no web app).
- (design r1 ADRs) accept ADR-0002 and ADR-0004; Q-039 D1 WSL home; Q-040 Mistral Small 3.2 24B; Q-041 inline flags; Q-042 Rijksmuseum CC0 references (all recommended, none in persona).
- (design r2) Q-044 accept ADR-0007 option A; Q-046 drop timestamps in book; Q-047 cream paper; Q-043 design's rule, owner picks numbers at first eval item (all recommended).
- (design audit) fix all; cover prompt = title + chapter titles; loopback allowed (Q-048); pod doctor + built-in fallbacks (all recommended).
- (design audit 2) fix all 11; Q-052 yes (proposed titles for first candidates).
- (design GATE-3) Q-054 replace with archive (recommended); Approve.
