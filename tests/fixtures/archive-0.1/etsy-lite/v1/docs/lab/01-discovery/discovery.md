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
The owner runs the Etsy shop **PaperNest Studio**, which sells printable planners and worksheets as PDF downloads. For each new product the owner writes a title, 13 tags and a description, and decides the order of the mockup images. In the owner's words this takes "about 45 minutes per listing" ([intake](../00-intake/intake.md#description)). The owner wants "a small tool that reads a product folder and drafts the listing text for me so I just review and paste it". The tool drafts only. The owner reviews every draft and pastes it into Etsy.

The owner publishes about 10 new products a month (Q-004), which is roughly 7.5 hours a month at 45 minutes each. The slowest part is the title and the 13 tags, which the owner calls "keyword guessing", followed by adapting a description template (Q-006). Today the owner copies the previous listing and edits it by hand. Pasting into ChatGPT worked, but it was tedious because the owner had to "re-explain my shop style every time" (Q-007). A product folder already holds the exported PDF(s), 5–8 mockup JPGs and a short `notes.txt` with the product, target buyer and page count (Q-005). The running-cost budget is up to €20 a month (Q-008).

The owner's target is **10 minutes or less per listing**, review and pasting included (Q-009). The AI suggests keywords from `notes.txt` and the owner's best past tags (Q-010). The shop style comes from a local style file the owner fills once, with no Etsy API (Q-011). The tool should be usable in about two weekends of the owner's time (Q-012). The owner stops if the average time is still above 10 minutes after 5 real listings, or if Etsy's rules on AI-written text put the shop at risk (Q-013).

## Interview log
<!-- One row per question asked. Rounds follow rules/question-protocol.md. -->
| Q | Round | Question | Answer | Date |
|---|---|---|---|---|
| Q-004 | 1 | How many new listings do you publish per month? | About 10 new products a month. | 2026-10-16 |
| Q-005 | 1 | What does a product folder contain today? | The exported PDF(s), 5–8 mockup JPGs, and a short `notes.txt` (what the product is, target buyer, page count). | 2026-10-16 |
| Q-006 | 1 | Which part of the 45 minutes takes the longest? | The title and the 13 tags take longest ("keyword guessing"); next is adapting my description template. | 2026-10-16 |
| Q-007 | 1 | What do you use today to write listings? | "Mostly I copy my previous listing and edit by hand. I tried pasting into ChatGPT — it works but it's tedious, I have to re-explain my shop style every time." | 2026-10-16 |
| Q-008 | 1 | What monthly running cost is acceptable? | Up to €20 a month. | 2026-10-16 |
| Q-009 | 2 | After the tool, how long may one listing take, including review and pasting? | 10 minutes or less — "that's my real target". | 2026-10-16 |
| Q-010 | 2 | Where should tag and title keywords come from? | The AI suggests them from `notes.txt` and the tags of the best past listings; the owner edits. | 2026-10-16 |
| Q-011 | 2 | How does the tool learn the shop style? | A local style file the owner fills once: description template + 3–5 best past listings. No Etsy API. | 2026-10-16 |
| Q-012 | 2 | When is it needed, and how much owner time is available? | Usable in about two weekends; a few hours a week from the owner. | 2026-10-16 |
| Q-013 | 2 | What result would make you stop? | (a) After 5 real listings the average time per listing is still above the 10-minute target; and (d) Etsy's rules on AI-written listing text would put the shop at risk. | 2026-10-16 |
| Q-014 | challenge | If Etsy requires disclosure of AI-written listing text, what do you do? | Disclose and continue; stop only if Etsy restricts or penalises AI-written listing text. | 2026-10-16 |
| Q-015 | challenge | Should the tool order the mockup images? | No — keep mockup ordering manual; the tool drafts title, tags and description only. | 2026-10-16 |

