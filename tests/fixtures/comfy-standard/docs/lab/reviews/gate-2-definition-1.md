---
id: gate-2-definition-1
type: review
subject: GATE-2
kind: gate
verdict: approved-with-changes
reviewer: owner
date: 2026-10-17
---

# GATE-2 — Definition

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| brief | 0.1 | [02-definition/brief.md](../02-definition/brief.md) |
| nfr | 0.1 | [02-definition/nfr.md](../02-definition/nfr.md) |
| risks | 0.1 | [risks.md](../risks.md) |

## Decisions made in this phase
- 4 goals (G-01 shop printables in own style · G-02 scale decision on measured sales · G-03 publisher sets without contract breach · G-04 traceable, exactly re-creatable images); 10 metrics; 14 requirements — 11 must, 2 should, 1 could (Q-022).
- Scope: Stage 1 shop test first; Stage 2 publisher path in this delivery, gated on KC-01 (Q-020), with its own 12 h after KC-03 and KC-01 pass (Q-031).
- **Supersedes KC-04** — check date 2026-11-28 (was 2026-11-21) — Q-031.
- **Supersedes KC-05** — comparator = median hand-painted listing in its own first 8 weeks (baseline export); same-8-weeks median for context only — Q-030.
- Owner time ≤ 30 min per shop design (M-03, Q-019); ≤ 60 min incl. listing (M-10, derived from C-09).
- Shop volume sized for ≤ 22 designs/month; A-008 stays unconfirmed (Q-021).
- EU-based, EU buyers → EU AI Act Art. 50(4) applies from 2026-08-02; covered by the C-11 label shown at first exposure (Q-023, NFR-003).
- Backup: weekly to an external USB drive kept away from the PC, incl. scans, weights and pinned node source (Q-024, NFR-015).
- Machine time: ≤ 60 s per candidate, ≤ 10 min per A3 upscale, overnight batches allowed (Q-025, NFR-008).
- Rejected candidates deleted after 90 days; run records kept forever (Q-026, NFR-014).
- Training local first; cloud only after a failed local attempt, ≤ €30/run, data deleted after each run (Q-027, NFR-021); €50/month hard cap via prepaid balance (Q-029, NFR-022).
- Training set: the owner's 42 scans (any subset + captions); none shows publisher characters or commissioned art (Q-028, C-05).
- Model weights must license commercial use of local outputs; code licenses must allow local commercial use (C-04, NFR-001).

## Open questions
<!-- optional -->
- Q-014 — publishers' written confirmation (KC-01, by 2026-10-31) — blocking Stage 2 only, not the gate.
- Q-015 — Shopify sales-per-design export — blocking the first build hour (C-02), not the gate.
- Q-016 — ownership of set characters — blocking Stage 2 only.
- Q-017 — publishers' written acceptance criteria — no (M-07 detail).

## Risks to accept
<!-- optional -->
- RISK-001 — un-retouched shop pieces may lack copyright protection (EU and US); accepted for the 15-listing test only — owner accepted 2026-10-17.
- RISK-009 — buyer backlash to the "AI-assisted" label; accepted for the 15-listing test only — owner accepted 2026-10-17.
- All other risks (RISK-002 … RISK-008, RISK-010, RISK-011) have mitigate or avoid responses.

## Check and review results
lab_check: errors 0, warnings 0 · open-gate: 0 errors · reviewers: ai-lab:gap-auditor — **CONCERNS**, 0 blockers, 10 majors + 10 minors, all fixed (4 by owner decision Q-028 … Q-031) — [definition-audit-1](definition-audit-1.md). No second pass (no FAIL, no blockers).

## Owner decision
Approved with changes on 2026-10-17 — owner's words: "Approve with changes — in the brief, G-03's horizon still says "KC-04 by 2026-11-21"; I moved KC-04 to 2026-11-28, so it should say that." Change applied (G-03 horizon → KC-04 by 2026-11-28); lab_check re-run (0 errors, 0 warnings) and GATE-2 re-opened before recording. The owner's answer confirms Supersedes KC-04 and Supersedes KC-05. brief, nfr, risks become v1.0; next phase 3-design.
