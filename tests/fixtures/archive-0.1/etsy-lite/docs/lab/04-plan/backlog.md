---
id: backlog
type: backlog
status: approved
version: 1.0
depends_on: [brief, quality, design]
last_updated: 2026-10-17
---

# Backlog — PaperNest Listing Drafter

<!-- Written by ai-lab:backlog-planner. Add `design` to depends_on when a design exists. -->

## Delivery order
<!-- Topological order: every item comes in a later wave than each item it depends on. Items in one wave are parallel-safe (no shared files). -->
| Wave | Item | Epic | Depends on | Size |
|---|---|---|---|---|
| 1 | [WI-001](items/WI-001-read-product-folder-input.md) Read the product folder input and measure the pilot PDFs | none | — | M |
| 2 | [WI-002](items/WI-002-extract-number-facts.md) Extract the number facts | none | WI-001 | M |
| 2 | [WI-003](items/WI-003-load-style-file.md) Load the style file and its template headings | none | WI-001 | S |
| 2 | [WI-004](items/WI-004-load-config-and-cli.md) Load the config and start `drafter draft` | none | WI-001 | M |
| 2 | [WI-005](items/WI-005-log-cost-and-guard-spend.md) Log the cost and guard spend at €15 | none | WI-001 | M |
| 3 | [WI-007](items/WI-007-assemble-description.md) Assemble the description in template order | none | WI-001, WI-003 | S |
| 3 | [WI-008](items/WI-008-check-etsy-format-rules.md) Check Etsy's format rules | none | WI-001, WI-002 | M |
| 3 | [WI-014](items/WI-014-write-draft-file.md) Write the draft file and render the blocks | none | WI-001 | S |
| 4 | [WI-015](items/WI-015-build-prompt-and-schema.md) Build the prompt and the JSON schema | none | WI-001, WI-003, WI-008 | S |
| 4 | [WI-009](items/WI-009-check-content-rules.md) Flag AI claims, brands and unsupported numbers | none | WI-002, WI-008 | M |
| 5 | [WI-006](items/WI-006-call-model-for-draft-json.md) Call the model for the draft JSON | none | WI-001, WI-002, WI-003, WI-004, WI-015 | M |
| 6 | [WI-010](items/WI-010-write-draft-and-run-pipeline.md) Run the full draft pipeline | none | WI-002, WI-003, WI-004, WI-005, WI-006, WI-007, WI-009, WI-014 | M |
| 7 | [WI-011](items/WI-011-copy-block-to-clipboard.md) Copy a block to the Windows clipboard | none | WI-010, WI-014 | S |
| 7 | [WI-013](items/WI-013-run-live-pilot.md) Run the live pilot and set the PDF cap | none | WI-001, WI-002, WI-010 | S |
| 8 | [WI-012](items/WI-012-show-saved-draft.md) Re-open the newest draft with `drafter show` | none | WI-011, WI-014 | S |

