---
id: discovery
type: discovery
status: approved
version: 1.0
depends_on: [intake]
last_updated: 2026-10-16
---

# Discovery — PaperNest Listing Drafter

## Problem
<!-- Whose problem, how it shows up today, what it costs them. Owner's words where possible. -->
The owner runs the Etsy shop PaperNest Studio, selling printable planners and worksheets as PDF downloads. Every new product needs a title, exactly 13 tags, a description, and an ordering of the mockup images. In the owner's words this "takes me about 45 minutes per listing" (intake). The owner wants a small tool that reads a product folder and drafts the listing text, so they "just review and paste it" — the owner stays the one who publishes on Etsy.

**Scope after the challenge (owner, 2026-10-16):** v1 drafts text only — title, 13 tags, description; the owner keeps ordering mockup images by hand (Q-006). Building is conditional: a no-build chat project with the style file is tried first on 3 real listings, and the tool is built only if that baseline misses the 10-minute review target for a reason a local script fixes.

**Build decision rule (owner, 2026-10-16):** 10 min is the only threshold. The timer covers *text review only*; image ordering is logged separately (and timed once now, to split the 45-min baseline). A baseline median above 10 min allows a build only if the main edit cause is on the script-fixable list written *before* the baseline (at least: tag count/length errors; re-attaching files or pasting notes each time). Before the baseline, the owner reads Etsy's Creativity Standards and seller policy on AI and notes what applies (A-006).

## Interview log
<!-- One row per question asked. Rounds follow rules/question-protocol.md. -->
| Q | Round | Question | Answer | Date |
|---|---|---|---|---|
| Q-001 | 1 | How many new listings per month now and at target? | About 10 new products a month | 2026-10-16 |
| Q-002 | 1 | What do you use today to write a listing? | Mostly by hand: copies the previous listing and edits it. Tried ChatGPT: "it works but it's tedious, I re-explain my shop style every time" | 2026-10-16 |
| Q-003 | 1 | Where do most of the 45 minutes go? | Keywords and the 13 tags (plus title) first; then adapting the description template | 2026-10-16 |
| Q-004 | 1 | What is in a product folder today? | PDF(s), 5–8 mockup JPGs, and a short notes.txt (what it is, target buyer, page count) | 2026-10-16 |
| Q-005 | 1 | What review time per listing counts as success? | 10 minutes or less per listing (from 45) | 2026-10-16 |
| Q-007 | 2 | Where should tag and keyword ideas come from in v1? | From notes.txt plus past listings only — no SEO-tool export, no live keyword data | 2026-10-16 |
| Q-008 | 2 | Maximum monthly running cost (AI usage, subscriptions)? | Up to about €20/month | 2026-10-16 |
| Q-009 | 2 | Comfort running a small program from a terminal? | Comfortable (commands, Python packages, API key); Windows with WSL | 2026-10-16 |
| Q-010 | 2 | How can the tool learn the shop style? | Owner will copy 3–5 best listings (title, tags, description) into a file, plus the description template | 2026-10-16 |
| Q-006 | 3 | Should v1 also order the mockup images, or only draft text? | Text only (title, 13 tags, description); owner keeps ordering images by hand — challenge response 4 | 2026-10-16 |
| Q-011 | 3 | Question budget (Lite 12) reached — how to handle the challenger's optional questions? | Record them as open questions (Q-012–Q-014) for /ai-lab:define; ask only mandatory items from here | 2026-10-16 |

