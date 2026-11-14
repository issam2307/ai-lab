---
id: definition-audit-1
type: review
subject: 2-definition
kind: audit
verdict: CONCERNS
reviewer: ai-lab:gap-auditor
basis: []
date: 2026-10-17
---

# audit review — 2-definition

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only.
     Readiness records: set `basis` to the output of `lab_check.py basis <WI>` at review time — the JIT check compares it. -->

## Verdict
CONCERNS — no blockers, 10 majors; worst: training-data rights, backup scope, cloud-spend enforcement, the shop-test comparator, Stage 2 hour budget. Audited: brief@0.1, nfr@0.1, risks@0.1 (lab_check: 0 errors, 1 warning — RISK-009 acceptance pending).

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | brief C-05, C-01; NFR-002; A-014, Q-016 | Unstated whether any of the 42 training scans show publisher-set characters or publisher-commissioned art; Stage 1 training could use them before KC-01/Q-016 resolve, making NFR-002's "owner's own work" unverified. | define — owner question |
| 2 | major | NFR-001; C-04 | NFR-001 demands a commercial-output clause from code licenses (MIT/GPL have none); ComfyUI core and the training tool missing from its list. | define — split model vs. code licenses |
| 3 | major | NFR-015 vs NFR-020; operating cost; third-party base-model row | Backup omits base-model/upscaler weights, pinned node source and wheels, and the 42 scans; after disk loss re-generation and rebuild fail if a download is gone. | define — widen NFR-015 |
| 4 | major | NFR-010, NFR-011; C-08; KC-02 | 3 attempts × €30 = €90 vs €50/month; proofs also in that month; no spend cap or alert on the cloud account; hourly billing uncapped if a pod is left running. | define — owner question + spend-cap NFR |
| 5 | major | M-04; R-011 | Two comparators mixed (same-8-weeks median vs pre-build baseline); listing age confounds; R-011 does not capture the comparison data. | define — owner question |
| 6 | major | brief Stage 2; C-09, C-13; KC-03, KC-04; NFR-020 | ~36 h by 2026-11-28, 18 h used by the shop path; Stage 2 and the rebuild/restore/reproducibility checks have no hour budget; no risk for Stage 2 overrun. | define — owner question + RISK |
| 7 | major | M-03; RISK-010 | Manual Shopify listing time excluded from M-03 though flagged in challenge (5)/(10); RISK-010 relies on M-03. | define — add a total-time metric |
| 8 | major | C-05; NFR-002 vs R-012, KC-02 | "Exactly the 42 … nothing else" forbids subsets/captions for retries and any extra training input R-012 might need. | define — reword C-05; R-012 inputs decided in design |
| 9 | major | NFR-009 vs NFR-010, NFR-021; C-07 | NFR-009 requires training without OOM yet the cloud path exists for when it fails; its verification never runs training; C-07 lacks the Q-027 exception. | define |
| 10 | major | nfr (no row) | No NFR on secrets (HF token, cloud API key); workflow JSON archived per NFR-005 can contain keys. | define — add NFR |
| 11 | minor | NFR-019 | Traces C-13 (18-h checkpoint) for "nothing published automatically"; source is the non-goal (Q-001). | define |
| 12 | minor | RISK-001 | Still says jurisdiction unverified; Q-023 answered EU. | define |
| 13 | minor | M-01 | "Blind" review not blind without mixing in real scans; who shuffles not stated. | define |
| 14 | minor | operating cost | A3 proofs without unit cost; USD→EUR conversion unsourced; electricity is an EU average, not the owner's tariff. | define |
| 15 | minor | C-02 | No decision rule attached to the baseline export. | define |
| 16 | minor | NFR-016 | Version thresholds without advisory link. | define |
| 17 | minor | NFR-012 | A3 pixel size forced on publisher files; Q-010 gives none for them. | define |
| 18 | minor | brief assumptions | A-003, A-005 missing; A-005 has no stop rule. | define |
| 19 | minor | nfr not applicable (privacy) | RISK-009 comment log and NFR-004 correspondence may hold names. | define |
| 20 | minor | M-05 / KC-04 | No owner or date for writing the consistency checklist. | define |

## Per criterion
<!-- optional -->
<!-- Acceptance: one row per AC and per DoD line. Readiness: one row per sizing rule. -->
| Criterion | Result (MET / NOT MET / NO EVIDENCE · PASS / FAIL) | Evidence |
|---|---|---|
| Universal checklist (13 lines) | 12 covered or n-a justified; secrets missing (#10) | auditor coverage table |
| processing-pipeline checklist (7 lines + sub-lines) | all covered or n-a justified, with gaps #1–#4, #8 | auditor coverage table |

## Owner decision
2026-10-17: findings 2, 3, 7–20 fixed by define without an owner decision (wording, scope, traces, derived values). Findings 1, 4, 5, 6 decided by the owner in definition round 3: #1 "None of them — the 42 scans are my own paintings and I hold all rights to them." (Q-028) · #4 "Hard cap: prepaid balance set to what is left of the €50 that month (Recommended) — €50/month total is my limit." (Q-029, NFR-022) · #5 "Hand-painted listings' first 8 weeks after going live (Recommended)." (Q-030, Supersedes KC-05) · #6 "Stage 2 gets its own 12 h, after KC-03 and KC-01 both pass; KC-04 moves to 2026-11-28 (Recommended)." (Q-031, Supersedes KC-04, RISK-011). All fixed; no second pass (first pass had no FAIL and no blockers).
