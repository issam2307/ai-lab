---
id: challenge
type: challenge
status: approved
version: 1.0
depends_on: [discovery]
last_updated: 2026-10-17
---

# Challenge — podcast-pipeline

<!-- Written by the discover skill from the idea-challenger report. Each finding gets the owner's response. -->

## Bet
- **Who has the problem:** the owner, a solo French-history podcaster putting out about 4 episodes a month of 45–60 min, in French (intake, Q-001). The quarterly product also needs paying listeners, and their number has never been measured (Q-005).
- **What it costs today:** about 3 h of manual work per episode, so about 12 h a month (Q-003).
- **Why now:** not stated in any artifact. There is a 4-week target for the episode pipeline (Q-006) but no trigger behind it.
- **Why this solution:** the owner already has an RTX 5090 with 32 GB (Q-002), says the tools are installed (A-005) and wants "no paid API" (intake). Nothing records why a hosted tool costing about €13–39 a month (challenger's competitor scan, unverified prices) is worse than ~24 build hours plus upkeep.

There are two bets. The first is a time-saving episode pipeline. It is sound if the review target holds, because it pays back in about 3 months (A-004). The second is a quarterly paid book. Every input it depends on lacks evidence: audience size (Q-005), price (Q-014), past sales (Q-015) and the sales threshold (Q-010) are all unknown.

## Riskiest assumptions
| Assumption | Why it may be false | Cheapest test | Owner response |
|---|---|---|---|
| A-003: listeners will pay for a quarterly transcript book | Downloads aren't tracked (Q-005), past Shopify sales to listeners are unknown (Q-015) and there is no price (Q-014). It is also undecided whether the weekly transcripts will be free online; if they are, the book is a paid repackaging of free text. | Today: check Shopify order history (5 min). Within 2 weeks: announce a back-catalogue "Volume 1" in 2 episodes with a Shopify pre-order or waitlist page, and count sign-ups. | Test it first (A1, 2026-10-17): check Shopify order history, then run the Volume 1 pre-order/waitlist test before building any quarterly output (KC-04). |
| A-015: a full proofread of a transcript plus show notes fits in 30 min | This is arithmetic, not model quality. About 6,000–9,500 words at roughly 200–250 words a minute is 25–45 min of reading alone (all rates unverified estimates). | Owner times one careful proofread of an existing hand-made back-catalogue transcript (Q-007). 1 h, no pipeline. | Test it first (A2, 2026-10-17): owner times one proofread before any build; if over 30 min, the target is reset with the owner. |
| A-002 / A-011: a local LLM that fits in 32 GB writes French show notes without invented names or dates, with ≤15 min of editing | Made-up historical details are exactly the "history right" risk the owner gave as the reason for this tier (intake). The output reads fluently in French, so errors are hard to spot quickly. | Generate show notes for 2 held-out back-catalogue episodes; the owner marks every factual error and times the edit. | Test it first (A3, 2026-10-17): held-out show-notes test; owner's 15-min / 3-attempt rule applies (KC-02). |
| A-012: the 12 Gallica/BnF engravings can be used for commercially sold covers | Published sources quote Gallica's terms as non-commercial free reuse, with commercial reuse needing a paid licence. The live terms page returned 403 to the challenger, so the current wording is unverified. Whether "style reference only" counts as reuse is unverified. | Owner emails reutilisation@bnf.fr describing the planned use and records the reply. | Test it first (A4, 2026-10-17): email reutilisation@bnf.fr; no cover work until the BnF reply is recorded. |
| A-007: ~24 owner-hours is enough to build and tune the four per-episode outputs | The owner's own tests use up much of it: the 6-cover style test (A-006), 3 show-notes tuning rounds (A-011), held-out evaluation and ID3 chapters. A-005 rests on the owner's word alone, and any tool that doesn't work eats the budget. | Log hours per item in week 1. If more than 8 h go to setup and the first transcript, the 4-week target fails. | Test it first (A5, 2026-10-17): log hours per item in week 1; over 8 h on setup and first transcript → re-plan scope. |

## Fatal-flaw candidates
| Flaw | Evidence | Owner response |
|---|---|---|
| Gallica images may need a paid licence for commercial covers (same risk as A-012) | [Assemblée nationale QE 23878](https://www.assemblee-nationale.fr/dyn/14/questions/QANR5L14QE23878.pdf), [linuxfr summary of Gallica terms](https://linuxfr.org/users/pamputt/journaux/conditions-d-utilisation-des-contenus-de-gallica). Both from 2014; current terms unverified (403). Q-012. | Test it first (A4, 2026-10-17): same response as A-012 — no cover work until the BnF reply is recorded. |
| No route to the first 10 buyers (same risk as A-003) | The only channel is the owner's own audience, whose size is unknown (Q-005, Q-015). How a French-language niche book gets found on Amazon: unverified. | Test it first (A1, 2026-10-17): same response as A-003 — Volume 1 demand test before any quarterly output. |
| Covers can't keep one style across 80+ images (38 back-catalogue covers plus about 48 a year) | Q-007; the owner already made this a stop trigger (Q-010, A-006). | Test it first (B1, 2026-10-17): 6-cover style test with one fixed setup (KC-03). |
| Copyrighted extracts inside a sold transcript book | Owner "may read short extracts from sources; not checked" (Q-009). Whether French short-quotation law covers resale in a book: unverified, no legal position taken. | Test it first (B2, 2026-10-17): audit 3–5 episodes for read extracts and sources before the first booklet is built. |
| KDP Select would block selling the ebook on Shopify, and may conflict with free transcripts | Secondary sources say Select requires ebook exclusivity and limits outside samples to about 10%: [scribecount](https://scribecount.com/author-resource/publishing-a-book/kdp-select-the-complete-operational-guide), [justpublishingadvice](https://justpublishingadvice.com/amazon-changes-its-kdp-select-terms-without-notice/). The official terms page was not reached. This conflicts with the two-channel plan (intake). | Test it first (B3, 2026-10-17): confirm on KDP's official terms page before the first listing; record as a constraint for the brief. |
| KDP asks for disclosure of AI-generated covers; non-disclosure is reportedly enforced | [Authors Guild](https://authorsguild.org/news/amazons-new-disclosure-policy-for-ai-generated-book-content-is-a-welcome-first-step/), [scribecount](https://scribecount.com/author-resource/protecting-books/kdp-ai-content-policy-the-compliance-guide). Secondary sources; enforcement claims unverified. | Test it first (B4, 2026-10-17): read KDP's current AI-content policy; record the disclosure rule as a constraint for the brief. |
| Paperback economics are unknown | KDP EU black-ink printing at €0.75 + €0.012/page, royalties 50% or 60% by price ([KDP help](https://kdp.amazon.com/en_US/help/topic/G201834340)). One quarter ≈ 12 episodes ≈ 80–110k words ≈ 230–370 A5 pages (unverified estimate), so about €3.50–5.20 printing per copy. No price set (Q-014). | Test it first (B5, 2026-10-17): once a price is set and the first booklet is laid out, compute royalty minus print cost before listing; below the owner's margin → drop the paperback. |
| Quarterly workload on a 6 h/week budget | Each quarter needs a booklet check (A-013), a new spine width and KDP print previewer pass (A-010), and listings for 2 channels × 2 formats. None of it is costed in hours (Q-006). | Test it first (C1, 2026-10-17): time the full quarterly run (layout check, previewer, listings) on the first Volume 1 build; over the owner's hour limit → cut formats or channels. |

## Alternatives considered
<!-- Always includes "don't build" and "buy / use existing". -->
| Alternative | Better when | Owner response |
|---|---|---|
| Don't build: keep the 3 h manual process | The proofreading test (A-015) shows a real review takes ~1.5 h or more anyway, so the pipeline saves at most ~6 h a month, which doesn't cover a 24 h build plus upkeep. | Decided by the A-015 response and KC-01 |
| Buy a hosted tool: Ausha, Castmagic, Podsqueeze (see competitor scan below) | "No paid API" is a preference rather than a hard rule, and ~€150–700 a year is worth less to the owner than ~24 build hours plus maintenance, or local show notes fail the 15-min rule. | Rejected (C5, 2026-10-17): "no paid API, no cloud, everything local" is a hard rule; a failing output is dropped or cut back, never outsourced. |
| Episode pipeline only; quarterly books deferred | Until the A-003 demand test passes. Removes A-009, A-010, A-012 (for print), the KDP terms questions and the quarterly workload. | Adopted (C2, 2026-10-17): first release is the episode pipeline; quarterly books stay in scope but are gated on KC-04, the Q-009 audit and the KDP Select / free-transcript choice. |
| One back-catalogue "Volume 1" laid out by hand and sold on pre-order | You want to know whether anyone pays before automating print and EPUB. The 38 episodes already cover about 3 quarters. | Adopted as the demand test (A1, C2, 2026-10-17): Volume 1 from the back catalogue is announced and pre-sold (KC-04) before quarterly production is automated. |

Competitor scan (challenger, prices unverified): Ausha offers hosting plus AI transcription, chapters and metadata at €13 / €29 / €57 a month ([webandseo.fr](https://www.webandseo.fr/ausha/)). Castmagic offers transcripts and show notes with chapters, first paid tier $20 or $39 a month depending on source ([aisotools](https://aisotools.com/compare/castmagic-vs-podsqueeze)). Podsqueeze offers transcripts, show notes and chapters at $11 or $19 a month ([castmagic.io](https://www.castmagic.io/software-reviews/podsqueeze)). None is listed as making covers or print/EPUB books. The challenger did not search for competing French-history transcript books.

## Kill criteria
<!-- Proposed by the challenger; each is kept or dropped by the owner before GATE-1. -->
| ID | Kill criterion (measurable) | Tests assumption | Check by |
|---|---|---|---|
| KC-01 | Median total review time (transcript, chapters, show notes) on 4 held-out back-catalogue episodes is over 30 min after tuning. If so, cut back to transcript plus chapters (no hosted fallback — C5 hard rule). Kept by owner 2026-10-17. | A-001, A-004, A-015 | End of build week 4 |
| KC-02 | Show notes still need more than 15 min of editing after 3 tuning attempts. If so, drop show notes from the pipeline and keep the rest (owner's own rule, Q-010). Kept by owner 2026-10-17. | A-002, A-011 | End of build week 4 |
| KC-03 | Of 6 back-catalogue covers made with one fixed setup, the owner rejects 2 or more as not part of the series. If so, drop generated covers. Kept by owner 2026-10-17. | A-006 | End of build week 3 |
| KC-04 | Fewer than 20 pre-orders or waitlist sign-ups for "Volume 1" within 3 weeks of announcing it in 2 episodes. If so, don't build the quarterly outputs. Threshold set by owner (C4 / Q-017); kept by owner 2026-10-17. | A-003 | 3 weeks after the announcement |

## Recommendation
<!-- Challenger's verdict (go / go-with-conditions / no-go) and the conditions. The owner decides at the gate. -->
**go-with-conditions** (challenger). Build the per-episode pipeline now; treat the quarterly books as a separate decision, not part of this build.
1. Before any build, time one manual proofread of an existing transcript (A-015). If it alone takes more than 30 min, reset the review target with the owner.
2. Don't start cover work until Gallica's reuse terms for commercial covers are confirmed in writing, or the references are replaced (A-012).
3. Don't build the quarterly PDF or EPUB until the Volume 1 pre-order test meets the owner's threshold (KC-04), the Q-009 extracts audit is done, and the KDP Select and free-transcript choice is made.
4. Accept the four kill criteria above, including a number for the demand threshold.

**Owner response (C2, 2026-10-17):** accepts the verdict — quarterly books come after the demand test; the first release is the episode pipeline only. All 11 findings answered "test it first" (A1–A5, B1–B5, C1). KC-01 to KC-04 kept, demand threshold 20 (Q-017). Weekly transcripts stay unpublished until after the Volume 1 test (Q-016). "No paid API, no cloud, everything local" is a hard rule (Q-018), so no hosted-tool fallback.