Preconditions from [quality § Definition of Ready](quality.md#definition-of-ready), each recorded below before the item starts:
- R1 (C-10 trial, Q-027) and R4 (paths of the 3 tag-pilot folders, Q-029): before WI-001.
- R5 (backup of the product folders and `data_dir`, Q-031): before WI-005.
- R2 (the owner's C-09 reading, Q-028): before WI-008.
- R3 (key, `eur_per_usd`, Console limit, style-file markers): before WI-013.

C-08 cut line (planner estimate, about 23 h in total, at the top of the design's 18–23 h and under the 24 h cap):
- The revise pass added about 1 h to the earlier 21.5 h:
  - ≈ 0.5 h for the two splits (WI-006 → WI-015, WI-010 → WI-014), which are two more hand-offs and evidence files;
  - ≈ 0.5 h for the readiness additions (config validation, Decimal cost, malformed-log stops, socket-blocked tests).
- The pass-2 fixes add about 0.5 h: the unreadable-PDF stop (WI-001 AC-5) and the `write-error` row (Q-034, WI-010) at ≈ 0.25 h each. The rest is wording.
- Waves 1–7 ≈ 22.5 h, and WI-012 ≈ 0.5 h.
- WI-012 (`show`, R-009 could) is last on purpose. If the running total reaches 24 h before it, it is dropped, and the draft file stays because `copy` reads it. The margin before the cap is now about 1 h.
- Every other item delivers a must.
- WI-008 is re-estimated when the R2 reading is recorded (see its Context).

## Coverage
<!-- One row per requirement R-nnn in the brief: the items that deliver it, or "deferred — <reason, owner answer Q-nnn or Supersedes line>". lab_check refuses uncovered requirements at the gate. -->
| Requirement | Work items |
|---|---|
| R-001 | WI-004, WI-015, WI-006, WI-010, WI-013 |
| R-002 | WI-001, WI-002, WI-015, WI-013 |
| R-003 | WI-003, WI-015, WI-013 |
| R-004 | WI-003, WI-007 |
| R-005 | WI-008 |
| R-006 | WI-014, WI-010, WI-011 |
| R-007 | WI-001, WI-010 |
| R-008 | WI-005, WI-010 |
| R-009 | WI-014 (draft file in the folder), WI-010, WI-012 (`show`; first to drop at the C-08 cap) |
| R-010 | WI-015, WI-009 |
| R-011 | WI-004, WI-005, WI-010 |
| R-012 | WI-015, WI-009 |
| R-013 | WI-002, WI-015, WI-009 |

## Planning decisions
<!-- optional -->
<!-- Owner answers taken during planning (milestone cut, deferrals, scope calls). Supersedes lines go here too. -->
| ID | Question | Answer | Date |
|---|---|---|---|
| Q-027 | Has the owner run the 30-min Etsy Writing Assistant trial (C-10)? | Not yet — the owner runs it before WI-001 starts (DoR R1). Result to be added here | 2026-10-17 |
| Q-028 | When does the owner re-read the Etsy Help pages (C-09)? | Just before WI-008 starts (DoR R2): "I can't give you those details from memory now" | 2026-10-17 |
| Q-029 | Which 3 product folders are the pilot folders? | The 3 tag-pilot products (KC-01). Paths not known yet; the owner records them before WI-001 starts (DoR R4) | 2026-10-17 |
| Q-030 | Does a backup cover the product folders and `data_dir` (NFR-007)? | "Not sure"; resolved by Q-031 | 2026-10-17 |
| Q-031 | NFR-007 says "Owner confirms the backup at plan"; Q-030 was "Not sure". Confirm now, move the check to before WI-005 (Supersedes), or change request? | b) "I checked: no backup exists yet. I'll set up OneDrive sync of the shop folder (product folders and drafter-data) before I start building, so confirm it before WI-005." — Supersedes line below; DoR R5 | 2026-10-17 |
| Q-032 | Add an `input` flag field for the reader's notices (Supersedes design § Checker)? | a) "Yes, add `input`." | 2026-10-17 |
| Q-033 | `copy`/`show` skip `-dryrun` drafts (Supersedes design § Clipboard copy)? | a) "Yes, skip dry-run drafts." | 2026-10-17 |
| Q-034 | A billed call whose draft write fails in step 7: log a row, or leave it to the monthly reconciliation (WI-010)? | a) "Log a `write-error` row with the real cost." — Supersedes line below | 2026-10-17 |
| Q-035 | PDF cap at the pilot: follow ADR-0003 (the cap can drop below 60,000) or never lower it (WI-013 AC-3)? | a) "Follow ADR-0003 as approved." — WI-013 AC-3 is adapted; no Supersedes | 2026-10-17 |
| Q-036 | The `runs.csv` append fails after a billed call or a provider error (WI-010 readiness-3 #2): what does the run do? | a) "Exit 1 and print the row for me to paste by hand." The run exits 1 and prints on stderr the cost, the fact that it is not in the log, and the exact CSV row to add by hand (WI-010). The design does not cover a failed log append. In the compound case "provider error, then a failed append" the run exits 1, not 2, as this answer states; no approved design rule is changed | 2026-10-17 |
| — | Planner decisions 1–4 (draft report) | Planner decisions inside the approved design's boundaries, recorded in the items for the readiness review and shown to the owner at GATE-4 (not owner answers): R2 gates WI-008 only; `effort` is passed as `output_config.effort` when set, absent = model default `medium` on Opus 5.5 ([effort](https://platform.claude.com/docs/en/build-with-claude/effort)); A-010 in WI-001 and A-014 in WI-002; usage errors exit 1 | 2026-10-17 |

Supersedes: [brief C-09](../02-definition/brief.md#constraints) — the Etsy rules are re-verified by the owner just before WI-008 starts (DoR R2), not at plan; help.etsy.com returns 403 to the lab (Q-028).

Supersedes: [brief NFR-007](../02-definition/brief.md#quality-bar) verification — the owner confirms the backup before WI-005 starts (DoR R5), not at plan. The NFR-007 requirement itself is unchanged: no drafter data exists before WI-005. At plan no backup existed; the owner sets up OneDrive sync of the shop folder (product folders and `data_dir`) before the build. If no backup covers both when WI-005 is due, NFR-007 goes to `/ai-lab:change-request` (Q-031).

Supersedes: [design § Checker](../03-design/design.md#checker) flag fields (title, tags, description). This adds a fourth field value, `input`, used only by the Input reader's NOTICE flags ("PDF text truncated at page n of N", "No PDF text — drafted from notes.txt only"). The design sends these notices to the FLAGS block, but they belong to no listing field (WI-001 readiness #5; WI-001, WI-014, WI-010) (Q-032).

Supersedes: [design § Clipboard copy](../03-design/design.md#clipboard-copy) "the newest `draft-*.txt`". `copy` (and `show`) take the newest draft that has no `-dryrun` in its name. Newest means the timestamp in the file name, then the numeric clash suffix. Dry-run drafts hold fixture text, which must never reach the Etsy clipboard (WI-011 readiness #1–#2; WI-011, WI-012) (Q-033).

Supersedes: [design § Draft writer and run log](../03-design/design.md#draft-writer-and-run-log) `outcome (ok|dry-run|provider-error)` and [design § Draft run](../03-design/design.md#draft-run) "if any step before 7 fails, nothing is written". This adds a fourth outcome, `write-error`. When the model call succeeded (and was billed) but writing the draft in step 7 fails, a row is appended with the real tokens and cost, `draft_file` empty and outcome `write-error`, then the run exits 1. The €15 guard counts every billed call (WI-010, WI-005) (Q-034).
