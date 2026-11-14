---
id: gate-4-planning-1
type: review
subject: GATE-4
kind: gate
verdict: approved-with-changes
reviewer: owner
date: 2026-10-17
---

# GATE-4 — Planning

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| quality | 0.1 | [Definition of Ready and Done](../04-plan/quality.md) |
| backlog | 0.1 | [Backlog](../04-plan/backlog.md) |
| WI-001 … WI-015 | 0.1 | [items](../04-plan/items/) |

| Wave | Item | Size | Readiness | Flags |
|---|---|---|---|---|
| 1 | WI-001 read folder input, measure pilot PDFs | M | CONCERNS — R1, R4 open; AC-5 test precision | — |
| 2 | WI-002 number facts | M | PASS | — |
| 2 | WI-003 style file | S | PASS | — |
| 2 | WI-004 config and `drafter draft` | M | PASS | money |
| 2 | WI-005 cost log, €15 guard | M | CONCERNS — R5 (backup) open | money |
| 3 | WI-007 assemble description | S | PASS | — |
| 3 | WI-008 Etsy format rules | M | CONCERNS — R2 reading open; 2 R2-time choices | — |
| 3 | WI-014 draft file and render | S | PASS | — |
| 4 | WI-015 prompt and schema | S | PASS | — |
| 4 | WI-009 AI, brand, number flags | M | PASS | — |
| 5 | WI-006 model call | M | CONCERNS — owner approval only (D9 fixed) | money, external-party |
| 6 | WI-010 full pipeline | M | CONCERNS — runs.csv append failure (Q-036); blocks after a failed write | money, external-party |
| 7 | WI-011 clipboard copy | S | PASS | — |
| 7 | WI-013 live pilot, PDF cap | S | CONCERNS — R3, R4 open | money, external-party |
| 8 | WI-012 `drafter show` (dropped first at the 24 h cap) | S | PASS | — |

Estimate about 23 h against the 24 h cap (C-08), so about 1 h of margin. Readiness records: `reviews/WI-nnn-readiness-<latest>.md`.

## Decisions made in this phase
- **Definition of Ready** additions R1–R5: the C-10 trial, the C-09 Etsy reading, the live-run setup, the pilot paths and the backup, each timed before the first item that needs it.
- **Definition of Done** additions: the automation profile lines D5–D8, and one line per NFR (D9–D15). D9 is now two exact searches over `drafter/` ([quality § D9 searches](../04-plan/quality.md#d9-searches)).
- **Owner answers:** Q-027 to Q-035 (backlog § Planning decisions).
- **Supersedes** (each one is your answer):
  - brief C-09: Etsy rules re-read before WI-008 (Q-028).
  - brief NFR-007 verification: backup confirmed before WI-005 (Q-031).
  - design § Checker: `input` flag field (Q-032).
  - design § Clipboard copy: skip `-dryrun` drafts (Q-033).
  - design § Draft writer and run log / § Draft run: `write-error` row (Q-034).
- **Planner decisions** inside the design, written into the items: `FolderInput`, the page join, the unreadable-PDF stop, the exact request keys, the request-ID fallback, the dry-run fixture path, and the limits imported from `etsy_rules.py`.

## Open questions
- Q-036, the `runs.csv` append failing after a billed call (WI-010): asked with this gate.
- Before items start (DoR, checked by the JIT check): R1 C-10 trial and R4 pilot paths (WI-001), R5 backup (WI-005), R2 Etsy reading (WI-008), R3 live setup (WI-013).

## Risks to accept
- No new RISK-nnn.
- Five money-flagged items need your approval one by one: WI-004, WI-005, WI-006, WI-010 and WI-013.

## Check and review results
- **lab_check:** 0 errors, 13 warnings, all line-budget overruns (brief, design, 11 items).
- **Coverage:** R-001 to R-013 are all covered. Nothing is deferred.
- **Readiness** (ai-lab:readiness-reviewer): pass 1 → revise → pass 2 (8 PASS, 7 CONCERNS) → owner "fix now" → confirming re-check of the 7 fixed items. Now 9 PASS, 6 CONCERNS, 0 FAIL.
- **Process note:** the earlier session skipped the step-6 question on which CONCERNS to accept before revising. All items were revised instead.

## Owner decision
**Approved with changes** on 2026-10-17. In the owner's words: "1. a) Continue. 2. a) Approve with changes. 3. a) Exit 1 and print the row for me to paste by hand." The owner also approved each money-flagged item:
- WI-004: "4. a) Approve."
- WI-005: "5. a) Approve — I'll confirm the OneDrive backup before it starts."
- WI-006: "6. a) Approve."
- WI-010: "7. a) Approve."
- WI-013: "8. a) Approve — the spend is capped at 6 drafts."

Changes applied before recording:
- Q-036 in WI-010: a failed `runs.csv` append exits 1 and prints the row to paste.
- WI-010 prints the blocks after a failed draft write.
- WI-001 AC-5: an `a.PDF`-only folder, and both PDF passwords set.
- WI-015 AC-1: the test patches `drafter.etsy_rules`.

Re-check: WI-001-readiness-4 CONCERNS (R1, R4 only), WI-010-readiness-4 CONCERNS, WI-015-readiness-3 PASS. All 17 artifacts are approved at 1.0, and the next phase is 5-enablement.

**Accepted CONCERNS** (from the latest records):
- WI-001: R1 and R4 open.
- WI-005: R5 open.
- WI-008: R2 open, plus the two choices that depend on R2.
- WI-013: R3 and R4 open.
- WI-010, double failures in one run:
  - whether the blocks print when the draft write and then the append both fail;
  - which messages go to stderr;
  - no `StoppedError` test on the append.

  Raise these at WI-010's JIT check, or through `/ai-lab:change-request`.
