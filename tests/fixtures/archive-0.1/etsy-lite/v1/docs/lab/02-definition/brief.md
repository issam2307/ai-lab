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
The owner of the Etsy shop PaperNest Studio spends about 45 minutes writing the title, 13 tags and description for each new printable product, about 10 a month or 7.5 hours (Q-004, Q-006). A saved Claude Project with the style content still took 19 and 23 minutes per listing, because files had to be re-uploaded, tags fixed and the output reformatted to the owner's template (Q-017). The non-text steps take 7 minutes (Q-018), so the text steps must drop from about 12–16 minutes to 3 minutes or less to reach the 10-minute target. The tool reads the product folder and the stored shop style, and produces paste-ready text that needs only a light review.

## Goals
| ID | Goal (outcome, not feature) | Horizon |
|---|---|---|
| G-01 | A new listing takes the owner 10 minutes or less end to end, review and pasting included. | First 5 real listings after the tool is usable |
| G-02 | Listing quality does not drop: the text is in the shop's voice and the tags match real Etsy search terms. | Same 5 listings |

## Success metrics
| ID | Metric | Target | Measured how | Goal |
|---|---|---|---|---|
| M-01 | Average end-to-end time per listing | ≤ 10 min over the first 5 real listings (KC-05) | Owner times each listing and logs it | G-01 |
| M-02 | Average time to review, edit and paste title, tags and description | ≤ 3 min (restated target, Q-018) | Same log, text steps timed separately | G-01 |
| M-03 | Tool-suggested tags found in Etsy search autocomplete | ≥ 7 of 13 per listing on average (KC-04 pre-test: 8 of 13, Q-019) | Owner checks each tag in the Etsy search bar on the first 3 drafts | G-02 |
| M-04 | Drafts rated "in my voice, light edits only" | ≥ 4 of the first 5 (A-009) | Owner rates each draft yes/no in the same log | G-02 |

## Users and actors
- Owner (only user): runs the tool on one product folder, reviews the draft, pastes it into Etsy by hand.
- AI model provider: drafts the text from the folder content and the style file; never touches Etsy.

## Requirements
| ID | Requirement | Priority (must/should/could) | Goal |
|---|---|---|---|
| R-001 | Draft a listing from one product folder (`notes.txt`, the PDF(s)) without the owner re-uploading files or re-explaining the shop. | must | G-01 |
| R-002 | Use the shop style the owner fills once (description template plus 3–5 best past listings with their tags) for every draft. | must | G-02 |
| R-003 | Draft a title that fits Etsy's title limit (C-06). | must | G-01 |
| R-004 | Draft exactly 13 distinct tags that each fit Etsy's tag rules (C-06), informed by `notes.txt` and the best past tags. | must | G-02 |
| R-005 | Draft a description that follows the owner's description template section by section. | must | G-02 |
| R-006 | Present title, tags and description as three separate blocks, each copyable in one action and pasteable into Etsy without reformatting. | must | G-01 |
| R-007 | Save the draft next to the product so the owner can reopen it later. | should | G-01 |
| R-008 | Say clearly when `notes.txt` is missing or lacks the product, target buyer or page count, instead of inventing them. | should | G-02 |
| R-009 | Redraft one block (title, tags or description) without redrafting the others. | could | G-01 |

## Scope
- R-001 to R-008 in this delivery; R-009 if time allows within C-03 (cut confirmed, Q-023).

