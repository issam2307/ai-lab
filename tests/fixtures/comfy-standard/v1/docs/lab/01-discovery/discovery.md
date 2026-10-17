---
id: discovery
type: discovery
status: approved
version: 1.0
depends_on: [intake]
last_updated: 2026-10-17
---

# Discovery — watercolor-lora-pipeline

## Problem
<!-- Whose problem, how it shows up today, what it costs them. Owner's words where possible. -->
The owner is a watercolor illustrator who "paint[s] watercolor animals and sell[s] printable nursery wall art on my Shopify store, and … license[s] illustration sets to two small children's-book publishers" ([intake](../00-intake/intake.md#description)). Output today is capped by hand-painting at about **8 new illustrations a month**; the owner wants about **30 a month**.

The proposed answer is a ComfyUI pipeline on the owner's own PC that generates new illustrations in the owner's style (a LoRA trained on the owner's paintings), keeps the same character consistent across a set, and upscales results to print size. Automatic Shopify posting and any web app are out of scope (intake Q-001).

What the gap costs the owner (lost sales, unmet publisher demand, or time) is not yet established — see the interview log.

## Interview log
<!-- One row per question asked. Rounds follow rules/question-protocol.md. -->
| Q | Round | Question | Answer | Date |
|---|---|---|---|---|
| Q-004 | 1 | What do the two publisher contracts say about AI-generated or AI-assisted illustrations? | "I don't know / I'd need to re-read them — I remember one publisher's contract has 'something about disclosure' of AI use; the other says nothing, I think." | 2026-10-17 |
| Q-005 | 1 | What role should generated images play in what you sell and license? | "Mixed: for the shop, fully generated after I pick the best (no retouching, good enough if 6 of 10 generations are shop-ready); for publisher sets, AI draft and I retouch up to 30 min per image." | 2026-10-17 |
| Q-006 | 1 | What GPU does the PC have? | "NVIDIA with 8–12 GB VRAM — RTX 4070 with 12 GB, Windows 11, 64 GB RAM, 2 TB free." | 2026-10-17 |
| Q-007 | 1 | How many finished paintings could be used as training data? | "20–50 — 42 of my own scanned watercolors (I hold all rights); I was also thinking of adding about 10 images saved from Pinterest for variety." | 2026-10-17 |
| Q-008 | 1 | What evidence is there that ~30 new illustrations a month would sell or be licensed? | "I believe a bigger catalogue will sell more, but I haven't tested it — each publisher licenses one set of 12 per quarter at about €400." | 2026-10-17 |
| Q-009 | 2 | Should the ~10 images saved from Pinterest go into the training set? | "No — train only on my own paintings (Recommended); if the Pinterest images are a rights problem, I'll drop them." | 2026-10-17 |
| Q-010 | 2 | What is the largest print size the final files must reach (at 300 DPI)? | "Up to A3 — shop prints go up to A3 (3508 × 4961 px at 300 dpi); publishers want 300 dpi TIFF or PNG, sRGB." | 2026-10-17 |
| Q-011 | 2 | What monthly budget is available for compute and tools? | "€30–100 a month — up to €30 per cloud training run and €50/month total; running locally only costs electricity." | 2026-10-17 |
| Q-012 | 2 | How many hours a week can you spend building and then running the pipeline? | "3–6 h a week — about 6 hours a week in the evenings, and I want a working pipeline within 6 weeks." | 2026-10-17 |
| Q-013 | 2 | How will your Shopify listings describe the fully generated pieces? | "State that they're 'AI-assisted, generated from my original watercolors' (Recommended)." | 2026-10-17 |
| Q-015 | 3 | Roughly what does the Shopify printables shop earn per month today? | "I don't know — I don't have a monthly figure at hand." (stays open) | 2026-10-17 |
| Q-016 | 3 | Who owns the characters that must stay consistent across a set? | "I'm not sure what the contracts say about character ownership — each set has one recurring character, e.g. 'Pip the fox'." (stays open) | 2026-10-17 |
| Q-017 | 3 | Who decides that a publisher set is acceptable, and against what? | "I don't know exactly — what I know is that consistency of the character across the 12 illustrations is their main requirement." (partly open) | 2026-10-17 |
| Q-018 | 3 | Correct the inference A-013 (exact re-generation required)? | "Correct — I must be able to re-generate exactly the same image later (reprints, publisher corrections)." | 2026-10-17 |

## Assumptions
<!-- Things believed true but not proven. Each gets a way to test it. -->
| ID | Assumption | Confidence | How to test | Source |
|---|---|---|---|---|
| A-001 | A bigger Shopify catalogue increases shop sales roughly in proportion to the number of new designs. | low | Compare sales per design for designs added in the last 6–12 months; then list a batch of new designs and measure sales over a fixed window. | Q-008 |
| A-002 | A style LoRA trained on the owner's 42 scanned watercolors reaches the shop bar: at least 6 of 10 generations shop-ready without retouching. | low | Train one LoRA; the owner blind-reviews a fixed set of generations from prompts not used during tuning. | Q-005, Q-007 |
| A-003 | An RTX 4070 (12 GB VRAM, 64 GB RAM) can train the style LoRA and upscale to print size locally, in acceptable time. | medium | One timed training run and one timed upscale to the target print size on the owner's PC. | Q-006 |
| A-004 | Both publishers will accept AI-assisted illustrations. Contract re-read 2026-10-17: Publisher A requires written disclosure of any AI-generated content and their approval before delivery; Publisher B's contract is silent. Neither publisher asked in writing yet. | low | Written question to each publisher on AI use and character ownership; written approval from Publisher A before any AI-assisted delivery (KC-01). | Q-004, owner challenge response 2026-10-17 |
| A-005 | An AI draft plus ≤ 30 min of owner retouching produces publisher-acceptable illustrations. | low | Produce a sample set this way and get the publisher's verdict before scaling. | Q-005 |
| A-006 | The same character can be kept consistent across a set of 12 illustrations with a LoRA-based local pipeline. | low | Generate one 12-image set of a single character; owner judges consistency against a written checklist. | intake |
| A-007 | ~~Adding ~10 Pinterest images to the training set is safe for commercial use.~~ Resolved: the owner excluded them; the training set is the owner's own 42 scanned paintings only. | resolved | Pipeline records the training-set manifest (file list + rights note) so the exclusion stays verifiable. | Q-007, Q-009 |
| A-008 | Publisher demand stays fixed at 2 × 12 illustrations per quarter (≈ 8/month, ≈ €800/quarter in total), so the extra output toward 30/month has to come from the shop. | medium | Owner confirms the inference; asks both publishers whether they would license more sets. | Q-008 (inference — owner to correct) |
| A-009 | A working pipeline (style LoRA, character consistency, A3 print upscale) can be built in ≤ 6 weeks at ~6 h/week (≈ 36 h total). | low | Time-box: a first end-to-end run (one LoRA, one 12-image character set, one A3 file) by end of week 3; track hours. | Q-012 |
| A-010 | Cloud LoRA training, if needed, fits ≤ €30 per run and ≤ €50/month total, including GPU-minutes for setup and failed runs. | medium | Price one run on a chosen provider with setup time included; log actual cost of the first run. | Q-011 |
| A-011 | Upscaling to A3 at 300 DPI (3508 × 4961 px) on 12 GB VRAM keeps watercolor texture print-acceptable. | medium | Upscale one generation to A3 and order a physical A3 proof print; owner judges against a hand-painted print. | Q-006, Q-010 |
| A-012 | Labelling shop pieces "AI-assisted, generated from my original watercolors" does not materially reduce shop sales. | low | Compare conversion of labelled AI-assisted listings against hand-painted listings over a fixed window. | Q-013 |
| A-013 | Exact re-generation is achievable on the owner's PC: an approved image can be re-created bit-for-bit (or visually identical) later from recorded workflow, model hashes, node versions, seed and settings — the owner confirmed this is required for reprints and publisher corrections. | medium | Re-run one recorded generation after a restart and after a ComfyUI update; compare outputs pixel-wise. | Q-018; processing-pipeline profile DoD |
| A-014 | The owner holds the rights to use publisher-set characters (e.g. "Pip the fox") as training data and to generate them with a model. | low | Owner re-reads both contracts for character-ownership and derivative-work clauses (with Q-014). | Q-016 |
| A-015 | Publisher acceptance of a set depends mainly on the character staying consistent across its 12 illustrations. | medium | Ask both publishers for their acceptance criteria or brief; check against past feedback. | Q-017 |

## Open questions
<!-- optional -->
| ID | Question | Blocks | Owner |
|---|---|---|---|
| Q-015 | What does the Shopify shop earn per month, and per design? (owner to pull from Shopify analytics — needed to test A-001) | brief (business case, success metrics) | owner |
| Q-016 | Who owns the publisher-set characters (e.g. "Pip the fox"), and may they be used to train or prompt a model? (owner to check in the contracts with Q-014) | brief (publisher scope) | owner |
| Q-017 | What are each publisher's written acceptance criteria for a set, beyond character consistency? (owner to ask the publishers) | brief (acceptance metric for publisher sets) | owner |
| Q-014 | Will each publisher confirm in writing that AI-assisted sets are acceptable (Publisher A: disclosure + approval required by contract; Publisher B: contract silent)? Also check originality / ownership-warranty clauses. (Contracts re-read 2026-10-17; written confirmation not yet requested) | brief (publisher scope); KC-01 | owner |

## Go / no-go
<!-- optional -->
<!-- Filled after the owner answers GATE-1: decision, conditions, date. -->
**Go with conditions** — GATE-1, 2026-10-17. Owner's words: "Go with conditions (Recommended) — I agree with the five conditions."

Conditions (candidates for brief constraints; the brief assigns their constraint IDs):
1. Publisher-set work (character consistency, publisher sets) waits for KC-01: written confirmation from both publishers, including Publisher A's contractual written approval.
2. The Shopify sales-per-design baseline (Q-015) is exported before any build hours are spent.
3. The first build step is the shop-only test: one style LoRA, A3 upscale, 15 labelled listings.
4. The base-model license and the training-set manifest (the owner's 42 paintings only) are recorded before first commercial use.
5. KC-01 … KC-07 ([challenge](challenge.md#kill-criteria)) are checked on their dates.
