---
id: WI-042
type: work-item
status: draft
version: 0.2
depends_on: [WI-041, WI-037, WI-038, WI-033, design, ADR-0004]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-04
traces: [R-007, NFR-006]
kind: new
execution: todo
risk_flags: []
files: [pipeline/tools/wclab/regen.py, pipeline/tools/tests/test_regen.py, pipeline/RUNBOOK.md]
size: S
---

# WI-042: Build wclab regen and check re-generation after a restart

## Goal
`wclab regen` re-runs every workflow a run record holds and diffs the decoded pixels against the archive. The WI-041 master is the style reference and re-generates pixel-identically after a PC restart (first half of KC-07; the update half is WI-063).

## Context
- [design § determinism rules](../../03-design/design.md#determinism-rules) — rules 1, 2 and 4 (`regen` posts `/free` first); models verified by hash at `regen`.
- [design § evaluation](../../03-design/design.md#evaluation) — M-08: decoded pixels, not bytes; one reference per LoRA combination in use.
- [design § verification strategy](../../03-design/design.md#verification-strategy) — NFR-006/NFR-007/M-08 row.
- [WI-037](WI-037-wclab-queue-finalize.md) — `post_and_wait()`, sequential posting, `log_file` / `log_offset`.
- [WI-038](WI-038-wclab-record-curate.md) — `pixel_sha256()`, segment scan, workflow entries in the record.
- `pipeline/RUNBOOK.md#update-procedure` (WI-033) — the recovery anchor for a diff ≠ 0.
- [backlog § planner conventions](../backlog.md#planner-conventions) — pixel-hash rule; candidate-only references.
- Planner decisions:
  - **Usage:** `regen D-nnnn-cnn --reason restart|update|reference`.
  - **Runs:** `/free` first; then each workflow in the record, in order, posted from its recorded graph with only the `save` prefix changed to `regen/<candidate>-<yyyyMMddHHmmss>-<w1|w3|w2a|w2b|w2b-repeat>` (outputs land in `comfy-out/regen/`, never recorded, purged by `retention`). W2b loads regen's own W2a output (copied to `comfy-in/regen/`), after `/free`, twice.
  - **Diffs** = count of differing pixels between decoded images: `diff_w1` (W1 or W3 vs the archived candidate PNG), `diff_w2a`, `diff_w2b` (vs `final/`; the regen repeat must equal the regen W2b), `diff_master` (regen W2b vs the master's decoded pixels). A stage the record lacks is `n/a` (a candidate-only record gives `diff_w1` only).
  - **Refusals:** a graph with `VAEDecode`/`VAEEncode`, a model whose SHA-256 ≠ the record's, an OOM line in a regen segment.
  - **Log:** one row per run in `<DATA>/logs/regen.csv` (`date,id,reason,env_lock_sha256,diff_w1,diff_w2a,diff_w2b,diff_master,result`) and one entry in the record's `regen_checks[]` (temp + rename). Any diff ≠ 0 exits non-zero with `Recovery: pipeline/RUNBOOK.md#update-procedure`.
  - **Reference:** `regen --reason reference` run right after the master exists marks it as the reference for its LoRA combination (diff 0 expected).

## Acceptance criteria
### AC-1: Regen logic
- Given fixture records (full, and candidate-only) and fake ComfyUI outputs
- When `regen` runs
- Then `/free` is posted first, runs are sequential with the prefixes above, diffs are computed on decoded pixels (`n/a` where a stage is missing), the three refusals hold, a diff ≠ 0 exits non-zero with the `Recovery:` line, and each run appends one `regen.csv` row and one `regen_checks[]` entry
- Verify: `pipeline\tools\wclab.bat test test_regen`

### AC-2: Reference set
- Given the WI-041 master
- When `wclab regen D-nnnn-cnn --reason reference` runs
- Then all four diffs are 0 and the `reference` row is logged
- Verify: the `regen.csv` row (NFR-006, D11)

### AC-3: After a restart
- Given AC-2
- When the PC is restarted, ComfyUI started, `doctor` exits 0, and `regen D-nnnn-cnn --reason restart` runs
- Then the W1, W2a, W2b and master diffs are all 0
- Verify: the `regen.csv` row (NFR-006)

## Files / components
- `pipeline/tools/wclab/regen.py` — `regen`
- `pipeline/tools/tests/test_regen.py` — AC-1
- `pipeline/RUNBOOK.md` — "Regen"

## Behavior
<!-- optional -->

## Run specification
`wclab regen D-nnnn-cnn --reason …`. Input: the WI-041 record + master. Pinned: the current env lock. Metric: pixel diff = 0 on all four images.

## Out of scope
- The ComfyUI update and the KC-07 verdict (WI-063); the `--deterministic` retry (WI-065). Backup (WI-047).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass.
2. DoR R6: `doctor` exits 0. Then AC-2, AC-3 on the PC.
3. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
