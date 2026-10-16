---
id: brief
type: brief
status: approved
version: 1.0
depends_on: [discovery]
last_updated: 2026-10-16
---

# Brief — PaperNest Listing Drafter

## Problem and value
<!-- Two to four sentences: who, problem, why now, what changes for them. -->
The owner of PaperNest Studio (Etsy printables) spends about 45 min per new listing: about 6 min ordering mockup images and about 39 min on the title, 13 tags and description. A no-build chat project with the style file cut text review to a median of 14 min (KC-02, listings 2–3). About 7 of those 14 min went on reformatting to the shop template, which is on the pre-written script-fixable list. Re-attaching files took about 2 more min of setup outside the timer. A local drafter that reads the product folder (notes.txt + PDF) and fixes the template layout itself should bring review to ≤ 9 min, at ~10 listings/month (Q-001, Q-013).

## Goals
| ID | Goal (outcome, not feature) | Horizon |
|---|---|---|
| G-01 | The owner reviews a drafted listing's text in a few minutes instead of rewriting it — at least 5 min faster than the chat-project baseline (KC-03) | first 10 tool-drafted listings, by 2026-12-18 |
| G-02 | Every draft is paste-ready: it follows the shop template and Etsy's format rules, with no per-listing setup (no re-explaining style, no re-attaching files) | from the first release |
| G-03 | The drafter stays worth running each month: AI cost ≤ €20 and an average saving of ≥ 5 min per listing; build effort is covered by the accepted RISK-001 | monthly, from the first invoice |

## Success metrics
<!-- Window for M-01–M-04 and M-07: the first 10 tool-drafted listings, then each month. -->
| ID | Metric | Target | Measured how | Goal |
|---|---|---|---|---|
| M-01 | Median text-review time per listing | ≤ 9 min (= baseline 14 − 5, KC-03; also meets Q-005) | Owner times each review (text only, setup and images excluded), one line per listing in a review log | G-01 |
| M-02 | Drafted tags kept unchanged | median ≥ 8 of 13 (pilot level). 7–8 → watch only; < 7 → RISK-002 trigger | Owner counts the unchanged tags per listing in the review log | G-01 |
| M-03 | Drafts that reach Etsy with no format error and no blocking flag | 100 % (a flagged draft counts as a miss) | Review log: flag shown yes/no, and Etsy accepted the paste yes/no | G-02 |
| M-04 | Description edits per listing | median ≤ 2 (one PDF-attached baseline listing; re-baseline per RISK-007) | Owner counts edit spots in the description during review | G-02 |
| M-05 | Monthly AI usage cost | ≤ €20 in every month (KC-04) | AI provider's billing page, checked monthly | G-03 |
| M-06 | Average saving per listing in the month | ≥ 5 min (14 − review time). Two months in a row below → change request or retire | Review log, monthly | G-03 |
| M-07 | Listings that needed per-listing setup (re-explaining style, re-attaching files) | 0 | Review log column "setup needed? yes/no" | G-02 |

## Users and actors
- Owner (sole user): runs the drafter on one product folder, reviews the draft and pastes it into Etsy by hand. The owner also refreshes the style file and the checker's limits whenever Etsy changes its rules.
- AI model provider (hosted API): writes the draft text from the folder content and the style file.

## Requirements
<!-- Functional only. Each traces to a goal. Write what, not how. -->
| ID | Requirement | Priority (must/should/could) | Goal |
|---|---|---|---|
| R-001 | Given one product folder, produce a draft title, exactly 13 tags and a description in one run | must | G-01 |
| R-002 | Use the folder's notes.txt and its product PDF(s) as the product input (the PDF cut description edits from 6 to 2 in the baseline) | must | G-01 |
| R-003 | Use one stored style reference (3–5 example listings + the description template, Q-010) for every run, with no per-listing re-entry | must | G-02 |
| R-004 | The description contains every heading of the owner's template, in template order, each with content under it. The tool fixes the layout; the model writes only the section content. Flag any missing section | must | G-02 |
| R-005 | Check every draft against Etsy's format rules (13 tags; each tag ≤ 20 chars, letters/numbers/spaces, apostrophe or hyphen only inside a tag; title ≤ 140 chars). Fix violations where possible; show any remaining one as a blocking flag on its field | must | G-02 |
| R-006 | Present title, tags (comma-separated) and description as separately copyable blocks | must | G-01 |
| R-007 | When notes.txt is absent, stop and name the missing file. When no PDF is present, draft from notes.txt and say so | must | G-02 |
| R-008 | Record per draft the AI usage (tokens and estimated cost) so the month's total can be checked | must | G-03 |
| R-009 | Save each draft as a file in the product folder, so it can be re-opened without a new run | could | G-01 |
| R-010 | Never add an AI-use disclosure or a "created with AI" claim to a draft (Q-015). If any product is ever created with AI, revisit through a change request | must | G-02 |
| R-011 | Refuse a run once the month's logged AI cost reaches €15, and say so | must | G-03 |
| R-012 | Never put third-party brand or app names (e.g. GoodNotes, Notability) in title, tags or description unless notes.txt lists them | must | G-02 |
| R-013 | State only product facts found in notes.txt or the PDF (page count, sizes, format, compatibility). Flag any number that differs from notes.txt | must | G-02 |