## Assumptions
<!-- Things believed true but not proven. Each gets a way to test it. -->
| ID | Assumption | Confidence | How to test | Source |
|---|---|---|---|---|
| A-001 | Drafted title + 13 tags + description (text only — images ordered by hand, Q-006) are good enough that the owner's review takes ≤ 10 min per listing | medium | Owner times every review: the 3-product pilot and the first 10 real listings | Q-003, Q-005, Q-006 |
| A-002 | Useful Etsy tags and titles can be drafted without live search-volume data, from notes.txt plus the shop's past listings | low | Compare drafted tags against the owner's own tags for 3 past products; count tags the owner keeps unchanged | Q-003 |
| A-003 | The shop style can be captured once (past listings + description template) so it never has to be re-explained per listing | medium | Generate 3 drafts from one fixed style input; owner rates whether the style is right without edits | Q-002 |
| A-004 | notes.txt (± the product PDF) is present and rich enough in every product folder to drive the draft | medium | Check the last 10 product folders for a notes.txt with what / buyer / page count; in the baseline, attach the PDF on 1 of 3 listings and compare description edits | Q-004, challenge |
| A-005 | Saving ~35 min × ~10 listings ≈ 6 h/month justifies the build effort and the running cost | medium | Compare to build hours and monthly cost once both are known (round 2, define) | Q-001, Q-005 |
| A-006 | Etsy's rules allow listing text drafted with AI when the owner reviews and pastes it by hand | low | Owner reads Etsy's Creativity Standards and seller policy on AI before the baseline and notes what applies (unverified so far — challenger got HTTP 403) | intake, challenge |
| A-007 | 3–5 example listings plus the description template are enough style reference for consistent drafts | medium | Same pilot as A-003; owner flags style edits per draft | Q-010 |
| A-008 | Drafting ~10 listings/month (text only, no image input — Q-006) with a hosted AI model stays well under €20/month | medium | Measure tokens per draft in the pilot; price against the chosen model's current rates in /ai-lab:define | Q-001, Q-008 |
| A-009 | If the no-build chat project misses 10 min, the main cause is one a local script fixes (tag format, file/notes friction) rather than draft quality | low | Pre-written script-fixable list; log the main edit cause for each baseline listing | challenge (second pass) |

## Open questions
<!-- optional -->
| ID | Question | Blocks | Owner |
|---|---|---|---|
| Q-012 | Has the owner tried Etsy's Writing Assistant / Title Suggestions in Shop Manager, and were they good enough? | brief alternatives section | owner — /ai-lab:define |
| Q-013 | Target volume and "why now": does volume stay at ~10/month or grow to 20+? (doubling volume halves payback, A-005) | brief goals and metrics | owner — /ai-lab:define |
| Q-014 | If drafted tags stay weak, should v1 accept a pasted keyword list (relaxing Q-007)? | brief scope, only if KC on tags is borderline | owner — /ai-lab:define |

## Challenge
<!-- Lite tier only: the idea-challenger report summary and the owner's response. Standard/Full use challenge.md. -->
Challenger run 2026-10-16 (ai-lab:idea-challenger, mode discovery, Lite).

**Bet.** A solo seller publishing ~10 products/month (Q-001) loses ~7.5 h/month at ~45 min per listing, mostly on keywords, title and the 13 tags (Q-003). ChatGPT already "works" but the shop style must be re-explained each time (Q-002); the tool would hold that style and read the product folder. Core question: does this need custom code at all? "Why now" is unstated — no growth trigger (Q-001 gave one figure for now and target).

**Top assumptions attacked** (owner response recorded after each, from step 4):
1. A-002 — tags/title drafted well without keyword data. Biggest time sink (Q-003) is attacked with the weakest input (no keyword data by choice, Q-007; short notes.txt, Q-004). Test: 3-product pilot, count drafted tags kept unchanged. *Owner response (2026-10-16):* **test it first** — draft 3 already-published products and count the drafted tags kept unchanged.
2. Implicit — a custom tool beats a saved chat setup (Custom GPT / Claude Project holding the style file, Q-010), which removes the Q-002 pain with no build. Test: ~30 min setup, use it on the next 3 real listings, time the review. *Owner response (2026-10-16):* **test it first** — run the chat-project baseline on the next 3 real listings; build only if it misses 10 min for a reason a local script fixes.
3. A-001 — review ≤ 10 min. Fails if tags fail (review becomes keyword research again). Test: time reviews in the pilot. *Owner response (2026-10-16):* **test it first** — time every review, in the pilot and the first 10 real listings.
Also named: A-004 (notes.txt may lack keyword-bearing details; check last 10 folders) and A-006 (Etsy's AI disclosure rule found applies to items *created* with AI; no official rule found on AI-written listing text; Etsy's Creativity Standards page returned 403 — unverified). *Owner response to A-006 (2026-10-16):* **test it first** — owner reads Etsy's Creativity Standards and seller policy on AI before the baseline and notes what applies.

