---
id: design-audit-1
type: review
subject: 3-design
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
basis: []
date: 2026-10-17
---

# audit review — 3-design

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

Artifacts audited: design@0.1, ADR-0001@0.1 to ADR-0007@0.1, with owner decisions Q-036 to Q-047 recorded (pass 1 of 2). lab_check at audit time: 0 errors, 0 warnings.

## Verdict
FAIL: 1 blocker (ADR-0005 runs the backup later than NFR-010 and the design require) and 11 majors.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | ADR-0005#decision vs NFR-010, design#operability | Backup runs only once all outputs of an episode are approved; NFR-010 requires it after each approval, so an approved transcript can sit without a backup (RISK-020). | design: backup on every `approve`; only the intermediate deletion waits for the last approval |
| 2 | major | design S5/S6, ADR-0006 step 1, R-010, R-008 | The cover scene comes from the show-notes summary, but notes can be dropped (KC-01/KC-02) while covers stay. There are no drop modes (notes switch, KC-03 fallback cover, the meaning of "all outputs approved" after a drop). | design (owner Q) |
| 3 | major | ADR-0004 grounding candidates, ADR-0002 unknown-name flag, R-003, M-03 | Sentence-initial capitalised words are skipped, so a leading invented name in a chapter title or a summary sentence is never checked; weakens R-003 and ADR-0004's stated reason. | design: check sentence-initial capitalised words unless the same word also appears in lowercase in the transcript |
| 4 | major | design#evaluation M-03 row | Unclear whether check-flagged claims count toward M-03; counting only the unflagged ones would redefine an approved metric. | design (owner Q) |
| 5 | major | design#security vs NFR-011 | NFR-011 read as "no connection leaving the PC", so the loopback calls to local engines are allowed; no owner answer or Supersedes line records it. | design (owner Q) |
| 6 | major | ADR-0005 approve step 4, ADR-0004, NFR-007, R-009 | Approval order undefined: approving chapters rewrites already-approved notes; notes may be approved with unapproved chapters; the grounding re-check may run before the transcript is approved. | design (owner Q) |
| 7 | major | ADR-0001 Option A vs design#models-and-assets, C-08 | ADR (stdlib + PyYAML) and design (mutagen, Pillow) disagree; none is confirmed installed and C-08 forbids installing; no fallback for R-006, NFR-014 or the YAML configs. | design (owner Q) |
| 8 | major | design#verification-strategy | No verification for R-001 (paragraph timestamps), R-009, R-011, R-012 (`--only`), R-014 (book wording diff); no method for NFR-027, NFR-029, NFR-035. | design |
| 9 | major | design#verification-strategy vs NFR-034 | NFR-034 grouped with the release-2 checks, although it must be checked before the waitlist opens (KC-04 precedes release 2). | design |
| 10 | major | ADR-0007 gate check vs C-06, RISK-008 | The gate file lacks the free-transcript decision (Q-016, C-11) that C-06 requires. | design: add a free-transcript field |
| 11 | major | design#s0-preflight, NFR-002, Q-039 | WSL ext4 free space may not reflect the host drive (https://learn.microsoft.com/en-us/windows/wsl/disk-space); WSL2 memory limit vs 64 GB (https://learn.microsoft.com/en-us/windows/wsl/wsl-config); no first-run disk figure; no free-VRAM threshold. | design |
| 12 | major | design#integrations vs ADR-0006 (Q-042) | The owner chose "Rijksmuseum only"; the design says "others per file" and ADR-0006 keeps the Met as a candidate. | design: align |
| 13 | minor | ADR-0001 interface sketch vs design | The command list lacks `pod backup`, `pod eval m09`/`names`, `pod book margin` and a re-run-from-record command (NFR-006). | design |
| 14 | minor | design#licensing-and-attribution | "No GPL obligation on outputs" is an unsourced legal reading; cite GPL-3.0, GPL-2.0 and the FSF FAQ. | design |
| 15 | minor | design S0 and #operability, NFR-013 | Unclear whether `pod run` refuses real episodes until the held-out re-run is recorded; WSL's own updates are missing from the no-auto-update list. | design |
| 16 | minor | various | 11 more minor findings: cover file name inconsistent (`cover.jpg` vs `<ep>-cover.jpg`); R-003 threshold "fixed at design" but tunable; no fallback if LLM text differs on re-run (NFR-006); no source URL for the CTranslate2 Whisper conversion; source of R-002 punctuation not stated; chapter 1 "00:00:00" vs paragraph 1 timestamp; NFR-035 has no design answer; reference image storage and backup not stated; KC-02 attempt count includes `chapters.yaml`; digital-product listing content and preview images section missing (R2); cutting cover settings for NFR-001 after KC-03 would invalidate the frozen workflow. | design |

## Coverage
Every universal, processing-pipeline and digital-product checklist line is covered or justified not applicable (availability; security authN/authZ). Details are in the auditor's report: the items at risk are cross-referenced to findings #1, #2, #4–#7, #9, #11 and #14.

## Owner questions raised
1. NFR-011 and loopback to the local engines: record the reading (Q) · change request · strict reading. Recommended: record it as a reading.
2. Cover input when the notes are dropped: internal summary · title + chapter titles · title only. Recommended: title + chapter titles.
3. What M-03 counts: every unsupported claim (as approved) · only unflagged ones (Supersedes). Recommended: every claim.
4. Approval order: notes after transcript and chapters · any order. Recommended: enforced order.
5. Python libraries possibly missing (C-08): check now, stdlib fallbacks · change request to C-08 · drop R-006 if mutagen is missing. Recommended: check now, stdlib fallbacks.
