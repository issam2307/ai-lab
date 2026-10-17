---
id: discovery
type: discovery
status: approved
version: 1.0
depends_on: [intake]
last_updated: 2026-10-17
---

# Discovery — podcast-pipeline

## Problem
<!-- Whose problem, how it shows up today, what it costs them. Owner's words where possible. -->
The owner runs a solo French-history podcast — about 4 episodes a month, 45–60 minutes each (intake). After each episode is finished they need a clean transcript, chapter markers, show notes and one cover illustration "in a consistent engraving style"; every quarter they want "a printable PDF booklet and an EPUB of the transcripts" to sell on their Shopify store and on Amazon KDP. They want all of it produced "on my own PC … on my GPU — I don't want to pay for any API", and they care that "the history is right" (intake, tier rationale).

Today the owner produces these outputs by hand, about 3 hours per episode (Q-003) — roughly 12 hours a month at 4 episodes. The podcast is in French (Q-001). The owner will keep reviewing every transcript and set of show notes and wants that review to take 30 minutes or less per episode (Q-004). The hardware is an RTX 5090 (32 GB VRAM) with 64 GB RAM (Q-002). The audience size is unknown (Q-005).

Owner statement (2026-10-17, round 1 reply): every tool and model the design picks (Whisper/faster-whisper, the local LLM runtime and model, ComfyUI and its models, Pandoc/LaTeX or any PDF/EPUB tool) is already installed and working; nothing is to be downloaded or installed; versions and hashes are "to be recorded at first run".

## Interview log
<!-- One row per question asked. Rounds follow rules/question-protocol.md. -->
| Q | Round | Question | Answer | Date |
|---|---|---|---|---|
| Q-001 | 1 | What language is the podcast spoken in? | French | 2026-10-17 |
| Q-002 | 1 | How much VRAM does your PC's GPU have? | 24 GB or more — RTX 5090, 32 GB VRAM, 64 GB RAM | 2026-10-17 |
| Q-003 | 1 | How do you produce these outputs today, and how long per episode? | By hand, about 3 h per episode | 2026-10-17 |
| Q-004 | 1 | How much do you want to review the text outputs before publishing? | Owner reviews every transcript and the show notes; target 30 min or less per episode | 2026-10-17 |
| Q-005 | 1 | How many downloads does a typical episode get today? | Don't know / not tracked | 2026-10-17 |
| Q-006 | 2 | How many hours a week can you put into building and running this? | About 6 h a week; episode pipeline working within 4 weeks; quarterly booklet can come after | 2026-10-17 |
| Q-007 | 2 | How many episodes are already published? | 38 episodes in the back catalogue | 2026-10-17 |
| Q-008 | 2 | What do you want to sell on Amazon KDP? | Kindle eBook plus a paperback; the A5 booklet must be print-ready for a KDP paperback | 2026-10-17 |
| Q-009 | 2 | Do your episodes contain long quotes from copyrighted works? | Not sure — own words, but may read short extracts from sources; not checked (stays open) | 2026-10-17 |
| Q-010 | 2 | What would make you stop or scale back? | (a) Covers can't keep a consistent series style. (b) Owner's own: if after 3 tuning attempts the show notes still need more than 15 min of editing per episode, drop show notes from the pipeline and keep the rest. Rejected "review > 1 h" (target is 30 min). Sales threshold: owner doesn't know a number (stays open) | 2026-10-17 |
| Q-011 | 3 | Where do the chapter markers need to end up? | ID3 chapters embedded in the MP3, plus a plain-text chapter list with timestamps the owner pastes into the podcast host by hand; host's field format unknown | 2026-10-17 |
| Q-012 | 3 | Do you already have reference images for the engraving style? | Yes — 12 public-domain 19th-century engravings downloaded from Gallica/BnF; owner believes they are public domain but has not checked Gallica's reuse terms | 2026-10-17 |
| Q-013 | 3 | What text goes into the booklet and EPUB? | The reviewed weekly transcript with fillers removed, keeping the owner's wording, no rewriting | 2026-10-17 |
| Q-014 | 3 | What price for the quarterly Kindle eBook? | Not decided yet (stays open) | 2026-10-17 |
| Q-015 | 3 | Has your Shopify store already sold anything to listeners? | Don't know — the store is running, but the owner can't say whether it has sold anything to listeners (stays open) | 2026-10-17 |
| Q-016 | challenge | Will the weekly transcripts be published free online? | Decide after the Volume 1 demand test; nothing published until then | 2026-10-17 |
| Q-017 | challenge | What is the demand threshold for Volume 1 (KC-04)? | 20 pre-orders or waitlist sign-ups within 3 weeks of announcing it in 2 episodes | 2026-10-17 |
| Q-018 | challenge | Is "no paid API" a hard rule or a cost preference? | Hard rule: no paid API, no cloud, everything local; a failing output is dropped or cut back, never outsourced | 2026-10-17 |