**Fatal-flaw candidates.**
- Redundancy — the no-build chat project, Etsy's own Writing Assistant / Title Suggestions (reported Sept 2025 by a secondary source, tags not mentioned, unconfirmed by Etsy) and paid tools such as BetterListing ($9.99/mo, title + 13 tags + description) may cover most of the value. *Owner response (2026-10-16):* **test it first** — same chat-project baseline as assumption 2.
- Payback — ~6 h/month saved (A-005) vs a build of "about two weeks or less" (intake); if that is 40–80 h, payback is 7–13 months vs ~0.5 h for the chat project. Build hours unverified. *Owner response (2026-10-16):* **accept the risk** — the baseline test decides whether anything is built, and a text-only script keeps the build small.
- Mockup ordering (Q-006) — needs vision input (tokens, complexity) for the smallest share of the 45 min. *Owner response (2026-10-16):* **change the idea** — v1 drafts text only; images ordered by hand.
- No concrete concern on platform terms (manual paste → no Etsy API), single dependency (model swappable) or owner capacity. Title ≤ 140 chars and 13 tags ≤ 20 chars each are checkable automatically.

**Alternatives.** Don't build (if drafts save < 15 min/listing) · Custom GPT / Claude Project with the style file — the default to beat · Etsy Writing Assistant / Title Suggestions or BetterListing (within the €20 budget, Q-008) · Narrow local script: text only, tags + title + description, format-rule checks — wins only if the chat project fails on manual file attachment or tag formatting.

**First-pass proposed kill criteria** (superseded by the owner-confirmed KC-01–KC-04 in Kill criteria):
- Pilot on 3 products: median drafted tags kept unchanged < 7 of 13 → stop (A-002), by 2026-10-23.
- Chat-project baseline gives median review ≤ 15 min → stop building, use the chat project (implicit assumption), by 2026-10-30.
- After the first 10 real listings drafted with the tool, median review > 10 min → stop (A-001, A-005), by 2026-12-18.
- AI usage > €20 in any month (A-008), at the first monthly invoice.

**Verdict: go-with-conditions** — (1) run the chat-project baseline and tag pilot first; build only if the baseline misses the 10-min target for a reason a local script fixes; (2) v1 is text only, no image ordering; (3) owner checks Etsy Creativity Standards to close A-006; (4) kill criteria recorded here.

