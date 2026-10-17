---
id: challenge
type: challenge
status: approved
version: 1.0
depends_on: [discovery]
last_updated: 2026-10-17
---

# Challenge — watercolor-lora-pipeline

<!-- Written by the discover skill from the idea-challenger report. Each finding gets the owner's response. -->

## Bet
- **Who has the problem:** the owner — a solo watercolor illustrator selling printables on Shopify and licensing sets to two small publishers ([intake](../00-intake/intake.md#description)).
- **What it costs today:** not established. Hand-painting caps output at ~8/month; shop revenue is unknown (Q-015); publisher revenue is ~€800/quarter for 2 × 12 images (Q-008), which already matches the ~8/month output. No evidence of unmet demand.
- **Why now:** inferred — the owner wants ~30/month and paints ~8 (intake).
- **Why this solution:** a local ComfyUI pipeline with a style LoRA on 42 owned scans (Q-007, Q-009), on an already-owned RTX 4070 12 GB (Q-006), at near-zero compute cost (Q-011).

The pipeline adds no publisher revenue unless publishers buy more sets (A-008): on that side it only saves painting time, while putting the only verified revenue (~€3,200/year, 4 × €800, Q-008) at contractual risk. All revenue upside depends on a shop whose sales have never been measured.

## Riskiest assumptions
| Assumption | Why it may be false | Cheapest test | Owner response |
|---|---|---|---|
| (1) A-001 — more designs → proportionally more shop sales (low; Q-008, Q-015 open) | An own-domain Shopify store is not a marketplace: more listings do not create traffic the owner is not already driving; no baseline exists (Q-015). | ~1 h: export Shopify sales per design for the last 12 months; if a few designs bring most sales, catalogue size is not the lever. | **Test it first** (2026-10-17): sales-per-design export before any build hours; KC-05 later. |
| (2) A-004 / A-014 — both contracts allow AI-assisted work and model use of characters like "Pip the fox" (Q-004, Q-016) | One contract has "something about disclosure" (Q-004); character ownership unknown (Q-016); children's-book licensing usually carries originality / ownership warranties (unverified for these contracts). | Re-read both contracts, then one written question to each publisher on AI use and character ownership — days, €0. | **Test it first** (2026-10-17). Owner re-read the contracts: "Publisher A's contract requires written disclosure of any AI-generated content and their approval before delivery; Publisher B's contract is silent. I haven't asked either publisher anything in writing yet." → KC-01; character ownership (Q-016) still unchecked. |
| (3) A-002 + A-011 — 6/10 generations shop-ready with no retouching, and holding up at A3 3508 × 4961 px (Q-005, Q-010) | ~1 MP → A3 is ~4–5× upscaling; paws, eyes and pigment blooms show artifacts; upscalers smooth or invent paper texture; shop pieces get no human fix. | One LoRA run (local or one ≤ €30 cloud run); 20 held-out prompts blind-mixed with 10 real scans; 3 physical A3 proofs. | **Test it first, with the owner's own stop condition** (2026-10-17): "my stop condition is 3 LoRA training attempts, not 2: if after 3 attempts fewer than 6 of 10 test images match my style (my judgment), I stop and keep painting by hand." → KC-02 (revised); A3 proofs → KC-06. |
| (4) A-006 — one character stays consistent across 12 images (intake, Q-017) | Each set brings a new character; the style LoRA learns style from 42 paintings, not this character, and no images of the character exist before the set is drawn; consistency is the publishers' main criterion (Q-017). | One 12-image set of a single new character, scored against a written checklist. | **Test it first, once the contracts are cleared in writing** (2026-10-17) → KC-04. |
| (5) A-009 — build fits ~36 h at 6 h/week × 6 weeks (Q-012) | 36 h must cover LoRA training, character consistency, A3 upscaling and a pinned reproducible Windows setup (Q-018); running then needs curation (~37 generations → 22 shop pieces), 8 × 30 min retouch (Q-005) and manual listings (automation out of scope, Q-001) in the same evenings. | Log hours; hard checkpoint of one end-to-end run by week 3. | **Test it first** (2026-10-17): log hours; KC-03; time curation and listing per piece during the shop test. |

## Fatal-flaw candidates
| Flaw | Evidence | Owner response |
|---|---|---|
| (6) Copyright in fully generated shop pieces — USCO: prompts alone do not create authorship; no-retouch shop pieces (Q-005) may be unprotectable in the US and freely copyable. EU position and the owner's jurisdiction unverified. | Q-005; [USCO Part 2](https://copyright.gov/newsnet/2025/1060.html); [Katten](https://quickreads.ext.katten.com/post/102jxv0/two-takeaways-from-the-u-s-copyright-offices-jan-2025-report-on-ai-created-wor) | **Accept the risk for the 15-listing test only, then decide** (2026-10-17) → RISK, reviewed at the end of the shop test. |
| (7) Publisher contract breach — if either contract warrants original human-authored work, or the publisher owns "Pip", AI drafts could breach it; ~€3,200/year of verified revenue exposed. | Q-004, Q-008, Q-016; owner re-read 2026-10-17: Publisher A requires written disclosure of AI-generated content and approval before delivery; Publisher B is silent | **Test it first** (2026-10-17) — same response as (2): publisher work waits for written confirmation (KC-01). |
| (8) Base-model license — FLUX.1 [dev] weights run locally are under a non-commercial license; sources disagree on commercial use of outputs without BFL's paid self-serve license (price unverified). The chosen model's license must be recorded before first commercial use. | [license text](https://scancode-licensedb.aboutcode.org/flux-1-nc.html); [Replicate readme](https://replicate.com/alexgenovese/flux-outpainting/readme); [BFL help](https://help.bfl.ai/articles/9272590838-self-serve-dev-license-overview-pricing) | **Constrain the idea** (2026-10-17): only base models whose license explicitly allows commercial use of locally generated outputs, license recorded before first commercial use — "I want to sell the outputs and license them to publishers." → constraint candidate for the brief. |
| (9) Unknown revenue-side unit economics — compute is cheap (Q-011), publisher rate ~€33/image (€400 / 12, Q-008), but shop revenue per design is unknown (Q-015), so the value of ~22 extra designs/month cannot be computed. | Q-008, Q-011, Q-015 | **Test it first** (2026-10-17) — same response as (1): sales-per-design export before build. |
| (10) Owner capacity — all 6 h/week go to the build for 6 weeks; afterwards running at 30/month competes with painting and manual listing in the same evenings; listing time per design unverified. | Q-012, Q-001, Q-005 | **Test it first** (2026-10-17) — same response as (5). |
| (11) Exact re-generation may be unachievable and unnecessary — same-seed reproducibility depends on noise device, attention backend and PyTorch version (sources inconclusive); reprints need the archived master file, not a re-generation. | Q-018; [comfyui-wiki](https://comfyui-wiki.com/faq/why-different-images-from-a1111); [SimpleTuner #409](https://github.com/bghira/SimpleTuner/issues/409) | **Test it first — keep as hard requirement** (2026-10-17): "I must be able to re-generate exactly the same image later (reprints, publisher corrections), so keep it as a hard requirement and prove it early." → KC-07 (proposed). |
| (12) Buyer reaction to AI labelling — nursery-art buyers and children's publishers may react badly to "AI-assisted" listings; untested. | Q-013, A-012; unverified | **Test it first** (2026-10-17): KC-05 compares labelled listings with hand-painted ones; buyer comments and complaints recorded during the shop test. |

## Alternatives considered
<!-- Always includes "don't build" and "buy / use existing". -->
| Alternative | Better when | Owner response |
|---|---|---|
| Don't build — keep painting 8/month; spend the 36 h on the shop's best sellers | The Q-015 export shows sales concentrated in a few designs, or a contract forbids AI. | Not chosen (owner chose "Shop-only test first", 2026-10-17); remains the fallback if KC-02/KC-05 fire. |
| Buy / use existing — a hosted style-training service instead of a local pipeline (no specific tool verified) | Exact re-generation is dropped (Q-018) and the output license is acceptable; removes the 36 h build risk. | Not chosen (owner chose "Shop-only test first", 2026-10-17). |
| Narrower 1 — shop-only test: one style LoRA + A3 upscale, 15 listings, 8 weeks of sales; no character consistency, no publisher path | Always, as the first step: tests A-001, A-002, A-011, A-012 for about half the build. | **Chosen** — "Shop-only test first (Recommended)" (2026-10-17); character consistency and publisher work only after the contracts are cleared in writing. |
| Narrower 2 — publisher time-saver: AI only for sketches/composition, final art hand-painted | Contracts require human-authored art but allow tools in the process; keeps the €3,200/year safe. | Not chosen for now (owner chose "Test it first" on the contracts over this option, 2026-10-17). |

## Kill criteria
| ID | Kill criterion (measurable) | Tests assumption | Check by |
|---|---|---|---|
| KC-01 | Either publisher has not confirmed in writing that AI-assisted sets and model use of the set character are acceptable (Publisher A: its contractual written approval), or a contract forbids it → drop the publisher scope; publisher sets stay hand-painted. | A-004, A-014 | 2026-10-31 |
| KC-02 | After 3 LoRA training attempts, fewer than 6 of 10 test images (prompts not used in tuning) match the owner's style, by the owner's judgment → stop and keep painting by hand. (Owner's revision of the challenger's 12-of-20 / 2-run version.) | A-002 | 2026-11-14 |
| KC-03 | No end-to-end shop run (one LoRA, one A3 file) within 18 logged build hours → cut scope or stop. (Character set removed: shop-only first.) | A-009 | 2026-11-07 |
| KC-04 | Fewer than 10 of 12 images of one character pass a written consistency checklist after 2 iterations → drop character consistency and the publisher path. Starts only once KC-01 has passed. | A-006 | 2026-11-21 |
| KC-05 | 15 AI-assisted listings sell fewer units per listing than the median hand-painted listing over the same 8 weeks → do not scale to 30/month. | A-001, A-012 | 8 weeks after the 15 listings go live |
| KC-06 | Any of 3 physical A3 proofs is judged by the owner worse than an A3 print of a hand-painted scan → stop. (Split out of the challenger's KC-02.) | A-011 | 2026-11-14 |
| KC-07 | A recorded approved image re-generated after a PC restart and after a ComfyUI update is not pixel-identical → the hard requirement fails; fall back to archived print masters + run records. | A-013 | 2026-11-07 |

All seven kept by the owner (2026-10-17): "2a. Keep KC-01, KC-02, KC-03, KC-04. 2b. Keep KC-05, KC-06, KC-07." KC-02 is the owner's revision of the challenger's version; KC-03/KC-04 are adjusted for the shop-only-first scope; KC-06/KC-07 come from the owner's responses to findings (3) and (11).


## Recommendation
<!-- Challenger's verdict (go / go-with-conditions / no-go) and the conditions. The owner decides at the gate. -->
**Challenger verdict: go-with-conditions.**
1. Publisher-set work waits until Q-014 and Q-016 are answered in writing by both publishers.
2. The Q-015 sales baseline is pulled before any build hours are spent.
3. The first build step is the shop-only test, and the owner accepts the kill criteria with their dates.
4. Q-018 (exact re-generation) is reconsidered before reproducibility work is scoped.

Deciding issue: the pipeline adds no publisher revenue but carries the legal risk, and the shop upside has never been measured.

Sources: [USCO Part 2](https://copyright.gov/newsnet/2025/1060.html) · [Katten](https://quickreads.ext.katten.com/post/102jxv0/two-takeaways-from-the-u-s-copyright-offices-jan-2025-report-on-ai-created-wor) · [Akin Gump](https://www.akingump.com/en/insights/ai-law-and-regulation-tracker/us-copyright-office-releases-part-2-of-ai-report) · [FLUX.1 [dev] NC license](https://scancode-licensedb.aboutcode.org/flux-1-nc.html) · [Replicate readme](https://replicate.com/alexgenovese/flux-outpainting/readme) · [BFL self-serve license](https://help.bfl.ai/articles/9272590838-self-serve-dev-license-overview-pricing) · [comfyui-wiki](https://comfyui-wiki.com/faq/why-different-images-from-a1111) · [SimpleTuner #409](https://github.com/bghira/SimpleTuner/issues/409)
