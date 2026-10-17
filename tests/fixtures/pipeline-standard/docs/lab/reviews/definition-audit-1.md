---
id: definition-audit-1
type: review
subject: 2-definition
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
basis: []
date: 2026-10-17
---

# audit review — 2-definition

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only.
     Readiness records: set `basis` to the output of `lab_check.py basis <WI>` at review time — the JIT check compares it. -->

Artifacts audited: brief@0.1, nfr@0.1, risks@0.1 (pass 1 of at most 2). lab_check at audit time: 0 errors, 0 warnings.

## Verdict
FAIL: 2 blockers (A5 still written in A-010, A-016 and RISK-010 after the Q-008 supersede; C-04 vs C-07/KC-01 contradiction) and 9 majors (mostly G-02 measurability, the undefined Volume 1 and release-2 sales coverage).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | brief A-010, A-016; risks RISK-010 | Three entries still say A5 after the Supersedes line (Q-026, C-14) replaced it with 5.5 × 8.5 in; A-016 also still reads "inferred, owner to correct" though Q-026/C-14 confirmed it. | define |
| 2 | blocker | brief C-04 vs C-07/KC-01; M-01; R-008, R-010 | If C-04 resets the review target, it is unstated whether KC-01's 30-min threshold moves with it, so a slow proofread fires KC-01 automatically. KC-01's cut-back ("transcript plus chapters") also drops show notes and covers, which R-008 and R-010 don't list as drop triggers. | define (owner answer) |
| 3 | major | brief M-03, M-04, G-02; risks | No pre-publication metric for speech-to-text errors on names, dates and numbers. M-03 checks only against the transcript, and M-04 counts post-publication errors, including what the owner said on air. A-001's errors-per-1,000-words test was never carried over, and no RISK row covers speech-to-text errors. | define |
| 4 | major | brief R-002; nfr | "Clean", "fillers" and "wording otherwise kept" are not defined or verifiable, yet the books (R-014, Q-013) and NFR-020 depend on them. Needs an NFR such as: cleaned text differs from the raw transcript only by removed words from a fixed filler list, checked by diff. | define |
| 5 | major | brief scope; R-013, R-014; M-06, M-07 | Volume 1 is undefined (contents, page count vs the 828-page limit, hand-made vs re-processed transcripts). | define |
| 6 | major | risks; nfr Not applicable "Personal data" | The demand test creates obligations nothing records: (a) paid pre-orders need refunds if KC-04 fails; (b) waitlist and buyer data are personal data the owner controls. Verify against Code de la consommation and CNIL guidance. | define |
| 7 | major | nfr NFR-020; RISK-009 | "Interior text needs no AI disclosure" is an unflagged reading of KDP's AI-generated vs AI-assisted definitions. | define |
| 8 | major | nfr Operating cost; M-08 | Per-sale channel charges are missing: KDP eBook royalty and delivery fee, Shopify payment or transaction fees. | define |
| 9 | major | nfr (digital-product checklist); NFR-027 | Missing: buyer licence text and book metadata. NFR-027 has no source showing the Shopify checkout can capture the consent. The manual store setup has no step, owner or timing. | define |
| 10 | major | brief G-04; M-06–M-08 | No metric measures copies sold or net revenue. | define |
| 11 | major | brief R-006, R-010; nfr NFR-014, NFR-015; third-party table | Podcast host not named; its cover and chapter requirements and the ID3-stripping risk are unverified. | define (owner answer) |
| 12 | minor | nfr NFR-008 vs R-001 | Paragraph-start timestamps make the "last timestamp within 60 s" check fail valid transcripts; check the last segment's end time instead. | define |
| 13 | minor | brief R-011, R-003 | "Several" cover candidates is not quantified (affects NFR-001's 1 h); R-003's "least sure" has no threshold or verification. | define |
| 14 | minor | nfr NFR-018 vs R-008 | AI notice lives in the show notes, which KC-02 may drop. | define |
| 15 | minor | nfr NFR-010, NFR-002 | The backup leaves out the config repository, `episodes.csv` and the licence and reference registers; NFR-002 has no disk-space limit. | define |
| 16 | minor | nfr NFR-023 vs R-019 | "2560 × 1600" written width-first contradicts the portrait cover. | define |
| 17 | minor | risks intro | Says none is `accept` (already corrected at definition before this record). | define |
| 18 | minor | nfr Not applicable | No explicit N/A line for authentication, authorisation and secrets. | define |
| 19 | minor | brief C-08 vs C-13 | "Nothing is downloaded" vs replacement engravings and fonts that must be downloaded. | define |
| 20 | minor | challenge KC-03 date vs C-05/A-018 | Sourcing the replacement references may delay the week-3 cover check. | define |
| 21 | minor | brief A-017 | MP3 input still unconfirmed. | define |
| 22 | minor | nfr Operating cost | Electricity leaves out tuning runs, retries and re-evaluation (negligible). | define |
| 23 | minor | nfr Not applicable | Shopify link expiry line has no source in the line; the e-book accessibility exemption is applied to the owner without being flagged as a legal reading. | define |
| 24 | minor | brief M-02 | Cites G-02 but measures editing time only. | define |

## Per criterion
<!-- optional -->
<!-- Acceptance: one row per AC and per DoD line. Readiness: one row per sizing rule. -->
| Criterion | Result (MET / NOT MET / NO EVIDENCE · PASS / FAIL) | Evidence |
|---|---|---|
| Coverage — privacy and personal data | FAIL | N/A line ignores waitlist and buyer data (finding 6) |
| Coverage — security: authentication, authorisation, secrets | FAIL | No N/A justification (finding 18) |
| Coverage — quality evaluation (transcript accuracy) | FAIL | Finding 3 |
| Coverage — buyer licence text, book metadata, channel fees | FAIL | Findings 8, 9 |
| Coverage — every other universal and profile line | PASS | See the auditor's coverage table (covered or n-a justified) |

## Owner decision
2026-10-17 — owner's responses: #2 supersede KC-01 (Q-030: "Supersede - KC-01's threshold follows the review target as reset under C-04, and when it fires only the show notes are cut; covers judged by KC-03 alone"); #5/#6a Volume 1 = about 12 back-catalogue episodes, free waitlist (Q-031); #11 host left open, given at first run (Q-032); #3 add M-09, target after the first 2 held-out episodes (Q-033); all other findings "apply all of them" (Q-034). All fixes applied to brief, nfr and risks the same day; the KDP, Shopify and CNIL sources for #6b, #8 and #9 were verified on their official pages.
