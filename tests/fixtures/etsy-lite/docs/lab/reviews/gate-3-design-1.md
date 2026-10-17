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
| design | 0.2 | [design](../03-design/design.md) |
| ADR-0001 | 0.2 | [ADR-0001 — AI provider and model](../decisions/ADR-0001-model-and-provider.md) |
| ADR-0002 | 0.2 | [ADR-0002 — Draft output contract](../decisions/ADR-0002-draft-output-contract.md) |
| ADR-0003 | 0.2 | [ADR-0003 — PDF text input](../decisions/ADR-0003-pdf-text-input.md) |

Approving an ADR accepts its decision.

## Decisions made in this phase
- **Shape.**
  - A local Python CLI in WSL, run on demand.
  - Each run makes one Anthropic Messages API call that returns structured JSON.
  - The tool then assembles the description, checks it, and writes a new draft file plus a `runs.csv` row.
  - `drafter copy` puts one block on the Windows clipboard (Q-020).
  - No Etsy calls, no images, no keyword data, nothing scheduled.
- **ADR-0001:** Anthropic API (Q-018) with `claude-opus-5-5` (Q-026). Cost is about $0.28 a draft, so about $2.84 a month at 10 drafts and $5.68 at 20.
- **ADR-0002:** the model returns a title, tags and one section per template heading. The code fixes the layout (R-004), and a local Checker enforces the Etsy limits and the content rules.
  - Template markers `=== TEMPLATE ===` / `# ` headings (Q-023). You make the one-time edit to the style file.
- **ADR-0003:** PDF input is text extracted with pypdf, capped at a page boundary. The provisional cap is 60,000 characters (A-010).
- **Cost controls:**
  - The €15 guard on the logged cost (R-011).
  - `eur_per_usd` comes from your card statement and is updated monthly (Q-024).
  - The Console spend limit is the dollar value of €20 (NFR-003).
- **Number rule (Q-025, your choice c).** A number passes if it appears in notes.txt or in the PDF text. A number that contradicts notes.txt is a blocking flag, even if the PDF contains it, and so is any number found in neither.
- **Provider terms (RISK-005 condition met).** The Commercial Terms say Anthropic may not train on your inputs or outputs, and you own the outputs. API data is deleted within 30 days, with exceptions. Both sources are cited in design [Data](../03-design/design.md#data).
- **Build estimate:** 18–23 h, within C-08's 16–24 h. `show` (part of R-009) is dropped first.
- **Supersedes:** none. No approved constraint, scope line or quality value changes.

## Open questions
- None blocking. Q-018 to Q-026 are all answered (design, Open design questions).
- Measured in the first work item and the pilot:
  - A-010: the PDF text cap.
  - A-011: tokens per draft.
  - A-012: whether `clip.exe` keeps non-ASCII characters. The fallback is PowerShell `Set-Clipboard`.
  - A-013: whether a draft takes 2 minutes or less with Opus.
  - A-014: whether notes.txt states facts as a number followed by a unit word.
- C-09 still applies: the Etsy rules are re-verified at plan, including whether tags may contain non-ASCII letters.

## Risks to accept
- No new risks. RISK-005 stays accepted, and its condition (no training on inputs) is now met with a citation.

## Check and review results
- **lab_check:** 0 errors, 2 warnings.
  - brief.md is 128 lines against a 110-line budget (carried from GATE-2).
  - design.md is 251 lines against a 220-line budget. The overrun comes from the per-component detail and the full verification table, which work items link to.
- **Reviewers:** none at the Lite tier for 3-design (tiers.json).

## Owner decision
**Approved** on 2026-10-17. In the owner's words: "a) Approve. The design matches what I want — local script, no Etsy calls, Claude API." The design and ADR-0001 to ADR-0003 are approved at version 1.0, and the next phase is 4-planning.
