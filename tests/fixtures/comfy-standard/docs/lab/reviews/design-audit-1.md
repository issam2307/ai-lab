---
id: design-audit-1
type: review
subject: 3-design
kind: audit
verdict: CONCERNS
reviewer: ai-lab:gap-auditor
basis: []
date: 2026-10-17
---

# audit review — 3-design

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only.
     Readiness records: set `basis` to the output of `lab_check.py basis <WI>` at review time — the JIT check compares it. -->

## Verdict
CONCERNS — no blockers, 6 majors; worst: repo not on the USB backup, NFR-018's interrupted-export clause unanswered, KC-05 has no decision statistic. Audited: design@0.1, ADR-0001…ADR-0007@0.1 against brief@1.0, nfr@1.0, risks@1.0, challenge@1.0 (lab_check: 0 errors, 0 warnings). Not re-raised (already with the owner): (a) NFR-002 change request for ADR-0007 option A; (b) buyer data in the Shopify orders export; (c) A-016 proxy as a choice.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | design#storage-layout, #overview vs NFR-015, NFR-020 | NFR-015 requires the license register and pinned environment description on the weekly USB copy; the design backs up only `<DATA>`. Register, `env.lock.json`, workflows, schema and `wclab` live only in the repo and the GitHub remote, so the NFR-020 rebuild depends on GitHub and the backup check never covers the register. | design (`wclab backup` writes a `git bundle` to USB) or change-request on NFR-015 — owner Q2 |
| 2 | major | NFR-018; design#verification-strategy | NFR-018's first clause ("an interrupted or failed run never produces a master marked kept") has no design answer or test; only training checkpoints are covered. A partially written master can remain after an interrupted export. | design: temp file → verify → rename → record hash; `listing-check` re-hashes; kill-during-W2/export test |
| 3 | major | design#shop-comparator-m-04 vs KC-05 / M-04 | No decision statistic: KC-05 is an aggregate ("15 listings sell fewer units per listing than the median"), the design compares listing by listing with no rule, so KC-05 is not computable. | design + owner Q1 |
| 4 | major | design A-016; #shop-comparator-m-04 | A-016's test cannot fail (a first order is always on or after go-live); the go-live → first-order lag that inflates the comparator is never measured; the bias pushes KC-05 toward a wrongful "do not scale" for G-02. | design: record the lag against an owner-set limit — owner Q3 |
| 5 | major | design#determinism-rules; W1/W2 `VAEDecode`, `ImageUpscaleWithModel` | Determinism rules miss memory-dependent code paths: verify at the pinned tag whether ComfyUI falls back to tiled VAE decode on OOM (`comfy/sd.py`) and halves upscale tile size on OOM (`comfy_extras/nodes_upscale_model.py`). If so, pixels depend on free VRAM and NFR-006 / KC-07 can fail intermittently; the NFR-009 "no OOM" check would not catch a fallback warning. | design: explicit fixed-tile nodes, or `record`/`regen` reject runs whose log shows a fallback |
| 6 | major | design#w3-character-set step 1; ADR-0007 Consequences; design#overview | Bootstrapping "may run once C-01 is met"; brief Scope and Q-031 say Stage 2 starts only after KC-03 **and** KC-01 pass. Stage 2 hours could start before the 18-h checkpoint, undoing the RISK-011 mitigation. | design (design + ADR-0007 wording) |
| 7 | minor | design#w1-gen-candidate; NFR-009 | Reading "20-image candidate batch" as 20 queue items changes what the approved check proves (one-image peak VRAM, not 20 latents); documented but not put to the owner. | owner Q4 |
| 8 | minor | R-009; ADR-0005 Consequences | R-009 "refuse to run": refusal is at queue/record/export, but the ComfyUI UI runs any file in `<DATA>/models`; `doctor` only lists unregistered files. State the interpretation or make `doctor` block the session. | design |
| 9 | minor | ADR-0002 Decision (`--output-directory <DATA>/comfy-out`) vs design#storage-layout | `comfy-out/` has no storage row, retention or backup rule, and no step moves outputs into `designs/D-nnnn/candidates/`. | design |
| 10 | minor | ADR-0003; design#components "Training environment"; NFR-007, NFR-020 | The sd-scripts venv is in no env lock and unchecked by `doctor`; the Python 3.10 installer is not archived in `<DATA>/env`; ADR-0002 rejected option C partly for needing a Python install that ADR-0003 needs anyway. | design |
| 11 | minor | design#run-record; #training-run | Run-record schema lacks the custom-node field R-006 / NFR-005 require (needed once ADR-0004 fallback B is adopted); manifest fields omit NFR-002's rights note and subset used. | design |
| 12 | minor | design#verification-strategy, NFR-003 | `listing-check` reads local files and cannot see the C-11 label in the Shopify description; state that it asks the owner to confirm and records it. | design |
| 13 | minor | RISK-009; design#storage-layout `logs/` | RISK-009's "comments and complaints logged" has no log or step. | design (`logs/comments.csv`, no buyer names) |
| 14 | minor | design#evaluation, M-01 | Blind pack: the owner can recognise the 42 scans; scans need crop-to-aspect, one format, stripped metadata; record the recognition limit. | design |
| 15 | minor | design#evaluation; #compute-budget | M-06 and M-07 have no protocol or log location; whether electricity enters `cost.csv` for NFR-011 is unstated. | design |
| 16 | minor | design#operability; C-09 | Recurring operations time (doctor, weekly backup, monthly checks, cloud checkpoint downloads) not estimated against C-09. | design |
| 17 | minor | design#storage-layout `env/` | Retention "while in use + 1" relies on one reference master per update; does not cover W3 with two LoRAs. | design |