## Assumptions
<!-- Things believed true but not proven. Each gets a way to test it. -->
| ID | Assumption | Confidence | How to test | Source |
|---|---|---|---|---|
| A-001 | Volume stays near 10 new listings a month, so the tool can save several hours a month. | medium | Count the listings published in the last 3 months in Etsy Shop Manager. | Q-004 |
| A-002 | `notes.txt` + the PDF + the mockups hold enough information to draft a usable title, tags and description. | medium | Draft 3 already-published products from their folders only and compare with the live listings. | Q-005 |
| A-003 | The main gain over pasting into ChatGPT is not having to re-explain the shop style. A tool that stores the style once beats a saved chat setup (such as ChatGPT custom instructions or Projects, or Claude Projects). | low | Time one listing with a saved-style chat setup against the tool's draft. | Q-007 |
| A-004 | AI-suggested titles and tags, without real search-volume data, are at least as good as the owner's current keyword guessing. | low | For 5 listings, check the suggested tags against Etsy search-bar suggestions, or against an SEO tool if the owner has one. | Q-006 |
| A-005 | Drafting about 10 listings a month with an AI model stays well under €20 a month. | medium | Measure the actual cost per draft on the first 3 real runs. | Q-008 |
| A-006 | Ordering the mockup images is a small part of the 45 minutes and can stay manual. The owner chose to keep it manual (Q-015). | medium | Time each sub-step on the next listing (same test as KC-02). | Q-006, Q-015 |
| A-007 | Etsy's rules allow listing text that an AI drafts and the seller reviews and pastes in. Unverified; see Q-016 and KC-03. | low | Challenger research now; recheck at `/ai-lab:define` (platform terms). | profile automation checklist, Q-013 |
| A-008 | A draft good enough to review and paste in 10 minutes or less is reachable. That is a 78% cut from 45 minutes, so the owner may edit only lightly. | low | Time the review-and-paste of the first 5 real drafts. | Q-009 |
| A-009 | A one-time style file (template + 3–5 best listings) is enough to reproduce the shop's voice without re-explaining it. | medium | Owner rates the first 3 drafts "in my voice" or not. | Q-011 |
| A-010 | The owner can fill the style file and test it within about two weekends of a few hours each. | medium | Style file done and first draft produced by the end of weekend 1. | Q-012 |

## Open questions
<!-- optional -->
| ID | Question | Blocks | Owner |
|---|---|---|---|
| Q-016 | What do Etsy's official rules (Creativity Standards, House Rules, current listing form) say about AI-written listing text, and does a January 2026 AI checkbox exist? The challenger could not read the official page (403). | the build (KC-03); platform-terms NFR in the brief | owner (logged in to Etsy), before the build starts |

## Challenge
<!-- Lite tier only: the idea-challenger report summary and the owner's response. Standard/Full use challenge.md. -->
Report from `ai-lab:idea-challenger`, mode discovery, 2026-10-16. Owner responses are added after each finding.

**Bet.** One user (the owner) loses about 45 minutes × 10 listings a month, roughly 7.5 hours (Q-004). A stored style file plus a drafting tool would remove the "re-explain my shop style" step and bring each listing to 10 minutes or less (Q-007, Q-009, Q-011). No "why now" was given: the cost is a steady annoyance, not a deadline. The downside is small (about two weekends of work, nothing irreversible). The main risk is building a tool when a saved chat setup with no code already fixes the stated pain.

**Top 3 riskiest assumptions**
1. **A-003, a custom tool beats a saved-style chat setup.** A Claude or ChatGPT Project holding the style content removes exactly the pain named in Q-007, with no code. Test: run the next 2 real listings through such a Project and time them end to end. **Owner response (2026-10-16): test it first.** "Fair point — I'll test a saved Claude Project on my next 2 listings first." This becomes KC-01.
2. **A-008, 10 minutes or less is reachable.** The target includes review and pasting, and Etsy is entered by hand by design: PDF and 5–8 mockup uploads, image ordering, 13 tags, other fields. Nobody has timed these steps. If they alone take about 10 minutes, no draft quality can reach the target. Test: time the next listing by sub-step. **Owner response (2026-10-16): test it first.** The owner times the next listing by sub-step, then restates the target for the steps the tool can change. This becomes KC-02.
3. **A-004, AI keywords are as good as the owner's guesses.** A model with no search-volume data is also guessing, just faster. The time-only stop condition would hide weaker tags. Test: for 3 published listings, check the 13 generated tags in Etsy's search-bar autocomplete. **Owner response (2026-10-16): test it first.** This becomes KC-04 and adds a tag-quality check alongside time.

Also flagged: A-002 (a short `notes.txt` may not be enough; combine with the A-003 test) and A-007 (Etsy policy, see below).