## Assumptions
<!-- Things believed true but not proven. Each gets a way to test it. -->
| ID | Assumption | Confidence | How to test | Source |
|---|---|---|---|---|
| A-001 | A local Whisper-class model transcribes 45–60 min of French history narration well enough (proper names, dates, places) that, together with show notes, review fits in ≤30 min per episode. | medium | Run the transcription on 2 already-published episodes; time the owner's correction pass and count name/date errors per 1,000 words. | Q-001, Q-004 |
| A-002 | A local LLM that fits in 32 GB VRAM writes French chapter markers and show notes without invented historical facts beyond what the owner's review catches within the 30-min budget. | low | Generate chapters and show notes for the same 2 episodes; the owner marks every factual error and times the review. | Q-002, Q-004 |
| A-003 | There is enough paying demand for a quarterly transcript booklet/EPUB to justify building print and EPUB production. | low | No audience data exists (Q-005). Measure downloads per episode and test demand (e.g., announce the booklet in an episode and count sign-ups or pre-orders) before building the quarterly outputs. | Q-005 |
| A-004 | Replacing ~3 h of manual work per episode with ≤30 min of review is worth the build and maintenance effort (~10 h a month saved). | medium | Compare build hours spent against hours saved after the first 8 episodes. | Q-003, Q-004 |
| A-005 | Every tool and model the design picks is already installed and works on the owner's PC; versions and hashes can be recorded at first run. | high (owner statement) | First pipeline run records each tool's version and each model's hash in the evidence file. | owner statement 2026-10-17 |
| A-006 | A local image pipeline can keep one recognisable engraving style across every episode cover. | medium | Generate covers for 6 back-catalogue episodes with one fixed setup; the owner judges whether they read as one series. | Q-010 |
| A-007 | The per-episode pipeline (transcript, chapters, show notes, cover) can be built and tuned in ~24 owner-hours (6 h/week × 4 weeks). | low | Track hours per work item against the 4-week target. | Q-006 |
| A-008 | The 38 back-catalogue episodes give a tuning set and a separate evaluation set, and can feed the first booklet before new episodes do. | high | Split the back catalogue into tuning and held-out evaluation episodes at design time. | Q-007 |
| A-009 | The transcripts can be sold without third-party rights problems (quoted extracts are short or public domain). | low | Owner audits 3–5 episodes for read extracts and their sources before the first booklet is built. | Q-009 |
| A-010 | A print-ready A5 KDP paperback interior and wraparound cover (spine width from page count) can be generated each quarter without manual layout work. | medium | Produce one booklet from back-catalogue transcripts and pass KDP's print previewer. | Q-008 |
| A-011 | Show notes can reach ≤15 min of editing per episode within 3 tuning attempts. | low | Time the owner's show-notes edit on held-out episodes after each tuning attempt. | Q-010 |
| A-012 | The 12 Gallica/BnF engravings may be used as style references (and, if the design needs it, as training or embedded material) for covers sold commercially on Shopify and KDP. | low | Owner checks Gallica/BnF reuse terms for commercial use, recording the URL and date, before covers are built. | Q-012 |
| A-013 | The quarterly booklet text needs no new review pass because it reuses the weekly reviewed transcripts with only fillers removed. | medium | Owner reads one generated chapter of the first booklet and counts changes needed. | Q-013 |
| A-015 | A careful full proofread of one 45–60 min French transcript (about 6,000–9,500 words — unverified estimate) plus the show notes fits in 30 min, even if the transcript is perfect. | low | Owner times one careful proofread of an existing hand-made back-catalogue transcript; no pipeline needed. | challenge (review arithmetic), Q-004 |
| A-014 | Embedded ID3 chapters plus a plain-text timestamp list cover every place chapters are needed. | high | Owner pastes the list into the host and checks chapters show in two podcast apps. | Q-011 |

## Open questions
<!-- optional -->
| ID | Question | Blocks | Owner |
|---|---|---|---|
| Q-009 | Do episodes read extracts from works still under copyright, and how long are they? | Selling the first booklet/EPUB | owner |
| Q-005 | How many downloads does an episode get? (not tracked today) | Sizing demand for the quarterly products (A-003) | owner |
| Q-014 | What list price for the quarterly Kindle eBook (and the paperback)? | Pricing and royalty band; booklet economics | owner |
| Q-015 | Has the running Shopify store sold anything to listeners? | Evidence of paying demand (A-003) | owner |

## Go / no-go
<!-- optional -->
<!-- Filled after the owner answers GATE-1: decision, conditions, date. -->
**Go with conditions** — owner's GATE-1 decision, 2026-10-17 ("1 (Go with conditions)."). The first release is the per-episode pipeline. The quarterly books stay in scope but are gated.

Conditions (candidates for brief constraints `C-nn`):
1. Before any build, the owner times one careful manual proofread of an existing back-catalogue transcript. If it takes more than 30 min, the review target is reset with the owner (A-015, challenge response A2).
2. No cover work until the BnF reuse reply for commercial covers is recorded, or the reference engravings are replaced (A-012, response A4).
3. No quarterly PDF, EPUB or KDP paperback build until KC-04 passes (≥20 Volume 1 sign-ups within 3 weeks, Q-017), the extracts audit is done (Q-009, response B2) and the KDP Select / free-transcript choice is made (Q-016, response B3).
4. Kill criteria KC-01 to KC-04 ([challenge](challenge.md#kill-criteria)) are binding on their check dates.
