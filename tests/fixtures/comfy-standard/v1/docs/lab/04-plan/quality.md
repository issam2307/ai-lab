---
id: quality
type: quality
status: draft
version: 0.1
depends_on: [brief, nfr, design]
last_updated: 2026-10-17
---

# Definition of Ready and Definition of Done — watercolor-lora-pipeline

## Definition of Ready
<!-- The base is fixed: the sizing rules. Add only project-specific conditions. -->
A work item is ready when it passes every rule in `${CLAUDE_PLUGIN_ROOT}/rules/sizing.md` and the readiness review returns PASS. Project additions:

| # | Condition | Why |
|---|---|---|
| R1 | No item starts until the owner has downloaded the C-02 Shopify orders baseline export (Q-015) to a folder outside `<DATA>` and the repo. | C-02: no build hours before the baseline exists; the export also feeds the M-04 comparator ([shop comparator](../03-design/design.md#shop-comparator-m-04)). |
| R2 | A Stage 2 item (character bootstrap, character training, publisher set, publisher export or delivery check) starts only when KC-03 and KC-01 have both passed and `publishers/stage2-open.txt` records both pass dates and the KC-01 confirmation file names. | C-01, brief Scope (Q-031), [W3](../03-design/design.md#w3-character-set). |
| R3 | An item that builds or runs character-mode training starts only after a change request amending NFR-002 is approved through `/ai-lab:change-request`. | [Training run](../03-design/design.md#training-run): NFR-002 still allows only the 42 scans (ADR-0007). |
| R4 | A cloud training item starts only after the local attempt's failure of NFR-010 is recorded in `training/TA-nn/`, and the RunPod billing settings (auto-pay off, prepaid balance ≤ €50 − that month's other spend) are checked. | NFR-021, NFR-022, ADR-0006. |
| R5 | An item that exports a publisher master starts only when the publisher's pixel size (Q-040) is answered in writing. | C-10; `export --size` has no default for publisher masters ([W3](../03-design/design.md#w3-character-set)). |
| R6 | An item whose verification runs on the GPU starts only when `wclab doctor` (once its item is accepted) exits 0 on the owner's PC. | NFR-007, R-009: drift or an unregistered file blocks commercial runs ([operability](../03-design/design.md#operability)). |

## Definition of Done
<!-- Base lines first, then profile DoD additions, then lines derived from NFRs (cite NFR IDs). Every line must be checkable with evidence. -->
| # | Criterion | Evidence expected | Source |
|---|---|---|---|
| D1 | Every acceptance criterion is MET with evidence | evidence file per AC | base |
| D2 | All verification commands pass | command output in evidence | base |
| D3 | No change outside the item's listed files without a recorded reason | diff | base |
| D4 | Out-of-scope findings logged in deferred.md | deferred.md rows | base |
| D5 | Any item that produces images or a LoRA: the run is reproducible — workflow or config file, pinned versions with hashes, seed and parameters are recorded in the evidence file (or the run record it links). | evidence file / run-record link | profile |
| D6 | Any experiment item (training attempt, upscale experiment, KC check): the metric is reported against its threshold on the reference set, or the reviewed sample set is attached. | verdict file or metric table in evidence | profile; M-01, M-02, M-05 |
| D7 | Any item that produces images: sample outputs are attached or linked in the evidence file. | links to files under `<DATA>` | profile |
| D8 | No model, LoRA, upscaler, code component or custom node is added without a register row (source URL, SHA-256 or commit, license name, license-text snapshot; for weights the quoted commercial-output clause); `wclab doctor` reports 0 unregistered files once `doctor` exists. | `components.csv` diff + `licenses/` snapshot + `doctor` output | profile; NFR-001, NFR-017 |
| D9 | Any `wclab` code change: its `unittest` (stdlib, fixture files, no GPU) passes, including the refusal cases the item names; every failure path prints one `Recovery:` line whose `pipeline/RUNBOOK.md` anchor exists. | test output; RUNBOOK anchor list | design [verification strategy](../03-design/design.md#verification-strategy), [operability](../03-design/design.md#operability) (Q-032) |
| D10 | Any item that writes or changes run records: every record it writes passes the run-record schema check with all NFR-005 fields present (`custom_nodes: []` in Stage 1). | schema-check output | NFR-005 |
| D11 | Any item that changes a workflow graph, the env lock or launch args: `wclab regen` on each reference image in use gives pixel diff = 0, or — when the change is meant to change outputs — a new reference image is recorded and the `wf_version` / env lock is bumped. No graph contains `VAEDecode` / `VAEEncode`. | `logs/regen.csv` row or new reference record; graph grep | NFR-006, NFR-007, [determinism rules](../03-design/design.md#determinism-rules) |
| D12 | Any item that changes W1 or W2: timed run on the RTX 4070 — ≤ 60 s per candidate, ≤ 10 min per A3 (W2a + both W2b runs), no `out of memory` / `retrying with tiled` line in the console log segment. | timings + log scan in evidence | NFR-008, NFR-009 |
| D13 | Any item that writes outputs (candidates, masters, records, manifests, checkpoints): an interrupted run leaves no output under its final name that a later step accepts — proven by an injected-failure test or a kill test as the item names. | test output or directory listing | NFR-018, [master export](../03-design/design.md#master-export) |
| D14 | Any item that writes a print master: the metadata check passes — PNG or TIFF, 300 DPI, embedded sRGB ICC, 3508 × 4961 px (shop) or the publisher's size. | `export` verify output | NFR-012 |
| D15 | Any item that writes a training manifest: the manifest diff against `scans.sha256` shows 0 images outside the 42 scans, every image has the Q-028 rights note and a caption hash (until an NFR-002 change request says otherwise for character manifests). | manifest + diff output | NFR-002 |
| D16 | Any item that runs training: time or cost recorded in `training/TA-nn/`; for a cloud run, the cost in euros, the billing-settings screenshot and the pod/volume deletion confirmation. | `training/TA-nn/` records | NFR-010, NFR-021, NFR-022 |
| D17 | No credential in any file the item adds or changes: `wclab scan-secrets` (once it exists) or a grep for `hf_`, `ghp_`, `github_pat_`, `-----BEGIN`, `key=`, `token=` finds nothing; no binary, image, weight or file > 5 MB is committed. | scan output; `git diff --stat` | NFR-023, Q-035 |
| D18 | Any item that touches the ComfyUI launch file or install: ComfyUI listens on 127.0.0.1 only, no `--listen`, no `--enable-manager`; core ≥ v0.3.76. | `doctor` output / launch file | NFR-016 |
| D19 | Any item that writes candidates, masters, run records, listings or deliveries: every output carries the one design ID, and from a master its run record, LoRA and manifest are found in ≤ 1 lookup. | lookup from one produced master, shown in evidence | NFR-013 |
| D20 | Any item that marks a design kept, lists it or delivers it: nothing is kept, listed or delivered without the owner's keep mark and review date (resemblance check included) in its run record; nothing is published automatically. | run-record excerpt with keep mark + review date | NFR-019 |
| D21 | Any item that prepares a shop listing or a publisher delivery: its checklist passes — C-11 AI label in the first lines of the listing (NFR-003); for a publisher, KC-01 confirmation, AI-use disclosure and prior written approval on file (NFR-004). | checklist output / archived confirmations | NFR-003, NFR-004 |
