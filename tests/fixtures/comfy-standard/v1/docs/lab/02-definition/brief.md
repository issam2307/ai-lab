---
id: brief
type: brief
status: approved
version: 1.0
depends_on: [discovery, challenge]
last_updated: 2026-10-17
---

# Brief — watercolor-lora-pipeline

## Problem and value
<!-- Two to four sentences: who, problem, why now, what changes for them. -->
The owner, a solo watercolor illustrator, sells printable nursery wall art on Shopify and licenses 12-image sets to two small children's-book publishers; hand-painting caps output at ~8 new illustrations a month against a wish for ~30 ([discovery](../01-discovery/discovery.md#problem)). A local ComfyUI pipeline with a style LoRA trained on the owner's own 42 paintings could produce shop-ready, A3-printable designs without painting each one, but the shop upside has never been measured and publisher use carries contractual risk ([challenge](../01-discovery/challenge.md#bet)). This delivery therefore proves the shop case first (15 labelled listings, 8 weeks of sales) and opens the publisher path only once both publishers confirm in writing (GATE-1 conditions).

## Goals
| ID | Goal (outcome, not feature) | Horizon |
|---|---|---|
| G-01 | The owner can produce shop-ready printables in their own watercolor style, at A3 print quality, without hand-painting each one. | Shop test running by 2026-11-28 (6-week build window, Q-012) |
| G-02 | The owner decides, on measured sales, whether AI-assisted designs justify scaling to ~30 illustrations a month. | 8 weeks after the 15 test listings go live (KC-05) |
| G-03 | The owner delivers publisher sets of 12 with one consistent character, AI-drafted and lightly retouched, without breaching either contract. | Only after KC-01 passes (2026-10-31); KC-04 by 2026-11-28 (superseded, see Scope) |
| G-04 | Every commercially used image stays legally traceable and exactly re-creatable (licenses, training-set manifest, run record, print master). | From the first commercial use |

## Success metrics
| ID | Metric | Target | Measured how | Goal |
|---|---|---|---|---|
| M-01 | Style match rate | ≥ 6 of 10 test images match the owner's style, within ≤ 3 training attempts (KC-02) | Owner blind-reviews 10 generations from prompts not used in tuning, shuffled by a script with 10 real scans, file names hidden | G-01 |
| M-02 | A3 print quality | 3 of 3 physical A3 proofs judged not worse than an A3 print of a hand-painted scan (KC-06) | Physical proofs, owner judgment, side by side | G-01 |
| M-03 | Owner time per published shop design (prompt → curation → upscale → export) | ≤ 30 min per design (Q-019) | Owner logs minutes per piece during the shop test | G-01 |
| M-04 | Units sold per AI-assisted listing | ≥ the median hand-painted listing in its own first 8 weeks after going live (KC-05 as superseded below, Q-030) | Shopify analytics export: first-8-weeks units per hand-painted listing from the baseline export (C-02); the same-8-weeks median recorded for context only; both captured in the R-011 log | G-02 |
| M-05 | Character consistency | ≥ 10 of 12 images of one character pass the written consistency checklist within 2 iterations (KC-04) | Owner scores each image against the checklist, which the owner writes before the first KC-04 iteration | G-03 |
| M-06 | Publisher retouch time | ≤ 30 min per image (Q-005) | Owner time log per image | G-03 |
| M-07 | Publisher acceptance | First AI-assisted set accepted in writing by the publisher | Publisher's written answer; criteria still open (Q-017) | G-03 |
| M-08 | Re-generation fidelity | 100 % of re-generated approved images pixel-identical after a PC restart and after a ComfyUI update (KC-07) | Pixel diff of re-run against archived master | G-04 |
| M-09 | Trace completeness | 100 % of listed or delivered images have a license record, training-set manifest, run record and archived master | Check of the run-record archive before each listing or delivery | G-04 |
| M-10 | Total owner time per shop design, manual Shopify listing included | ≤ 60 min — derived ceiling: ~26 h/month (C-09) − ~4 h publisher retouch (8 × 30 min, M-06) ≈ 22 h for ≤ 22 designs | Owner logs listing minutes next to M-03 in the R-011 log | G-01 |

## Users and actors
- **Owner** — operates the pipeline on their PC: trains, prompts, curates, retouches publisher drafts, exports, lists manually; needs a repeatable evening workflow within ~6 h/week.
- **Shop buyers** — buy printables up to A3; see the "AI-assisted, generated from my original watercolors" label.
- **Publisher A** — licenses one set of 12 per quarter; contract requires written disclosure of AI-generated content and approval before delivery.
- **Publisher B** — licenses one set of 12 per quarter; contract silent on AI.

## Requirements
<!-- Functional only. Each traces to a goal. Write what, not how. -->
| ID | Requirement | Priority (must/should/could) | Goal |
|---|---|---|---|
| R-001 | Train a style LoRA from a declared training set; the training-set manifest (file list, hashes, rights note) is recorded with the trained LoRA. | must | G-01, G-04 |
| R-002 | Generate illustrations in the owner's style from a text prompt describing subject and composition. | must | G-01 |
| R-003 | Generate a batch of candidates per prompt and let the owner mark each candidate keep or reject. | must | G-01 |
| R-004 | Upscale a kept image to A3 at 300 DPI (3508 × 4961 px) while keeping watercolor texture. | must | G-01 |
| R-005 | Export a print master as 300 DPI PNG or TIFF in sRGB. | must | G-01, G-03 |
| R-006 | Record a run record for every kept image: workflow, base-model and LoRA hashes, custom-node versions, prompt, seed and all sampler and upscale settings. | must | G-04 |
| R-007 | Re-generate a kept image from its run record. | must | G-04 |
| R-008 | Archive the print master of every listed or delivered image next to its run record. | must | G-04 |
| R-009 | Record license and source of every base model, LoRA and custom node before first commercial use, and refuse to run a workflow that uses a component with no recorded license. | must | G-04 |
| R-010 | Produce a held-out evaluation set (10 images from prompts not used in tuning) per training attempt and record the owner's verdict. | must | G-01 |
| R-011 | Keep a shop-test log: design → run record, owner minutes (M-03) and listing minutes (M-10), listing date, units sold at 8 weeks, and the hand-painted comparator values used by M-04. | should | G-02 |
| R-012 | Generate a set of 12 images of one recurring character that stays consistent against a written checklist. | must (gated by C-01) | G-03 |
| R-013 | Mark every run record with its AI-use disclosure (shop label text; for publisher deliveries, the disclosure note Publisher A requires). | should | G-03, G-04 |
| R-014 | Queue a batch of prompts to run unattended (e.g. overnight) and collect the results for curation. | could | G-01 |

## Scope
- **Stage 1 — shop test (first, C-03):** R-001 … R-011, R-013, R-014.
- **Stage 2 — publisher path (in this delivery, gated on KC-01 — Q-020):** R-012 and the publisher half of R-013; its work items stay blocked until KC-01 passes (C-01). Stage 2 gets its own 12 build hours and starts only after KC-03 and KC-01 both pass (Q-031).
- Pre-build (no build hours before it, C-02): export Shopify sales per design.

Supersedes: [challenge#kill-criteria](../01-discovery/challenge.md#kill-criteria) KC-04 — check date moves from 2026-11-21 to 2026-11-28; Stage 2 starts only after KC-03 and KC-01 pass, with a 12-hour budget (Q-031).

Supersedes: [challenge#kill-criteria](../01-discovery/challenge.md#kill-criteria) KC-05 — the comparator is the median hand-painted listing in its own first 8 weeks after going live (from the C-02 baseline export), not the median hand-painted listing over the same 8 weeks; the same-8-weeks median is recorded for context only (Q-030).

## Non-goals
- Automatic posting to Shopify; any web app (Q-001).
- Pinterest or any third-party images in the training set (Q-009).
- Hosted style-training service instead of a local pipeline (alternative rejected at GATE-1).
- AI for sketches/composition only with hand-painted finals (alternative not chosen, challenge).
- Scaling to ~30/month before KC-05 is checked.
- Publisher deliveries of any kind before KC-01 passes.
- Other media (video, animation), other styles, other users.

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Publisher-set work (R-012, any publisher delivery) starts only after KC-01 passes: written confirmation from both publishers, including Publisher A's contractual written approval. | GATE-1 condition 1 |
| C-02 | The Shopify sales-per-design baseline (Q-015) is exported before any build hours are spent. It feeds the M-04 comparison; no stop rule is attached to it (the challenge's "Don't build" alternative stays the fallback if KC-02 or KC-05 fire). | GATE-1 condition 2 |
| C-03 | The first build step is the shop-only test: one style LoRA, A3 upscale, 15 labelled listings. | GATE-1 condition 3 |
| C-04 | Only model weights (base models, LoRAs, upscalers) whose license explicitly allows commercial use of locally generated outputs; code (ComfyUI, custom nodes, training tool) under a license that allows local commercial use. Every license recorded before first commercial use. | GATE-1 condition 4; challenge finding (8) |
| C-05 | Training images come only from the owner's own 42 scanned paintings (any subset, plus owner-written captions). Any other training input — e.g. images of a new character for R-012 — needs an explicit owner decision in design. None of the 42 shows a publisher-set character or publisher-commissioned art; the owner holds all rights (Q-028). | Q-007, Q-009, Q-028 |
| C-06 | KC-01 … KC-07 are checked on their dates. | GATE-1 condition 5 |
| C-07 | Runs locally on the owner's PC: RTX 4070 12 GB VRAM, Windows 11, 64 GB RAM, 2 TB free. Exception: LoRA training may run on a rented cloud GPU after a local attempt fails NFR-010 (Q-027). | Q-006, Q-027 |
| C-08 | Budget ≤ €30 per cloud training run and ≤ €50/month in total. €50/month is the hard limit: cloud spend runs on a prepaid balance set to what is left of the €50 that month; a further attempt waits for the next month (Q-029, NFR-022). | Q-011, Q-029 |
| C-09 | Owner time ~6 h/week; working pipeline within 6 weeks (by 2026-11-28). | Q-012 |
| C-10 | Shop output: A3 at 300 DPI (3508 × 4961 px). Publisher files: 300 DPI TIFF or PNG, sRGB, at the size each publisher specifies. | Q-010 |
| C-11 | Shop listings state "AI-assisted, generated from my original watercolors". | Q-013 |
| C-12 | Exact (pixel-identical) re-generation is a hard requirement; fallback if KC-07 fires: archived print masters + run records. | Q-018; KC-07 |
| C-13 | First end-to-end shop run (one LoRA, one A3 file) within 18 logged build hours. | KC-03 |

## Assumptions carried
<!-- optional -->
- A-001, A-012 (bigger labelled catalogue sells) — if false, KC-05 fires: no scaling, fall back to hand-painting best sellers.
- A-002, A-011 (style match, A3 quality) — if false, KC-02 / KC-06 fire: stop.
- A-003 (RTX 4070 can train and upscale locally in acceptable time) — if false, NFR-010 / NFR-021 move training to a rented GPU; if upscaling fails NFR-008, KC-06 decides.
- A-005 (AI draft + ≤ 30 min retouch is publisher-acceptable) — if false, M-06 / M-07 miss; no kill criterion is set for it. The owner decides at the KC-04 check whether publisher sets stay hand-painted.
- A-004, A-014, A-015 (publishers accept AI, character rights, consistency is the main criterion) — if false, KC-01 fires: publisher scope dropped.
- A-006 (character consistency feasible) — if false, KC-04 fires: drop the publisher path.
- A-008 (publisher demand fixed at 2 × 12 per quarter) — still unconfirmed (Q-021: today each publisher licenses one set of 12 per quarter; more not asked). Sizing basis: ≤ 22 shop designs/month as a ceiling. If publishers take more, shop volume drops and the pipeline is oversized, not undersized; the owner can add the question to the Q-014 letter.
- A-009 (build fits ~36 h) — if false, KC-03 fires: cut scope or stop.
- A-013 (exact re-generation achievable) — if false, KC-07 fires: C-12 fallback.

## Open questions
<!-- optional -->
| ID | Question | Blocks | Owner |
|---|---|---|---|
| Q-014 | Written confirmation from both publishers on AI-assisted sets (KC-01). | Stage 2 | owner |
| Q-015 | Shopify sales per design (baseline export). | First build hour (C-02) | owner |
| Q-016 | Ownership of set characters (e.g. "Pip the fox") and model-use rights. | Stage 2 | owner |
| Q-017 | Publishers' written acceptance criteria for a set. | M-07 detail | owner |

Answered in this phase (2026-10-17):

| ID | Question | Answer |
|---|---|---|
| Q-019 | Target owner time per published shop design (M-03)? | "≤ 30 min per design (Recommended)." |
| Q-020 | Is the publisher path (Stage 2) in this delivery, gated on KC-01? | "In scope, gated on KC-01 (Recommended)." |
| Q-021 | Does publisher demand stay at 2 × 12 per quarter, so ~22 of the ~30/month go to the shop (A-008)? | "I don't know yet — today each publisher licenses one set of 12 per quarter; I haven't asked about more." |
| Q-022 | Must/should/could cut for R-011, R-013, R-014? | "Keep as proposed (Recommended)." |
| Q-023 | Where is the owner established, and where do buyers mainly come from? | "EU member state, buyers mostly in the EU." |
| Q-024 | How are masters, run records, LoRAs and the license register backed up? | "External USB drive, kept away from the PC, updated weekly (Recommended)." |
| Q-025 | Generation and upscale time targets on the RTX 4070 (NFR-008)? | "≤ 60 s per candidate at base resolution and ≤ 10 min per A3 upscale; overnight batches allowed (Recommended)." |
| Q-026 | How long are rejected candidates kept? | "Delete after 90 days; their settings records are kept forever (Recommended)." |
| Q-027 | May the 42 paintings be uploaded to a cloud GPU host for training? | "Local first; cloud only if a local attempt fails NFR-010, deleting the pod and data after each run (Recommended) — I'm willing to rent a cloud GPU for training if needed, up to €30 per run." |
| Q-028 | Do any of the 42 training scans show publisher-set characters or publisher-commissioned art? (audit #1) | "None of them — the 42 scans are my own paintings and I hold all rights to them." |
| Q-029 | How is cloud spend capped in months with several training attempts? (audit #4) | "Hard cap: prepaid balance set to what is left of the €50 that month (Recommended) — €50/month total is my limit." |
| Q-030 | Which hand-painted comparator does M-04 / KC-05 use? (audit #5) | "Hand-painted listings' first 8 weeks after going live (Recommended)." |
| Q-031 | How does Stage 2 fit the ~36 h, 6-week build? (audit #6) | "Stage 2 gets its own 12 h, after KC-03 and KC-01 both pass; KC-04 moves to 2026-11-28 (Recommended)." |
