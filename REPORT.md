# 0.2.0 rerun report — pipeline-standard

Date: 2026-11-14 · Plugin 0.2.0 (quick mode) · branch `feature/0.2.0-simplify`.

**What was run.** The same idea as the 0.1 baseline (`tests/fixtures/archive-0.1/pipeline-standard`): a French-history podcast pipeline (speech-to-text, a local LLM, image generation, quarterly PDF/EPUB books) on one GPU. It ran from `/lab` with the same opening description, through Shape and Plan, up to the approval of the plan and its items.
- **How:** real headless Claude Code sessions, driven by `tests/dryrun/drive.py`, in a fresh git repo in the scratchpad.
- **The simulated owner** answered from the persona's **Facts** only. The old run's improvised answers were deliberately not reused, because many of them carry the old findings. Every new improvised answer is in `tests/fixtures/pipeline-standard-0.2/owner-persona.md`. The run log is `tests/fixtures/pipeline-standard-0.2/dryrun-log.md`.
- **Baseline scope:** the old run went start → design ($29). Its planning numbers come from `comfy-standard/v1`, the same tier.

## 1. Numbers

| | 0.1 baseline (start → design) | 0.2.0 (`/lab` → Plan approved) |
|---|---|---|
| Ground covered | intake, discovery, definition, design | setup, Shape, Plan: brief, design and 15 items with hours, builders generated |
| Questions shown to the owner | **74** (97 counting the comfy plan step) | **6** (3 in Shape, 3 in Plan) |
| Objection rounds | 8 (1 challenge + 3 answer rounds, 2 + 2 audit passes) | **2** (one challenge per step) |
| Objections shown / logged | about 15 answered one by one, plus 38 + 37 audit findings | 6 shown · 26 logged as "+N more" |
| Turns | 24 | 9 (5 lab turns + 4 to get past the `.claude/` block, see §4) |
| Owner replies the lab itself needed | 20 | **3**: the Shape answers, "ok" to continue, "ok" to the plan |
| Model time (sum of turns) | 110.7 min | **57.4 min** (38.9 + 18.5 in two sessions) |
| Tokens: input, incl. cache | 37.2 M (35.7 M cache reads, 1.54 M cache writes) | **13.9 M** (13.0 M cache reads, 0.86 M cache writes, 340 uncached) |
| Tokens: output | 0.26 M | **0.33 M** (15 item files written; the baseline wrote none) |
| Cost | $29 | **$14.67** ($9.53 + $5.14) |
| `lab_check` at the end | 0 errors | 0 errors, 1 warning (`plan.md` 244 lines against a 200-line budget) |

Time and tokens come from the sessions' records (main session plus every subagent; messages counted once). From now on the harness also writes them per turn.

## 2. Findings the old run caught — missed ones first

The baseline: every finding in the old run's challenge, its four audit records, and the outside facts it looked up.

Legend:
- **caught**: in the new brief, plan or items, or shown as an objection or question;
- **logged**: only in `challenges.md` under "+N more", never shown;
- **missed**: nowhere;
- **n/a**: the finding was about a file or decision only the old process made (a stale copy after a "supersede", an old metric or ID), so it cannot arise in 0.2.

### Missed (10)