**Second pass — changed idea (text only, conditional build), 2026-10-16.** Verdict: **go-with-conditions**. Narrowing to text and trying a no-build option first are judged right; remaining risk is in how the build decision is measured. Most likely outcome per the challenger: the free chat project suffices, or both paths fail on tags — either way nothing is built.
- Fatal-flaw candidate — **build gate contradicts itself**: build rule "baseline misses 10 min" (Problem) vs proposed kill criterion "baseline ≤ 15 min → stop building"; a 10–15 min median triggers both. *Owner response (2026-10-16):* **change the idea** — 10 min is the only threshold; above it, build only for a pre-listed script-fixable cause (see Problem).
- New implicit assumption — **a chat-project miss is script-fixable**. With text only, input is a short notes.txt (± PDF); a script calls the same kind of model, so bad tags (A-002) or style (A-003) fail equally. Script-fixable causes left: tag-format errors (13 tags, ≤ 20 chars) and copy-paste friction. Test: write the script-fixable causes down *before* the baseline; log the main edit cause per listing. *Owner response (2026-10-16):* **test it first** — write the script-fixable list now, before the baseline; log the main edit cause per baseline listing.
- New implicit assumption — **the 10-min target still means the same** now that image ordering is out of scope; the 45-min baseline included it. Test: time text review and image ordering separately. *Owner response (2026-10-16):* **change the idea** — timer covers text review only; image ordering logged separately and timed once now.
- A-002 refinement — pilot products must come from outside the 3–5 style-file listings, or the keep rate is inflated. *Owner response (2026-10-16):* **test it first** — built into KC-01 (pilot products outside the style file), confirmed by the owner.
- A-004 worse — with no image input, only notes.txt and possibly the PDF feed the description; whether v1 reads the PDF is undecided. Test: attach the PDF on 1 baseline listing, compare description edits. *Owner response (2026-10-16):* **test it first** — attach the PDF on 1 of the 3 baseline listings, compare description edits, decide in /ai-lab:define.
- Sample size — 3 listings, the first skewed by prompt tuning; proposed: use the median of listings 2–3.
- The baseline costs €0: ChatGPT Projects (with instructions, up to 5 files on Free) are on the free plan ([OpenAI help](https://help-lb.openai.com/en/articles/10169521-projects-in-chatgpt), [Engadget](https://engadget.com/ai/openai-rolls-out-chatgpt-projects-to-free-users-215027802.html)); Claude Projects on the free plan — sources disagree, unverified.
- Alternatives added: chat project + hand checklist for tag format; stop entirely if the tag pilot fails.
- Revised proposed kill criteria replace the first-pass ones (see Kill criteria once confirmed).

Sources: [TechCrunch — Etsy seller policy on generative AI, 2024](https://techcrunch.com/2024/07/09/etsy-new-seller-policy-2024-generative-ai) · [Etsy Creativity Standards](https://etsy.com/legal/creativity) (403, not read) · [retailboss.co — Etsy AI tools, Sept 2025](https://retailboss.co/etsy-powers-up-holiday-boom-ai-powered-tools-platform-surpasses-130-million-unique-listings/) · [AlternativeTo — BetterListing](https://alternativeto.net/software/betterlisting/about) · [Outfy — Etsy character limits](https://www.outfy.com/blog/etsy-character-limit/)

## Kill criteria
| ID | Kill criterion (measurable) | Tests assumption | Check by |
|---|---|---|---|
| KC-01 | Tag pilot: draft 3 already-published products **not** in the style file; median drafted tags kept unchanged < 7 of 13 → stop the project | A-002 | 2026-10-23 |
| KC-02 | Chat-project baseline on the next 3 real listings, median text-review time of listings 2–3: ≤ 10 min → do not build (keep the chat project); > 10 min but main edit cause not on the pre-written script-fixable list → do not build | A-001, A-009 | 2026-10-30 |
| KC-03 | If built: over the first 10 listings drafted with the tool, median text-review time not ≥ 5 min below the baseline median → retire the tool, return to the chat project | A-001, A-005 | 2026-12-18 |
| KC-04 | AI usage > €20 in any month → stop or switch to a cheaper setup | A-008 | first monthly invoice |

Owner confirmed all four on 2026-10-16 (multi-select, "Keep all four"); they replace the challenger's first-pass proposals.

## Go / no-go
<!-- optional -->
<!-- Filled after the owner answers GATE-1: decision, conditions, date. -->
**Decision: go-with-conditions** — GATE-1, 2026-10-16. Owner's words: "Agreed — I run the tests first."

Conditions (candidates for the brief's constraints, `C-nn` assigned in /ai-lab:define):
1. The chat-project baseline and the KC-01 tag pilot run before any build. A build happens only under KC-02: 10 min is the only threshold, the timer covers text review only, and the main edit cause must be on the script-fixable list written before the baseline.
2. v1 is text only (title, 13 tags, description) — no mockup-image ordering (Q-006).
3. Before the baseline, the owner reads Etsy's Creativity Standards and seller policy on AI and notes what applies (A-006).
4. The tag pilot uses products outside the style file; one baseline listing gets the PDF attached for comparison (A-004).
