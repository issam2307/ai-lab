---
id: backlog
type: backlog
status: draft
version: 0.1
depends_on: [brief, nfr, design, quality]
last_updated: 2026-10-17
---

# Backlog — watercolor-lora-pipeline

<!-- Written by ai-lab:backlog-planner. -->

## Milestones
<!-- optional -->
None — Standard tier. The first slice is WI-031…WI-042: one style LoRA to one exported A3 master and its exact re-generation, which tests KC-03 (first end-to-end run within 18 logged build hours) and KC-07 (pixel-identical re-generation), both due 2026-11-07.

## Epics
| ID | Epic | Requirements | Milestone |
|---|---|---|---|
| EP-01 | Runtime, license register and drift guard | R-009; NFR-001, NFR-007, NFR-016, NFR-017 | — |
| EP-02 | Style LoRA training and blind evaluation | R-001, R-010; NFR-002, NFR-010, NFR-018, NFR-021, NFR-022 | — |
| EP-03 | Generation, curation and A3 masters | R-002, R-003, R-004, R-005, R-006, R-013, R-014; NFR-005, NFR-008, NFR-009, NFR-011, NFR-012 | — |
| EP-04 | Re-generation, secrets, backup and rebuild | R-007, R-008; NFR-006, NFR-014, NFR-015, NFR-020, NFR-023 | — |
| EP-05 | Shop test | R-008, R-011, R-013; NFR-003, NFR-019 | — |
| EP-06 | Publisher path (Stage 2, gated on KC-03 + KC-01 and on WI-049) | R-012, R-013; NFR-004 | — |

## Delivery order
<!-- Topological order: every item comes in a later wave than each item it depends on. Items in one wave are parallel-safe (no shared files). -->
| Wave | Item | Epic | Depends on | Size |
|---|---|---|---|---|
| 1 | [WI-031](items/WI-031-install-comfyui-runtime.md) | EP-01 | — | M |
| 2 | [WI-032](items/WI-032-license-register-wclab-skeleton.md) | EP-01 | WI-031 | S |
| 3 | [WI-033](items/WI-033-wclab-doctor-env-lock.md) | EP-01 | WI-032 | M |
| 4 | [WI-034](items/WI-034-training-manifest.md) | EP-02 | WI-032 | S |
| 5 | [WI-035](items/WI-035-training-environment.md) | EP-02 | WI-033, WI-034 | S |
| 6 | [WI-036](items/WI-036-train-style-ta01-local.md) | EP-02 | WI-034, WI-035 | S |
| 6 | [WI-037](items/WI-037-wclab-queue-finalize.md) | EP-03 | WI-033 | M |
| 7 | [WI-038](items/WI-038-wclab-record-curate.md) | EP-03 | WI-037 | M |
| 7 | [WI-055](items/WI-055-runpod-ta01.md) (contingent) | EP-02 | WI-036 | S |
| 8 | [WI-039](items/WI-039-w1-candidate-workflow.md) | EP-03 | WI-036, WI-038 | S |
| 9 | [WI-040](items/WI-040-w2-a3-workflows.md) | EP-03 | WI-039 | S |
| 10 | [WI-041](items/WI-041-wclab-export-first-a3.md) | EP-03 | WI-040 | S |
| 11 | [WI-042](items/WI-042-wclab-regen-kc07.md) | EP-04 | WI-033, WI-041 | M |
| 12 | [WI-043](items/WI-043-blind-review-kc02.md) | EP-02 | WI-036, WI-039 | S |
| 12 | [WI-044](items/WI-044-a3-proofs-kc06.md) | EP-03 | WI-041, WI-042 | M |
| 13 | [WI-045](items/WI-045-listing-check.md) | EP-05 | WI-041 | S |
| 13 | [WI-056](items/WI-056-style-ta02.md) (contingent) | EP-02 | WI-036, WI-043 | S |
| 14 | [WI-046](items/WI-046-scan-secrets-pre-push.md) | EP-04 | WI-032 | S |
| 14 | [WI-057](items/WI-057-style-ta03.md) (contingent) | EP-02 | WI-056 | S |
| 15 | [WI-047](items/WI-047-backup-restore-retention.md) | EP-04 | WI-041, WI-046 | M |
| 16 | [WI-048](items/WI-048-wclab-shoplog.md) | EP-05 | WI-045 | M |
| 17 | [WI-049](items/WI-049-rebuild-drill.md) | EP-04 | WI-035, WI-042, WI-047 | M |
| 18 | [WI-050](items/WI-050-character-bootstrap.md) | EP-06 | WI-038, WI-039, WI-049 | S |
| 19 | [WI-051](items/WI-051-character-manifest.md) | EP-06 | WI-034, WI-049, WI-050 | S |
| 20 | [WI-052](items/WI-052-character-training.md) | EP-06 | WI-035, WI-049, WI-051 | M |
| 21 | [WI-053](items/WI-053-character-set-kc04.md) | EP-06 | WI-040, WI-044, WI-049, WI-052 | M |
| 22 | [WI-058](items/WI-058-kc04-iteration-2.md) (contingent) | EP-06 | WI-049, WI-052, WI-053 | M |
| 23 | [WI-054](items/WI-054-publisher-export-delivery-check.md) | EP-06 | WI-041, WI-045, WI-049, WI-053 | M |

