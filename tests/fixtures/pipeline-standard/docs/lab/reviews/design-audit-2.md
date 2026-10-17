---
id: design-audit-2
type: review
subject: 3-design
kind: audit
verdict: CONCERNS
reviewer: ai-lab:gap-auditor
basis: []
date: 2026-10-17
---

# audit review — 3-design

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

Artifacts audited: design@0.2, ADR-0001@0.2 to ADR-0007@0.2, after the design-audit-1 fixes (Q-049) — pass 2 of 2, no third pass at this gate. lab_check at audit time: 0 errors, 0 warnings.

## Verdict
CONCERNS: no blockers, 3 majors, 8 minors. From pass 1, #1–#15 are resolved, and 10 of the 11 minors in #16 are resolved; the R-003 threshold minor is partly resolved (finding 4 below).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | ADR-0005 step 4 (chapters), ADR-0006 step 1, design#approve-stage vs S0, NFR-002, NFR-013, NFR-007 | The S5–S6 GPU re-run inside `pod approve chapters` skips S0 (disk/VRAM checks, update gate, pending-backup block), and an S6 failure during `approve` is undefined. | design (owner Q2) |
| 2 | major | design S0 update gate, run record, operability vs NFR-013, NFR-006, RISK-014 | The NVIDIA driver and CUDA version are not in the run record, so the update gate cannot see a driver change; it is not stated whether model SHA-256 changes trigger the gate. | design: record driver and CUDA (`nvidia-smi`); the gate compares tools, driver and model hashes |
| 3 | major | ADR-0004 re-checks, ADR-0005 vs G-02, M-03, R-009 | Chapters approved before the transcript whose title later fails the re-check are only reported: the ID3 copy, chapter list and cover stay final with an unsupported claim. | design (owner Q3) |
| 4 | minor | ADR-0002 vs R-003 | The threshold may change during tuning by editing the ADR, which will be approved; no change path is named. | design (owner Q5) |
| 5 | minor | ADR-0006 step 1, design#owner-tunable-files, NFR-006, NFR-010 | `work/cover-prompt.txt` is owner-editable but not listed, versioned or backed up, and may be overwritten; `book.yaml` and `config/tools.yaml` are missing from the list. | design |
| 6 | minor | design#output-modes, ADR-0006 KC-03 fallback vs NFR-019 | In series-cover mode the cover is copied to `approved/` with no per-episode approval. | design (owner Q4) |
| 7 | minor | ADR-0005 step 4 | `approve chapters --replace` vs the approved ID3 copy, chapter list and cover from old titles: rewrite or stale is not stated. | design |
| 8 | minor | design#episode-files, ADR-0001 `pod rerun` vs NFR-006, NFR-010 | After the input copy is deleted, where `pod rerun` gets audio matching the record's SHA-256 is not stated; retention of `work/` is not stated. | design |
| 9 | minor | design#evaluation, verification vs M-04, RISK-023 | The M-04 errata log has no file or place in the design. | design |
| 10 | minor | design#verification-strategy | R-005, R-008, R-010, R-013, R-015–R-017 and R-019 are verified only indirectly; acceptable at Standard. | design |
| 11 | minor | design#formats-and-packaging, ADR-0007 | CMYK wraparound cover with no named installed conversion tool; KDP only recommends CMYK. | design |

## Coverage
Every universal, processing-pipeline and digital-product checklist line is covered or justified not applicable. The lines touched by findings 1, 2, 6 and 8 are cross-referenced in the auditor's report.

## Owner questions raised
1. (Pending from the architect) Cover candidates built from validated proposed chapter titles, rebuilt if the titles change: confirm · covers only after chapter approval (change request). Recommended: confirm.
2. Rebuilding covers when the approved titles differ: `approve` marks them stale and the next `pod run` rebuilds them through S0 · `approve` runs S0 and S5–S6 itself. Recommended: mark stale.
3. A chapter title fails the later re-check: mark the chapters and dependents stale and block dependent approvals · report only, accepted risk. Recommended: mark stale.
4. Series-cover mode and NFR-019: per-episode `approve cover series` · one-time approval as a reading. Recommended: per episode.
5. R-003 threshold after design approval: changes only via change request, on tuning episodes, before the freeze · freeze 0.50 now. Recommended: via change request.