## Non-goals
- Publishing to Etsy, the Etsy API, or any automatic upload (C-01); mockup ordering, file uploads, other listing fields (Q-015).
- Search-volume or SEO data (tag quality is checked through M-03); an AI-disclosure line, since all products are the owner's own Canva designs (Q-021).
- Rejected at GATE-1: copying listings by hand, the saved Claude Project (19 and 23 min, Q-017), buying a tool (ListsGenie, ListingLoom). More than one user or shop.

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Draft only. The owner reviews and pastes every listing; the tool never publishes and does not use the Etsy API. | intake, Q-011 |
| C-02 | Running cost is at most €20 a month. | Q-008 |
| C-03 | Usable after about two weekends of building, with a few owner hours a week. | Q-012 |
| C-04 | Input is the existing product folder: PDF(s), 5–8 mockup JPGs, `notes.txt`. Mockups are not read in this scope. | Q-005, Q-015 |
| C-05 | Stop if Etsy restricts or penalises AI-written listing text; a disclosure rule alone means disclose and continue (GATE-1 condition 3). | KC-03, Q-014 |
| C-06 | Etsy limits: title ≤ 140 characters; ≤ 13 tags of ≤ 20 characters, letters, numbers and spaces only ([How to Create a Listing](https://help.etsy.com/hc/en-us/articles/115015628707-How-to-Create-a-Listing), [How to Use Tags](https://help.etsy.com/hc/en-us/articles/360000336307-How-to-Use-Tags-to-Get-Found-in-Search), via search index 2026-10-16). | Etsy Help Center |
| C-07 | Runs on the owner's own computer, single user, shop style in a local file (inferred from Q-011). | Q-011 |

## Quality bar
| ID | Requirement (measurable) | Traces | Verification |
|---|---|---|---|
| NFR-001 | Platform terms: the tool only drafts text that the seller reviews (C-01). Etsy's [Seller Policy](https://www.etsy.com/legal/sellers/) requires disclosure only when an *item* is made with AI; no restriction on AI-assisted listing text was found (Q-016, closed by Q-020; KC-03 not triggered). | C-05, C-01 | Owner re-reads the Seller Policy and [Creativity Standards](https://www.etsy.com/legal/creativity) at release-readiness |
| NFR-002 | Cost per draft × 10 listings ≤ €20 a month; at 10× volume (100 listings) the owner is warned before exceeding €20. | C-02 | Provider usage dashboard after the first 3 real drafts (A-005) |
| NFR-003 | One draft is ready ≤ 60 s after starting it. | G-01, Q-022 | Timed on the first 5 drafts |
| NFR-004 | The provider API key is never stored in the project folder or in git. | C-07 | Search the repo and history for the key before release |
| NFR-005 | On any failure (missing file, provider error) the tool shows one plain message and leaves any earlier draft unchanged. | G-01 | Dry run with `notes.txt` removed and with the network off |

## Risks
| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| RISK-001 | The text steps cannot drop from 12–16 min (Claude Project test) to 3 min, so G-01 fails. | medium | high | Mitigate: R-001, R-004, R-006 target the three frictions seen in the test; stop under KC-05. |
| RISK-002 | Tool tags are weaker than the owner's own (A-004); the pre-test matched 8 of 13 (Q-019). | low | medium | Mitigate: best past tags in the style file (R-002); M-03 check on the first 3 drafts. |
| RISK-003 | Etsy's policy changes, or the Q-016 evidence is weaker than it looks (no URL kept; direct fetch blocked). | low | high | Mitigate: re-check at release-readiness (NFR-001); KC-03 stays active. |
| RISK-004 | `notes.txt` is too thin to draft from (A-002). | medium | medium | Mitigate: R-008 names the missing facts; the owner extends the notes. |
| RISK-005 | Running cost exceeds €20 a month (A-005). | low | low | Accept (owner, GATE-1): measure on the first 3 runs (NFR-002). |
| RISK-006 | No "why now": the build stalls because nothing forces it. | medium | low | Accept (owner, GATE-1). |

## Assumptions carried
<!-- optional -->
A-008 false → KC-05 stops the project (RISK-001). A-009 false → M-04 fails; add example listings to the style file before stopping.

## Open questions
| ID | Question | Answer | Date |
|---|---|---|---|
| Q-016 | Etsy's official rules on AI-written listing text? | Owner, logged in: no restriction; AI disclosure covers items, not descriptions. No URL kept. | 2026-10-16 |
| Q-017 | KC-01: time with a saved Claude Project? | 19 and 23 min; build is still worth it (KC-01 not triggered). | 2026-10-16 |
| Q-018 | KC-02: time for the non-text steps? | 7 min, so the text steps must take ≤ 3 min. | 2026-10-16 |
| Q-019 | KC-04: AI tags in Etsy autocomplete? | Done on 3 listings: 8 of 13 on average; tags stay must (KC-04 not triggered). | 2026-10-16 |
| Q-020 | Close Q-016 / KC-03 on current evidence? | Yes, with a re-check at release-readiness. | 2026-10-16 |
| Q-021 | Are any products made with AI tools? | No, all the owner's own Canva designs; the disclosure-line requirement is dropped. | 2026-10-16 |
| Q-022 | Maximum wait for one draft? | 60 s. | 2026-10-16 |
| Q-023 | Must/should/could cut? | As proposed. | 2026-10-16 |