**Fatal-flaw candidates**
- The 10-minute target may be capped by manual Etsy steps the tool never touches (Q-009, Q-011). See A-008.
- A free alternative (a saved chat Project) may already solve the main pain, which would make the build redundant (Q-007). See A-003.
- Etsy's policy on AI-written listing text. Secondary sources say Etsy's AI disclosure covers *items* created with AI, not listing text ([TechCrunch, 2024](https://techcrunch.com/2024/07/09/etsy-new-seller-policy-2024-generative-ai)). One source reports a January 2026 AI checkbox in the listing form, which could not be confirmed ([Nightjar](https://nightjar.so/help-desk/do-i-need-to-disclose-that-my-product-images-are-ai-generated-on-etsy-or-shopify)). Etsy's official Creativity Standards page returned 403, so the official position on AI-written listing text and the January 2026 checkbox are unverified (open question Q-016). **Owner response (2026-10-16): test it first, before the build starts** (KC-03). If Etsy only requires disclosure, the owner discloses and continues. The owner stops only if Etsy restricts or penalises AI-written listing text (Q-014).
- Cost per draft (reading 5–8 images × 10 listings a month) against €20 a month is unverified and likely fine; measure it under A-005. **Owner response (2026-10-16): accept the risk** and measure the cost on the first 3 runs (A-005).

Image ordering (A-006): the owner keeps mockup ordering manual, so the tool drafts the title, tags and description only (Q-015).

**Alternatives**
| Alternative | Better when |
|---|---|
| Don't build: keep copying the previous listing | The sub-step timing shows text is a small share of the 45 minutes. |
| Saved chat Project (Claude or ChatGPT) with the style file | 2 test listings take 10 minutes or less. The likely winner, with no build. |
| Buy an existing tool, e.g. ListsGenie (reported $8–40 a month, [AlternativeTo](https://alternativeto.net/software/listsgenie/about)) or ListingLoom (free tier, [AlternativeTo](https://alternativeto.net/software/listingloom/about/)). Vendor claims are unverified. | Etsy-specific formatting matters more than the owner's own voice, and the price fits under €20. |
| Narrower build: a prompt file plus one script that outputs title, tags and description only, with images kept manual | The chat Project test shows copying between chat and folder is the remaining friction. |

**Verdict: go-with-conditions.** (1) Run the saved chat Project test on 2 real listings first, and don't build if both take 10 minutes or less. (2) Time the next listing by sub-step and restate the 10-minute target on the steps the tool touches. (3) Confirm Etsy's official policy on AI-written listing text before the build starts.

## Kill criteria
<!-- Proposed by the challenger; the owner kept all five on 2026-10-16. -->
| ID | Kill criterion (measurable) | Tests assumption | Check by |
|---|---|---|---|
| KC-01 | Using a saved chat Project with the style file, 2 real listings each take 10 minutes or less end to end. If so, don't build; use the Project. | A-003 | End of week 1 (2026-10-23) |
| KC-02 | On the next listing, the timed non-text steps (uploads, image ordering, other fields) take 10 minutes or more. If so, restate the target before building, or stop. | A-008 | Next listing |
| KC-03 | Etsy's official rules (Creativity Standards, House Rules, current listing form) restrict or penalise AI-written listing text. If so, stop. A disclosure requirement alone does not trigger this (Q-014). | A-007 | Before the build starts |
| KC-04 | Fewer than half of the AI-suggested tags appear in Etsy search autocomplete on 3 test listings. If so, drop AI tag generation. | A-004 | End of week 1 (2026-10-23) |
| KC-05 | After 5 real listings with the tool, the average time per listing is above 10 minutes. If so, stop (Q-013a). | A-008, A-009 | 2–3 weeks after the tool is usable |

## Go / no-go
<!-- optional -->
<!-- Filled after the owner answers GATE-1: decision, conditions, date. -->
**Go with conditions** — GATE-1, 2026-10-16. Owner: "Agreed — I run the tests first."

Conditions (candidate constraints for the brief; `/ai-lab:define` assigns their `C-nn` IDs):
1. Run KC-01, the saved Claude Project test on the next 2 real listings, by 2026-10-23. If both take 10 minutes or less end to end, don't build; use the Project.
2. Run KC-02, timing the next listing by sub-step, and restate the 10-minute target for the steps the tool touches before building.
3. Settle Q-016 / KC-03, Etsy's official policy on AI-written listing text, before the build starts.