## Coverage
| Checklist line | Source | Covered by | Status |
|---|---|---|---|
| Performance | universal | NFR-008, NFR-009 (reading, #7) | covered |
| Availability | universal | nfr#not-applicable; NFR-020 | n-a justified |
| Security | universal | NFR-016, NFR-023; design#security | covered |
| Privacy and personal data | universal | nfr#not-applicable; design#shop-comparator-m-04 | n-a unjustified — orders export (known item b); #13 |
| Legal and compliance | universal | NFR-001–004; RISK-001, RISK-006, RISK-008; ADR-0001 | covered |
| Platform terms | universal | Shopify AUP; RunPod billing; GitHub limits; HF page | covered |
| Operating cost | universal | nfr#operating-cost; design#compute-budget; NFR-011, NFR-022 | covered (#15) |
| Operations and support | universal | NFR-007, NFR-019; design#operability | covered |
| Failure modes and recovery | universal | NFR-018 (training only), NFR-020, RISK-003 | missing for generation/export (#2) |
| Data | universal | NFR-014, NFR-015; design#storage-layout | missing in part (#1, #9) |
| Third-party dependencies | universal | nfr#third-party-dependencies; design#integrations | covered |
| Owner workload | universal | M-03, M-10, C-09, RISK-010, Q-032 | covered (#16) |
| Model/LoRA licenses, output ownership | processing-pipeline | NFR-001, RISK-005, ADR-0001, ADR-0004 | covered |
| Training-data rights; likeness/trademark; content policies | processing-pipeline | NFR-002, C-05, Q-028, Q-036, NFR-019, RISK-007 | covered (known item a) |
| Reproducibility | processing-pipeline | NFR-005–007; design#run-record, #determinism-rules | covered, gaps #5, #11 |
| Compute cost; throughput | processing-pipeline | NFR-010, NFR-011, NFR-022; design#compute-budget | covered |
| Storage and retention | processing-pipeline | NFR-014; design#storage-layout | covered, gap #9 |
| Safety filters / moderation | processing-pipeline | nfr#not-applicable | n-a justified |
| Custom-node dependency risk | processing-pipeline | NFR-017, RISK-002, ADR-0002 | covered |

## Questions for the owner
1. Which statistic decides KC-05? A. mean of the 15 vs comparator (Recommended) · B. median of the 15 · C. owner-set share at or above the comparator.
2. How does the repo reach the USB drive? A. weekly `git bundle` by `wclab backup` (Recommended) · B. rely on GitHub via a change request on NFR-015.
3. How is the A-016 proxy tested? A. record go-live → first-order lag on 3 listings against an owner-set limit (Recommended) · B. no lag test, accept the bias.
4. How is the NFR-009 reading settled? A. fold into the NFR-002 change request (Recommended) · B. accept as interpretation at GATE-3 · C. also test a real 20-latent batch.

## Owner responses
<!-- Filled by the design skill after the owner answers: fix · accept as RISK-nnn · defer as Q-nnn, per blocker and major. -->
2026-10-17:
| # | Response | Owner's words |
|---|---|---|
| 1 | fix — weekly `git bundle` of the repo to USB | Q-042: "#1, #2, #5 and #6 — fix all four." |
| 2 | fix — safe master export + kill-during-export test | Q-042 (same) |
| 3 | fix — KC-05 statistic = mean 8-week units of the 15 vs the comparator | Q-041: "A. The average 8-week units of the 15 AI-assisted listings (Recommended)." |
| 4 | accept — no gap test; bias toward "do not scale" accepted; RISK entry deferred to the next risks.md change request (deferred.md) | Q-043: "B. No gap test — I don't know my listings' go-live dates, so I accept that KC-05 may lean toward "do not scale"." |
| 5 | fix — memory-independent decode/upscale | Q-042 (same) |
| 6 | fix — Stage 2 bootstrapping only after KC-03 and KC-01 | Q-042 (same) |
| 7 (minor) | accept the reading at GATE-3 | Q-044: "A. Accept the reading at GATE-3 (Recommended) — a "batch" for me is a queue of 20 images, one per seed." |
| 8–17 (minor) | fix in the same revision pass (no objection raised) | — |
| privacy (coverage) | export outside `<DATA>` and repo, counts only, deleted after use | Q-045: "A. Download the export outside the data folder and repo, keep only per-listing counts, delete the export (Recommended)." |
