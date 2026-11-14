---
id: gate-3-design-1
type: review
subject: GATE-3
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# GATE-3 — Design

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| design | 0.3 (becomes 1.0 on approval) | [design](../03-design/design.md) |
| ADR-0001 | 0.3 | [orchestration and workspace](../decisions/ADR-0001-orchestration-and-workspace.md) |
| ADR-0002 | 0.3 | [speech-to-text and clean transcript](../decisions/ADR-0002-speech-to-text-and-clean-transcript.md) |
| ADR-0003 | 0.2 | [local LLM runtime and model](../decisions/ADR-0003-local-llm-runtime-and-model.md) |
| ADR-0004 | 0.3 | [grounded generation](../decisions/ADR-0004-grounded-generation.md) |
| ADR-0005 | 0.3 | [review files and approval](../decisions/ADR-0005-review-files-and-approval.md) |
| ADR-0006 | 0.3 | [cover generation](../decisions/ADR-0006-cover-generation.md) |
| ADR-0007 | 0.3 | [book production toolchain](../decisions/ADR-0007-book-production-toolchain.md) |

Approving an ADR means its decision is accepted. No ux.md (neither profile has `ux: true`); no threat model (Standard).

## Decisions made in this phase
- **Shape:** one `pod` Python CLI inside WSL2 Ubuntu, Python 3.12 (Q-036). Data lives in `~/podcast-data`, outside git and OneDrive (Q-039). The owner tunes only config and text files (Q-037), reviews Markdown files in their own editor and runs `pod approve` (Q-038).
- **Engines** (installed only, one at a time on the GPU):
  - faster-whisper large-v3 (ADR-0002);
  - `llama-server` with Mistral Small 3.2 24B GGUF (ADR-0003, Q-040);
  - ComfyUI with SDXL and IP-Adapter, using Rijksmuseum PD/CC0 references only (ADR-0006, Q-042).
- **The LLM proposes, code decides** (ADR-0004):
  - chapters are placed by paragraph number;
  - every name, date and number in chapter titles and notes is grounded in the transcript;
  - M-03 counts every unsupported claim.
- **Review and approval** (ADR-0005, Q-041):
  - inline `⟦…⟧` flags plus a list at the top;
  - a fixed approval order;
  - backup on every approve;
  - stale marks instead of silent rewrites;
  - `approve` never starts GPU work.
- **Covers:** the scene comes from the episode title plus the chapter titles (Q-050). The unattended run uses the validated proposed titles, and only a candidate built from the approved titles can be approved (Q-052). Output switches cover KC-01, KC-02 and KC-03; series covers are approved per episode.
- **Missing libraries:** built-in Python fallbacks; nothing is installed (Q-051, C-08 unchanged).
- **NFR-011:** recorded as your reading — no connection leaves the PC, and loopback to local engines is allowed (Q-048). The NFR text and its network-off test are unchanged, so there is no Supersedes line.
- **Release 2** (ADR-0007, Q-044, Q-046, Q-047):
  - toolchain: Pandoc + LuaLaTeX, EPUB3, EB Garamond;
  - book text: timestamps dropped;
  - paper: cream;
  - `pod book build` refuses to run until the C-06 entries (including the free-transcript choice), the C-12 entries and legal reading 5 are recorded.
- **Please confirm in your answer, from the architect's last pass:** on `approve chapters --replace`, the chapter list and ID3 copy that chapter approval produces are *replaced*; the old files are kept in `approved/replaced/<date>/`. Approved notes and covers built from the old titles are only marked stale.
- **No Supersedes lines. No approved artifact edited. No change request raised.**

## Open questions
<!-- optional -->
- Q-024 (`episodes.csv` path and separator) and Q-032 (podcast host): not blocking, given at first run.
- Q-043: the evaluation episode numbers, picked by you at the first evaluation work item, before any tuning run.
- First-run checks, not blocking: installed engines, libraries and flags (`pod doctor`); WSL memory limit.
- Release 2 only: A-019 (TeX Live licence; tug.org returned 403); whether Pandoc writes accessibility metadata; EPUBCheck, `pdffonts` and Pillow CMYK; KDP's acceptance of an RGB wraparound cover.

## Risks to accept
<!-- optional -->
None new in this phase. "Risks accepted in this phase" is empty. RISK-012 stays accepted from GATE-2.

## Check and review results
- **lab_check:** 0 errors, 1 warning. ADR-0005 is 68 lines against a 60-line budget, 13 % over and under the 25 % trim threshold. open-gate: 0 errors.
- **gap-auditor pass 1** ([design-audit-1](design-audit-1.md)): FAIL (1 blocker, 11 majors, 15 minors). All fixed (Q-048 to Q-051).
- **Pass 2** ([design-audit-2](design-audit-2.md)): CONCERNS (0 blockers, 3 majors, 8 minors). All fixed on your "fix all now" (Q-053). As the gate procedure allows, no third pass ran, so the pass-2 fixes are not re-audited.
- **Price of the audit fixes:** about 5.5 h of release-1 build work in total. Most of it is needed to meet NFRs and requirements already approved.

## Owner decision
Approved, 2026-10-17. Owner's words: "1 (Q-054): Replace them as part of the same command, keeping old files in approved/replaced/<date>/. 2: Approve GATE-3." · design@1.0, ADR-0001@1.0 – ADR-0007@1.0 · next phase 4-planning.
