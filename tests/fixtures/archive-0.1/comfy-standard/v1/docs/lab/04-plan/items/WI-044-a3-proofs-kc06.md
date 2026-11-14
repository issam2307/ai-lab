---
id: WI-044
type: work-item
status: draft
version: 0.1
depends_on: [WI-041, WI-042, design, ADR-0004, nfr]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-03
traces: [R-004, NFR-008, NFR-006, NFR-011]
kind: modify
execution: todo
risk_flags: [money, external-party]
files: [pipeline/workflows/w2a.api.json, pipeline/workflows/w2a.ui.json, pipeline/workflows/w2b.api.json, pipeline/workflows/w2b.ui.json]
size: M
---

# WI-044: Freeze the upscale settings and judge 3 A3 proofs (KC-06)

## Goal
The W2a denoise `d`, the 1.5 factor and the tile values are chosen by one experiment and frozen in the workflows with a new regen reference. 3 physical A3 proofs have been judged against a print of a hand-painted scan by 2026-11-14.

## Context
- [ADR-0004 § Decision](../../decisions/ADR-0004-a3-upscale-export.md#decision) — one experiment fixes `d`, the factor and the tiles against KC-06; option B is the fallback only through an NFR-017 review.
- [design § evaluation](../../03-design/design.md#evaluation) — A3 quality: 3 masters from different designs + 1 A3 print of a hand-painted scan, same print lab, side by side, a verdict per master.
- [challenge § kill criteria](../../01-discovery/challenge.md#kill-criteria) — KC-06: any proof judged worse → stop.
- [nfr § operating cost](../../02-definition/nfr.md#operating-cost) — proofs count against the €50/month cap (NFR-011, NFR-022); print lab not chosen, no unit cost known.
- [quality § DoD](../quality.md#definition-of-done) — D6, D7, D11 (a change meant to alter outputs → new reference + `wf_version` bump), D12, D14.
- Planner decisions:
  - The experiment tries ≤ 3 `d` values (tiles unchanged unless a run fails) on one kept design with its fixed seed. The owner picks the value at 100 % crop.
  - Verdicts go to `<DATA>/logs/kc06.csv` (`date,master,verdict,note`). Costs go to `<DATA>/logs/cost.csv` (`date,month,item,eur,note`), created here if absent (WI-055 runs earlier and may have created it).
- Print lab and price per A3 proof: [NEEDS CLARIFICATION: which print lab does the owner use, and what does one A3 proof cost? Needed for the cap check before ordering.]

## Acceptance criteria
### AC-1: Experiment, then freeze
- Given one kept design and ≤ 3 `d` values
- When each is finalized and recorded, and the owner picks one at 100 % crop
- Then the chosen values are written into `w2a.api.json`/`w2a.ui.json` (and W2b only if its values change) with `wf_version` bumped to 2
- Verify: the run records of the trial runs + `git diff pipeline/workflows`; sample crops linked (D5, D7)

### AC-2: Three masters with the frozen graph
- Given 3 kept candidates from different designs
- When they are finalized and exported
- Then each A3 takes ≤ 10 min with no OOM line, and each master passes the export check
- Verify: `duration_s` values + export verify output (D12, D14)

### AC-3: New reference
- Given the frozen graph
- When one of the 3 masters is set as the reference and `wclab regen` runs on it
- Then the diff is 0, `regen.csv` has the `reference` row, and no graph contains `VAEDecode`/`VAEEncode`
- Verify: the `regen.csv` row; the `findstr` grep from WI-040 (NFR-006, D11)

### AC-4: Cost within the cap
- Given the month's entries in `cost.csv`
- When the 4 proofs (3 masters + 1 hand-painted scan) are ordered
- Then month total + proof cost ≤ €50, and the proof cost is logged
- Verify: the `cost.csv` rows and month sum in the evidence (NFR-011, NFR-022)

### AC-5: KC-06 verdict
- Given the 4 prints from the same lab
- When the owner judges each master against the scan print, side by side
- Then `kc06.csv` has 3 verdicts. All "not worse" means KC-06 passes; any "worse" means KC-06 fires and the owner decides on stopping or option B
- Verify: `kc06.csv` + photo of the side-by-side in the evidence (D6, M-02)

## Files / components
- `pipeline/workflows/w2a.api.json`, `pipeline/workflows/w2a.ui.json` — frozen `d` (and factor/tiles), `wf_version` 2
- `pipeline/workflows/w2b.api.json`, `pipeline/workflows/w2b.ui.json` — changed only if the experiment changes W2b values

## Behavior
<!-- optional -->
- Current: W2a/W2b at the `wf_version` 1 starting values from WI-040.
- Expected: frozen values at `wf_version` 2, with a new regen reference.
- Unchanged: W1 and its outputs; the node chains and determinism rules (grep in AC-3); masters written before the change keep their own records.

## Run specification
Entry point `wclab finalize` + `wclab export`; workflows `w2a`/`w2b` `wf_version` 2. Pinned: env lock, model hashes. Seed = each candidate's. Metric: KC-06, 3 of 3 proofs not worse than the scan print (M-02).

## Out of scope
- Option B (Ultimate SD Upscale), which needs its own item and the NFR-017 review.

## Verification
1. Precondition DoR R6: `doctor` exits 0.
2. AC-1 → AC-5 in order. Order the proofs only after AC-4.
3. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
Workflows: `git revert` the freeze commit, then re-run AC-3 against the old reference (minutes). Proof money is spent once ordered and is not refundable; AC-4 caps it before ordering.