**Wave notes**
- **Contingent items** (WI-055…WI-058) are delivered only when their trigger fires (stated in each Goal): WI-055 if WI-036 records a local NFR-010 failure; WI-056 if TA-01 scores < 6/10 at WI-043; WI-057 if TA-02 scores < 6/10; WI-058 if KC-04 iteration 1 scores < 10/12. If WI-055 runs, WI-039 waits for it. If WI-058 runs, WI-054 waits for it.
- **Inside the build window (by 2026-11-28):** waves 1–15 (WI-031…WI-047), 29 h, plus any triggered WI-055…WI-057.
- **After 2026-11-28 (Q-051):**
  - WI-048 `shoplog` (cut 2). It must run before the KC-05 check. Until then the owner fills `shop-test.csv` by hand through WI-045.
  - WI-049, the rebuild drill (cut 1).
  - Stage 2, WI-050…WI-053 and WI-058. It waits for WI-049 (Q-053, NFR-020), and for DoR R2 and R3.
  - WI-054, the publisher tools (cut 3). It runs once Q-040 is answered (DoR R5) and a set exists.
- **No first live listing before WI-047's restore test** (NFR-015), even though WI-045 comes earlier.
- **Shared planner conventions** (each item restates the part it uses):
  - **Commands:** one `wclab` command table in `cli.py` (WI-032). Node titles patched by `queue`/`finalize` and the top-level `"wf_version"` key stripped before posting (WI-037). One run record per candidate, moved to `keep/` at curation (WI-038).
  - **`local.toml` keys:** `style_lora` / `char_lora` (WI-031) pick the LoRAs in use. A new attempt therefore changes `local.toml`, not the W1/W3 graphs.
  - **RUNBOOK:** every `wclab` item adds its RUNBOOK section. Items that share a wave never both touch `pipeline/RUNBOOK.md`.