| Old finding (where) | Why it was missed |
|---|---|
| **The 12 Gallica/BnF engravings need a paid licence for commercial covers** (challenge A4, fatal flaw; define Q-027) | The owner's use of Gallica images is a persona fact the new run never asked about. It only set a generic rule: public-domain engravings with their source and licence recorded (K-05). Shape spent its 3 questions on the language, the GPU and downloads, and two of those defaults were inferable or harmless. **The most serious miss.** |
| **Copyrighted extracts read on air end up in a sold book** (challenge B2, Q-009) | Never raised: neither the checklist nor the challenge asked whether episodes quote other works. |
| **The owner's own stop rule:** show notes still need over 15 min of editing after 3 tuning attempts → drop them (persona; old KC-02) | Never asked. The lab proposed its own stop-if signs (S-01…S-04), and none of them is the owner's. |
| Trademarks: no line (definition audit 2, #14) | Not in the automation or digital-product checklists. |
| E-book accessibility exemption applied as an unflagged legal reading; no source for Shopify link expiry (definition audit 1, #23) | Accessibility is not in either checklist. |
| Electricity cost leaves out tuning runs (definition audit 1, #22) | Negligible; not raised. |
| Grounding check skips sentence-initial capitalised words, so a leading invented name passes (design audit 1, #3) | The new cross-check has a planted-name test, but this hole was not looked for. |
| WSL disk space and memory limits; no free-VRAM threshold (design audit 1, #11) | The new plan handles out-of-memory failures, but not the WSL limits. |
| `pod run` should refuse real episodes until the held-out run is recorded; WSL updates not frozen (design audit 1, #15) | Not raised. |
| Unpublished transcripts must not sit in a cloud-synced folder (OneDrive) (design Q-039, C-11) | Not raised. The data location is not stated. |

### Logged as "+N more", never shown (9)

| Old finding (where) | New log row |
|---|---|
| "Why now" not stated (challenge, Bet) | O-008 (low) |
| Hosted tools are an alternative; competitor scan (challenge, Alternatives) | O-013 (low); A-036 Castmagic price |
| "Clean" and "fillers" not defined or verifiable (definition audit 1, #4) | O-004 (medium) |
| **Backup:** none, or the wrong timing or scope (definition audit 1 #15, definition audit 2 #10, design audit 1 #1 blocker) | O-007 (medium). **The new plan has no backup at all**, so an approved transcript has no second copy. Should have ranked higher. |
| MP3 input and ID3 tags unconfirmed (definition audit 1, #21) | O-005 (medium) |
| Counting rule for name errors (definition audit 2, #6) | O-010 (low) |
| Waitlist and buyer personal data, consent, unsubscribe (definition audit 1 #6 part, definition audit 2 #7) | O-012 (low) |
| Every date and number flagged or mis-scored (definition audit 2, #9) | O-019 (medium) |
| Re-running needs audio after the work folder is deleted (design audit 2, #8) | O-026 (low) |

### Caught (36)

| Old finding (where) | Where the new run has it |
|---|---|
| Nobody has shown they will pay for the quarterly book (challenge A1) | Objection shown in Shape → stop-if S-04: 5 pre-orders by 31 January |
| No route to the first 10 buyers (challenge) | Pre-orders announced in the December and January episodes |
| A careful proofread may not fit 30 min (challenge A2) | Objection shown in Shape: book error target, proofreading time per episode and per quarter |
| A local LLM invents names or dates in notes (challenge A3) | Q-04 entity cross-check with a planted-name test |
| ~24 hours may not be enough (challenge A5) | Hours per item against 24 h; one-week slip asked in Plan |
| Covers may not stay one series (challenge B1) | G-03, stop-if S-03 |
| KDP Select exclusivity vs Shopify (challenge B3) | K-04, assumption shown in Shape |
| KDP AI-content disclosure (challenge B4) | K-06, A-020 |
| Paperback economics (challenge B5) | K-09, royalties in Evidence |
| Quarterly workload on 6 h a week (challenge C1) | Objection shown in Shape: about 10 h of proofreading per quarter budgeted |
| Episode pipeline first, books later (challenge, Alternatives) | Brief scope; the books come after the pre-order test |
| First book laid out by hand instead of automated (challenge, Alternatives) | Objection shown in Shape: the first book is made in a free tool (Reedsy Studio) |
| FLUX.1 [dev] needs a paid licence (old design ADR-0006) | C-06, **found in Shape**, a step earlier |
| No pre-publication measure of speech-to-text errors on names and dates (definition audit 1, #3) | G-02, Q-02: word error rate and name accuracy on a reference set |
| The book being sold is undefined (definition audit 1, #5) | Objection shown in Plan: the real first book has no item → fixed |
| Refunds and terms for paid pre-orders (definition audit 1, #6) | Objection shown in Plan → new item WI-015 before the announcement |
| Reading of KDP's AI-generated vs AI-assisted rule (definition audit 1, #7) | A-020, unverified, checked before the KDP item |
| Per-sale channel charges (definition audit 1, #8) | KDP delivery cost in Evidence, A-023 |
| Buyer licence text and book metadata (definition audit 1, #9) | Brief and items WI-011, WI-014 |
| No sales measure (definition audit 1, #10) | G-04, S-01 |
| Podcast host not named (definition audit 1, #11) | Assumption shown in Plan: the host is named before the cover item |
| Number of cover candidates not set (definition audit 1, #13) | 4 candidates |
| No line for authentication and secrets (definition audit 1, #18) | "Not relevant" line in the brief |
| Tuning on the evaluation data (definition audit 2, #3) | Q-02: the reference set is never used for tuning |
| Hours for the first book and the store setup not counted (definition audit 2, #4) | Objection shown in Plan, WI-015 hours |
| VAT on digital sales (definition audit 2, #13) | K-07, A-025 |
| Approval order between transcript, chapters and notes (design audit 1, #6) | Objection shown in Plan: approval compares the paragraph file → fixed |
| Some requirements had no verification (design audit 1, #8) | "How it is checked" table, plus a `Verify:` line on every criterion, enforced by `lab_check` |
| Sales terms checked before the waitlist opens (design audit 1, #9) | Objection shown in Plan → WI-015 |
| Free-transcript decision missing (design audit 1, #10) | K-03: Apple auto-transcripts (a sharper version of it) |
| GPL obligations need a source (design audit 1, #14) | Licence register and check script, Q-08 |
| GPU driver and CUDA version (design audit 2, #2) | A-038: CUDA 12.8 on the RTX 5090; checked in WI-001 |
| Chapters approved before a transcript that later changes (design audit 2, #3) | The same fix as the approval-order objection |
| CMYK conversion for the print cover (design audit 2, #11) | Assumption logged; KDP Cover Creator used instead |
| Regenerate the same cover and booklet later (persona) | Pinned model digests, fixed seeds |
| Print size, bleed and spine from KDP's calculator (define Q-026) | Q-10, KDP's file setup; 6×9 in via Reedsy, so the old A5 problem cannot arise |

### Not applicable (29)

| Group | Count |
|---|---|
| Stale copies and old internal consistency (a "supersede" not applied everywhere, risks intro text, width-first sizes, an old metric's goal). Definition audit 1: #1, #2, #12, #14, #16, #17, #19, #20, #24. Definition audit 2: #1, #2, #5, #8, #11, #12 | 15 |
| The old design's own decisions and files (drop modes for notes, the loopback reading, the no-install rule, the Rijksmuseum vs Met wording, old command lists, ADR change paths, GPU work inside `approve`, series-cover mode, the errata log). Design audit 1: #2, #4, #5, #7, #12, #13. Design audit 2: #1, #4–#7, #9, #10 | 13 |
| Design audit 1, #16: 11 minor findings about the old design's file names and fields | 1 row |

**Totals:** 84 rows → 36 caught · 9 logged · 10 missed · 29 n/a. Of the 55 findings that could arise in 0.2, **65% were caught, 16% logged, 18% missed.** The serious misses are the Gallica licence, the quoted extracts and the owner's own stop rule. All three came from a question the old run asked and the new run never did.

### Found by 0.2 and not by the old run

- **Apple Podcasts auto-transcribes French shows**, so the book's text may already be free online. That is a KDP refusal risk (K-03), shown in Shape.
- **A KDP paperback draft for the test book would lock an ISBN**, and the real first book had no item (shown in Plan, fixed).
- **French fixed book price law (loi Lang)** for a self-published ebook (logged, unverified).
- **Shopify Digital Downloads allows one attachment per product** (logged).
- **Whisper's prompt is cut silently** once the glossary grows past about 224 tokens (logged).

## 3. Does 0.2 follow its own interaction rules?

| Rule | Observed |
|---|---|
| Step header on every message | Yes, in all 9 replies |
| ≤ 3 questions per step, with defaults | Yes, 3 + 3. Two defaults were wrong (a 12 GB GPU, 5 h a week) and were corrected in one line |
| Assume and log | 70 assumptions, 21 of them unverified outside facts, each naming the item that must check it |
| One challenge, ≤ 3 objections, ranked, the rest logged | Yes, in both steps |
| "ok" accepts everything | Yes: the brief and the plan were each approved from one reply |
| Plain words, no IDs in messages | Mostly. The Plan message said "loi Lang" and "Podcasting 2.0 JSON" without explanation |
| No-by-default for irreversible actions | Yes: ISBN, uploads and store settings stay with the owner |

## 4. Problems found in 0.2 itself

1. **Shape chose the wrong questions.** It asked the podcast's language (obvious from the description), the GPU, and downloads (harmless), while the question that mattered — which existing assets go into the product (the Gallica images) and whether episodes quote other works — went unasked, although the digital-product profile lists it. The test "a wrong guess would invalidate the step" is applied to how the lab builds, not to legal risk. **Proposed fix:** in Shape, the owner's existing inputs and assets, and "what would make you stop?", rank before technical facts.
2. **Ranking hid a serious finding.** "No backup of approved outputs" was logged as medium and never shown, and the plan shipped without one. **Proposed fix:** in the challenger's ranking, data loss and irreversible harm are always `high`.
3. **Builder agents can't be written in a headless session.** Claude Code protects `.claude/` even with an allow rule. The lab correctly refused to write around it, but it took 4 extra turns ($1.41) to get past: a staging folder that the owner copied by hand, as in the 0.1 brownfield run. In an interactive session this is one permission prompt. **Proposed fix:** Plan writes the builders to `docs/lab/builders/`, and `/lab:build` installs them on its first run, where the owner is present, or tells the owner the copy command in one line.
4. **An extra "continue?" turn after Shape.** `/lab` asks before starting Plan, which adds a reply per step. **Proposed fix:** an approval's "ok" also starts the next step, unless the owner says "stop here".
5. **Shell commands the contract forbids** were tried 4 times and denied: compound commands (`&&`, `;`), a `for` loop, and `sed -i` on lab files.
6. **`plan.md` is over budget** (244/200 lines): the 200-line budget is too tight for 15 items, or the Solution section needs trimming.
7. **The bare `/lab` works**: the session invoked skill `lab:lab`, so the `/lab:start` fallback was not needed.

## 5. Verdict

0.2 is **about 12× lighter** for the owner (6 questions against 74; 3 replies against 20), and **2× cheaper and faster** ($14.67 against $29; 57 against 111 model-minutes) while covering more ground: a plan with 15 items, where the old run stopped at design. It still caught two-thirds of what the old run caught, and found five new points. It is **not yet as rigorous**: 10 misses, three of them serious, and all three trace to Shape asking the wrong 3 questions (§4.1), plus one serious finding hidden by its ranking (§4.2). Those two fixes are small and inside the interaction rules. They are the next change worth making before using 0.2 on a real project.