## Scope
- In this delivery: R-001 – R-013 within C-08. R-009 is dropped first if the cap is reached.

## Non-goals
- Ordering mockup images. Stays manual (~6 min, Q-006). No image or vision input.
- Publishing to Etsy, the Etsy API, or any automated listing change. The owner pastes by hand.
- Live keyword or SEO-tool data (Q-007), and a pasted keyword list (Q-014). Revisit through a change request if M-02 drops below 7 on 3 listings in a row.
- The chat project as the main path, and "don't build". KC-02 says build (C-01), subject to the C-10 trial.
- Paid listing tools (BetterListing). Pricing, renewals, customer messages, multiple shops or users.

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Build authorised by KC-01 and KC-02 ([Test results](#test-results)). The script-fixable list was written on 2026-10-16, before baseline listing 1. If that order proves wrong, KC-02 means "do not build" and the brief reverts to the chat project | Q-017 |
| C-02 | v1 drafts text only: title, 13 tags, description | GATE-1 condition 2, Q-006 |
| C-03 | Human in the loop: the drafter only drafts; the owner reviews and publishes by hand | intake, discovery |
| C-04 | AI running cost ≤ €20/month; above it → stop or switch to a cheaper setup | Q-008, KC-04 |
| C-05 | Runs locally from a terminal on Windows with WSL; the owner installs Python packages and holds the API key | Q-009 |
| C-06 | No external keyword data (SEO tools, live search data); input is the folder plus the style file | Q-007 |
| C-07 | Retire the drafter if the median review over the first 10 tool-drafted listings is not ≤ 9 min, by 2026-12-18. With fewer than 10 by then: decide on the listings available if there are ≥ 5, otherwise extend once to 2027-01-31 | KC-03, round 2 |
| C-08 | Build effort ≤ 2–3 days (≈ 16–24 h, the owner's two weekends). At 24 h: stop and ship what passes the musts, dropping R-009 first | Q-016, round 3 |
| C-09 | Etsy format rules are hard-coded in the checker. At plan, re-verify them against the cited Etsy Help pages (extra title rules; how the form treats a bad tag, 12 tags, or a comma paste) | audit-1 #9, audit-2 #5 |
| C-10 | Before the build starts: a 30-min Etsy Writing Assistant trial on one listing (Q-012). Tags written by hand count toward the time. Review ≤ 9 min → reconsider the build through a change request. Feature unavailable → skip and note | audit-1 #15, audit-2 #9 |

Supersedes: discovery.md#kill-criteria KC-03 — check-by stays 2026-12-18. With fewer than 10 tool-drafted listings by then, decide on those available if there are ≥ 5, otherwise extend once to 2027-01-31 (C-07).

## Test results
All on 2026-10-16, in this order: script-fixable list (morning), then the Etsy reading, then baseline listings 1–3, then the tag pilot (Q-017).

| Test | Result | Decision |
|---|---|---|
| Script-fixable list | (1) tag count/length errors, (2) re-attaching files or pasting notes each time, (3) reformatting to the description template | — |
| KC-02 baseline, text review only | listing 1 18 min (prompt tuning), listing 2 14 min, listing 3 14 min. Median of 2–3 = 14 min. Main edit cause on 2 and 3: template reformatting, ~7 of 14 min. Re-attaching files ~2 min, untimed | build (cause 3) |
| KC-01 tag pilot (products outside the style file) | 8, 9 and 7 of 13 tags kept, median 8 | pass |
| PDF comparison (A-004) | description edits 6 → 2 with the PDF attached | R-002 |
| Image ordering, timed once | ~6 min | stays manual |
| Etsy rules (A-006) | owner read the Creativity Standards and the AI policy: no restriction on AI-assisted listing text | NFR-001 |

## Quality bar
<!-- Lite replaces nfr.md with the few NFRs that matter. Each traces to a G or C. -->
| ID | Requirement (measurable) | Traces | Verification |
|---|---|---|---|
| NFR-001 | Platform terms: the drafter makes zero calls to Etsy and never publishes. The AI disclosure applies to items *created* with AI ([Seller Policy](https://www.etsy.com/legal/sellers/), [Creativity Standards](https://www.etsy.com/legal/creativity); the owner read both on 2026-10-16; direct fetch here returned 403). Brand names may draw IP complaints ([Trademark Policy](https://www.etsy.com/legal/trademarks/), [Seller Handbook](https://www.etsy.com/seller-handbook/article/1075628311049)) → R-012. Listings must represent items accurately (Seller Policy) → R-013 | C-03 | Code review: the only outbound host is the AI provider. Tests: R-010, R-012, R-013 (a number differing from notes.txt gets flagged) |
| NFR-002 | No draft reaches the owner with an unflagged violation of Etsy's limits: 13 tags, ≤ 20 chars each, allowed characters; title ≤ 140 ([Etsy Help — tags](https://help.etsy.com/hc/en-us/articles/360000336307-How-to-Use-Tags-to-Get-Found-in-Search), [Etsy Help — create a listing](https://help.etsy.com/hc/en-us/articles/115015628707-How-to-Create-a-Listing)) | G-02 | Unit tests on the checker: 12 and 14 tags, a 21-char tag, a leading hyphen, a 141-char title. M-03 in real use |
| NFR-003 | Monthly AI cost ≤ €20 at ~10 listings/month and at 2×. Guard at €15 on the logged estimate (R-011), plus a hard spend limit at the provider if it offers one. Logged total reconciled with the provider bill monthly (currency converted). Model, unit price (pricing-page URL) and PDF text cap are set at design from pilot measurement | C-04 | Pilot: tokens and cost per draft on the 3 pilot folders × volume. Monthly bill vs log |
| NFR-004 | API key kept outside the repository (environment or user config), never printed or written to logs or drafts | C-05 | `git grep` for the key pattern; .gitignore check; run log inspection |
| NFR-005 | On AI-provider error, timeout, or missing notes.txt: exit with a clear message, no partial draft, and no overwrite of an existing draft. A re-run on the same folder gives a new draft and nothing else | G-02 | Dry-run tests: missing notes.txt, simulated API failure, re-run on the same folder |
| NFR-006 | One draft ready in ≤ 2 min wall-clock for the largest pilot folder (by pages) | G-01 | Timed on the 3 pilot folders |
| NFR-007 | Style file, run log and drafts stay in the owner's local folders, which are covered by a backup the owner confirms exists. Provider retention of inputs and ownership of outputs are checked at design, with the terms cited | C-05 | Owner confirms the backup at plan; design review of the provider terms URL |

Not applicable (automation checklist): Etsy rate limits (no Etsy API); provider rate limits are verified at design on the chosen provider's rate-limit page. Customer personal data / GDPR (only the owner's own files). Authentication and OAuth (local single-user tool, one API key, NFR-004). Alerting, daily report and kill switch (run on demand, nothing scheduled; R-011 acts as the cost kill switch).

## Risks
| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| RISK-001 | Payback: against the chat project, the drafter saves only ≥ 5 min/listing (~50 min/month at ~10/month, Q-013). A 16–24 h build (C-08) pays back in ~19–29 months | high | medium | Accept (owner, 2026-10-16), with the build capped by C-08 |
| RISK-002 | Tag quality is borderline: the pilot passed with 8 against a floor of 7, on 3 products only. Real use may fall below and turn review back into keyword research | medium | high | Mitigate: track M-02 per listing; under 7 on 3 listings in a row → change request (keyword list, Q-014) |
| RISK-003 | Etsy's AI rules are confirmed only by the owner's reading and search summaries (direct fetch 403). The policy may change | low | medium | Accept (owner, 2026-10-16); the owner re-reads them if Etsy announces a policy change |
| RISK-004 | Single AI provider: outage, price change or model retirement stops drafting | low | low | Mitigate: model name and provider in config; the chat project stays the manual fallback |
| RISK-005 | Product PDFs (the owner's paid IP) are sent to a third-party AI provider | medium | medium | Accept (owner, 2026-10-16), on condition that design chooses a provider whose API terms exclude training on inputs (cited; retention per NFR-007) |
| RISK-006 | Long planner PDFs inflate tokens and cost (NFR-003) or exceed the model's context | medium | medium | Mitigate: send extracted text only, with a page cap set from the largest pilot PDF |
| RISK-007 | Extracted PDF text may be too thin to repeat the whole-PDF gain (6 → 2 edits), because the chat project read the full PDF | medium | medium | Mitigate: on the pilot folders, measure the characters extracted and the description edits; if M-04 > 2, re-baseline it through a change request |

## Assumptions carried
<!-- optional -->
<!-- A-nnn from discovery still unproven, and what happens if false. -->
- Still open: A-001 (≤ 10-min review: decided by M-01 and C-07) · A-008 (€20 budget: proven when NFR-003 measures per-draft cost).
- Resolved or replaced: A-002 (KC-01 passed; watched by RISK-002) · A-004 (R-002; residual risk RISK-007) · A-005 (accepted RISK-001, M-06) · A-006 (RISK-003) · A-009 (confirmed by cause 3).

## Open questions
<!-- optional -->
| ID | Question | Answer / blocks | Date |
|---|---|---|---|
| Q-012 | Has the owner tried Etsy's Writing Assistant? | To be run before the build (C-10) | 2026-10-16 |
| Q-013 | Volume over the next 6 months? | About 10 a month | 2026-10-16 |
| Q-014 | Pasted keyword list in v1? | No (Non-goals) | 2026-10-16 |
| Q-015 | Are any products created with AI? | None are | 2026-10-16 |
| Q-016 | Build timebox? | 2–3 days, "that is my two weekends" | 2026-10-16 |
| Q-017 | Dates of the tests? | All on 2026-10-16: list (morning) → Etsy reading → baseline 1–3 → tag pilot; "2026-10-17" was a slip | 2026-10-16 |
| — | Audit decisions | Round 2: 1a, 2a, 3a, 4a, all four fixes accepted. Round 3: audit-2 findings "fix now" (2a) | 2026-10-16 |