**Calendar (Q-052, owner time ~6 h/week plus ~2 h in weeks 1–3; Stage 2's 12 h counted inside the ~36 h, Q-051)**

| Week | Dates | Items | Hours | Checks due |
|---|---|---|---|---|
| 1 | 10-17 – 10-23 | WI-031, WI-032, WI-033 | 5.5 | DoR R1: C-02 export downloaded first |
| 2 | 10-24 – 10-30 | WI-034, WI-035, WI-036 (overnight run), WI-037 | 6 | — |
| 3 | 10-31 – 11-06 | WI-038, WI-039, WI-040, WI-041, WI-042 | 8.5 (heavier week, Q-052) | KC-01 10-31 (owner); KC-03 + KC-07 by 11-07 |
| 4 | 11-07 – 11-13 | WI-043, WI-044, WI-045 | 5.5 | KC-02 + KC-06 by 11-14 |
| 5 | 11-14 – 11-20 | WI-046, WI-047 | 3.5 | first listing after the WI-047 restore test |
| 6 | 11-21 – 11-27 | (WI-055…WI-057 if triggered) | 0–4.5 | KC-04 11-28 (see RISK-013) |
| after | from 11-28 | WI-048, WI-049, WI-050…WI-054, WI-058 | 18.5 (+2.5) | KC-05: 8 weeks after the 15th listing |

Estimates per item: WI-031 2 · WI-032 1.5 · WI-033 2 · WI-034 1.5 · WI-035 1.5 · WI-036 1 · WI-037 2 · WI-038 2 · WI-039 1.5 · WI-040 1.5 · WI-041 1 · WI-042 2.5 · WI-043 1.5 · WI-044 2.5 · WI-045 1.5 · WI-046 1.5 · WI-047 2 · WI-048 2 · WI-049 4.5 · WI-050 1.5 · WI-051 1.5 · WI-052 2 · WI-053 2.5 · WI-054 2 · WI-058 2.5. That is 45 h planned, or 47.5 h with WI-058. The other contingent items run about 1.5 h each and are not in the totals.

## Coverage
<!-- One row per requirement R-nnn in the brief: the items that deliver it, or "deferred — <reason, owner answer Q-nnn or Supersedes line>". lab_check refuses uncovered requirements at the gate. -->
| Requirement | Work items |
|---|---|
| R-001 | WI-034, WI-035, WI-036 (WI-055, WI-056, WI-057 if triggered) |
| R-002 | WI-039 |
| R-003 | WI-037, WI-038, WI-039 |
| R-004 | WI-040, WI-044 |
| R-005 | WI-041, WI-054 |
| R-006 | WI-038, WI-040 |
| R-007 | WI-042 |
| R-008 | WI-041, WI-045, WI-047 |
| R-009 | WI-032, WI-033, WI-037 |
| R-010 | WI-043 (WI-056, WI-057 if triggered) |
| R-011 | WI-045, WI-048 |
| R-012 | WI-050, WI-051, WI-052, WI-053 (WI-058 if triggered) |
| R-013 | WI-038, WI-045, WI-054 |
| R-014 | WI-037, WI-039 |

## Planning decisions
<!-- optional -->
<!-- Owner answers taken during planning (milestone cut, deferrals, scope calls). Supersedes lines go here too. -->
| ID | Question | Answer | Date |
|---|---|---|---|
| Q-051 | How should the backlog be written, given the outline needs 45 h against 36 h? | "Trim to fit — apply cuts 1–3; Stage 2's 12 h is inside the ~36 h, as you read it." (Accepts ~0.5–3 h extra owner time by 11-28; `shoplog` later keeps the C-02 export longer than Q-045 intends.) | 2026-10-17 |
| Q-052 | Where do the ~2 h needed before KC-07 (2026-11-07) come from? | "Add about 2 h of owner time in weeks 1–3 — one heavier week is fine, keep KC-07's date." | 2026-10-17 |
| Q-053 | With the rebuild drill after 11-28 (cut 1), what happens to Stage 2? | "Stage 2 waits until the drill is done — keep NFR-020 as approved." (Stage 2 starts later; KC-04 2026-11-28 is at risk.) | 2026-10-17 |
| Q-054 | The approved design has no step that makes a master at a publisher's pixel size (W2b always 3508 × 4961, `export` changes no pixels). How does WI-054 handle it? | "Change request once Q-040 is answered — keep the approved design for now." (WI-054 builds `--size` and the delivery check only; how publisher masters are made goes through `/ai-lab:change-request` once Q-040 is answered.) | 2026-10-17 |
| Q-055 | Which print lab and A3 proof price does WI-044 use? | "Not chosen yet — WI-044 stays in draft; I'll pick the lab before 2026-11-07." (WI-044 is excluded from GATE-4; approve later with `/ai-lab:check-readiness WI-044`.) | 2026-10-17 |
| Q-056 | Where does the WI-049 rebuild drill's clean Windows 11 install run? | "Neither SSD nor reset: use a second Windows user account on the same PC, as I said before — I only have one PC and no spare SSD." Constraint recorded: one PC, no spare SSD. Not found in any earlier artifact. A second account shares the OS, driver and system-wide installs, so it is not the "clean Windows 11 install" NFR-020 names → follow-up Q-059. | 2026-10-17 |
| Q-057 | When is the NFR-002 change request (DoR R3; blocks WI-051, WI-052, WI-058) raised? | "Raise it as soon as KC-01 passes." | 2026-10-17 |
| Q-058 | R-012 has no item for a cloud fallback if WI-052's local character training fails NFR-010. | "Deliver it as a contingent item." (A WI-055-style RunPod item for character training, after 2026-11-28, triggered only by a recorded local NFR-010 failure in WI-052.) | 2026-10-17 |
| Q-059 | A second Windows account is not NFR-020's "clean Windows 11 install". Where does WI-049 run? | "Fresh Windows 11 on a second partition of the existing disk — I have about 2 TB free; keep NFR-020 as approved." | 2026-10-17 |
| Q-060 | Determinism rule 2 cuts the log at "got prompt", which ComfyUI writes on post, not on run start; a batch post misattributes OOM lines. How is it fixed? | "Keep the rule; `queue` posts one prompt at a time and waits for it to finish." (No design change; `queue` and `finalize` post sequentially.) | 2026-10-17 |
| Q-061 | KC-02 is due 2026-11-14, but attempts 2 and 3 cannot run before then. What is KC-02's date? | "Supersede — KC-02 is judged when an attempt passes or attempt 3 is scored, no later than 2026-11-28; my rule (3 attempts, 6 of 10) stays the same." | 2026-10-17 |
| Q-062 | Which `time.csv` kinds count toward KC-03's 18 logged build hours? | "`build` only." (All work on WI-031…WI-041 incl. owner curation inside those items; the C-02 export and `ops`/`stage2` rows excluded.) | 2026-10-17 |
| Q-063 | Which readiness CONCERNS items are accepted as they are? | Part 1: "None of these — please fix WI-031, WI-032, WI-034 and WI-045." Part 2: "WI-052 only — fix WI-050 and WI-055." (WI-052 accepted with its concerns; WI-031, WI-032, WI-034, WI-045, WI-050, WI-055 go to the revise pass.) | 2026-10-17 |

Supersedes: [challenge#kill-criteria](../01-discovery/challenge.md#kill-criteria) KC-02 — check date moves from 2026-11-14 to "when an attempt scores ≥ 6 of 10, or when attempt 3 is scored, no later than 2026-11-28"; the rule (3 attempts, fewer than 6 of 10 test images → stop) is unchanged (Q-061).

## Risks accepted in this phase
<!-- optional -->
<!-- New risks found in this phase and accepted by the owner (Q-nnn). The approved risk register is not edited; release-readiness reads these sections too. -->
| ID | Risk | Likelihood | Impact | Response (owner answer) |
|---|---|---|---|---|
| RISK-012 | The C-02 Shopify orders export, which holds buyer names and addresses, stays on disk outside `<DATA>` and the repo until WI-048 runs after 2026-11-28. That is longer than Q-045 intends. | H | L | accept — Q-051: "`shoplog` later keeps the C-02 export longer than Q-045 intends." |
| RISK-013 | KC-04 (2026-11-28) is not checked on its date. Stage 2 waits for the rebuild drill (WI-049), which is scheduled after 2026-11-28, so in this plan the date cannot be met. | H | M | accept — Q-053: "Stage 2 starts later; KC-04 2026-11-28 is at risk." |
| RISK-014 | Owner time goes over C-09's ~6 h/week: about 2 h extra in weeks 1–3, and about 0.5–3 h by 2026-11-28. | M | L | accept — Q-051, Q-052 |
