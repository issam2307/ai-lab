---
id: design
type: design
status: approved
version: 1.0
depends_on: [brief, nfr, risks]
last_updated: 2026-10-17
---

# Solution design — watercolor-lora-pipeline

<!-- Every section answers "what must an executor know that the code will not tell them". Reference R/NFR IDs; structural choices get an ADR. Headings are link targets for work items: keep them stable. -->

## Overview
<!-- One paragraph + one diagram (Mermaid) of components/steps and external parties. -->
A new, clean, pinned **ComfyUI Windows portable** install runs SDXL base 1.0 plus the owner's style LoRA, using **core nodes only** in Stage 1 (ADR-0001, ADR-0002). The LoRA is trained with **kohya-ss sd-scripts** from a hash-checked manifest of the 42 scans, locally first, on RunPod only after a failed local attempt (ADR-0003, ADR-0006). A small command-line tool, `wclab`, run with ComfyUI's embedded Python, does everything ComfyUI does not: preflight checks, queueing, run records, curation marks, A3 master export, re-generation diffs, blind evaluation, checks before listing, secret scan and backup (ADR-0004, ADR-0005). Everything lives as plain files: code, workflows, configs, the env lock and the license register in this git repo (Q-035); images, models and records under one data root. Both reach the USB drive weekly: the data root by copy, the repo as a `git bundle`, so a restore needs only the drive (Q-024, NFR-015, NFR-020). In Stage 2 a character LoRA is trained from pipeline-generated images curated by the owner (ADR-0007, Q-036); that training needs an approved change request to NFR-002 first. The design deliberately has no web app, no auto-posting (Q-001), no database, no custom nodes in Stage 1, and no Stage 2 work of any kind, character bootstrapping included, before KC-03 and KC-01 both pass (brief Scope, Q-031).

```mermaid
flowchart LR
  SC[42 scans + captions] --> MF[wclab manifest] --> TR[sd-scripts training<br/>local, RunPod fallback] --> LO[style LoRA + manifest]
  PR[prompts CSV] --> QU[wclab queue] --> W1[ComfyUI W1 candidates] --> CU[owner: keep / reject<br/>wclab curate]
  LO --> W1
  CU --> W2[ComfyUI W2a hires<br/>+ W2b upscale] --> EX[wclab export] --> DS[(design folder:<br/>master + run record)]
  DS --> LC[wclab listing-check] --> SH[manual Shopify listing]
  DS --> BK[wclab backup → USB<br/>data copy + git bundle]
  RG[license register] -. preflight .-> QU
  EL[env lock] -. wclab doctor .-> QU
```

## Components
| Component / step | Responsibility | Implements | Owned data |
|---|---|---|---|
| ComfyUI runtime | Pinned portable install at `C:\wclab\ComfyUI_portable`, localhost only, Manager not enabled; console output written to `<DATA>/logs/comfyui/` | R-002, R-004, NFR-007, NFR-016 | none (models via `extra_model_paths.yaml`) |
| Workflows W1 / W2a / W2b / W3 | API-format graphs in `pipeline/workflows/` ([pipeline graph](#pipeline-graph)) | R-002, R-003, R-004, R-012 | workflow JSON (git) |
| `wclab doctor` | Compares the live environment (ComfyUI and the sd-scripts venv) with `env.lock.json`; checks listen address and edition; **blocks the session** on any unregistered model file or custom node; prints `Recovery:` steps | NFR-007, NFR-016, R-009 | env lock (git) |
| `wclab queue` / `finalize` | Allocate design IDs and seeds, run the register preflight, post graphs to `127.0.0.1:8188/prompt`; `finalize` runs W2a, then W2b twice after `/free` ([determinism rules](#determinism-rules)) | R-003, R-009, R-014 | ID counter |
| `wclab record` | Builds the run record from the PNG's embedded graph, the env lock and register hashes; moves outputs from `comfy-out/` into the design folder; refuses truncated images and runs that hit a memory fallback | R-006, R-013, NFR-005, NFR-013, NFR-018 | run records |
| `wclab curate` | Writes keep/reject marks, review date and resemblance check from the owner's folder moves | R-003, NFR-019 | run records |
| `wclab export` | Final A3 (or publisher size) master: exact pixels, 300 DPI, embedded sRGB, PNG/TIFF, written by temp file → verify → rename → hash ([master export](#master-export)) | R-005, R-008, NFR-012, NFR-018 | masters |
| `wclab regen` | Re-runs a run record and pixel-diffs it against the archive | R-007, NFR-006 | regen log |
| `wclab manifest` + `train.bat` | Hash-checks the training subset against the 42-scan list, writes the manifest, starts sd-scripts. Character mode (Stage 2, [W3](#w3-character-set)) is built only after the NFR-002 change request is approved | R-001, R-012, NFR-002, NFR-018 | manifests, LoRAs |
| `wclab blind` / `verdict` | Blind review pack per training attempt and verdict tally | R-010, M-01 | eval folders |
| `wclab listing-check` / `delivery-check` | Trace and label gate before listing (M-09, NFR-003: asks the owner to confirm the C-11 label and records the answer) or delivery (NFR-004) | R-008, R-013, NFR-003, NFR-004 | — |
| `wclab shoplog` | Reads the Shopify orders export from outside `<DATA>` and the repo, keeps only per-listing counts, deletes the export (Q-045); computes the M-04 comparator (A-016 proxy) and the KC-05 statistic ([shop comparator](#shop-comparator-m-04)) | R-011, M-04, C-02 | shop-test, comparator, KC-05 logs |
| `wclab scan-secrets` / `backup` / `retention` | Token scan; weekly robocopy of `<DATA>` plus a `git bundle` of the repo to USB; 90-day purge of rejects and leftovers | NFR-014, NFR-015, NFR-023 | backup log |
| License register | `pipeline/registry/components.csv` + `licenses/*.txt` snapshots | R-009, NFR-001, NFR-017 | register (git) |
| Training environment | sd-scripts at a pinned commit in a Python 3.10 venv `C:\wclab\sd-scripts`, described in the env lock's `training` section and checked by `doctor`; the Python 3.10 installer is archived in `<DATA>/env` | R-001, NFR-007, NFR-010, NFR-020 | — |
| Cloud training (fallback) | RunPod pod, same sd-scripts commit and config, no network volume | NFR-010, NFR-021, NFR-022 | none after the run |
| `pre-push` hook | Blocks binaries, files > 5 MB and token patterns from the git remote | NFR-023, Q-035 | — |

## Data
No personal data is stored by the pipeline ([nfr#not-applicable](../02-definition/nfr.md#not-applicable)). The one input that carries buyer data, the Shopify orders export, is downloaded outside `<DATA>` and the repo, reduced to per-listing counts and deleted after `wclab shoplog` reads it (Q-045, [shop comparator](#shop-comparator-m-04)). `logs/comments.csv` stores comment text without buyer names (RISK-009).

### Storage layout
Repo (git, private remote, Q-035): `pipeline/{workflows,tools,config,registry,schema,eval,train,hooks}` + `pipeline/RUNBOOK.md` + `env.lock.json`. **Never** weights, images, scans, sales data or exports. It reaches the USB drive as a weekly `git bundle` ([operability](#operability)).
Data root `<DATA>` (path set once in `pipeline/config/local.toml`, default `C:\wclab\data`):

| Folder | Content | Backed up (NFR-015) | Retention (NFR-014) |
|---|---|---|---|
| `scans/` | 42 originals (read-only) + `scans.sha256` | yes | forever |
| `models/` | SDXL, upscaler, trained LoRAs — registered files only (`doctor` blocks on others) | yes | forever |
| `training/TA-nn/` | manifest, config copy, logs, checkpoints, cost record | yes (except checkpoints) | forever |
| `comfy-out/`, `comfy-in/` | ComfyUI output / input folders (launch args, ADR-0002); hold files only until `wclab record` moves them into the design folder; UI exploration images stay here | no | moved at `record`; leftovers purged by `retention` after 90 days |
| `designs/D-nnnn/candidates/` | candidate PNGs + their run records | records only | PNG of rejects 90 days; records forever |
| `designs/D-nnnn/` (`keep/`, `final/`, `master/`) | kept candidate, W2a and W2b outputs, master + run record | yes | forever |
| `eval/TA-nn/` | blind pack, hidden key, verdict | yes | forever |
| `logs/` | shop-test, comparator, kc05, time, cost, update, regen, backup, retouch, publisher, comments CSVs (no buyer names or addresses); `comfyui/` console logs | yes | CSVs forever; console logs 90 days |
| `env/` | portable `.7z`, NVIDIA driver installer, Python 3.10 installer, sd-scripts wheels, Git for Windows installer | yes | each version kept while any regen reference names it in its env lock (one reference per LoRA combination in use: style; style + `char-CH-nn`), plus the previous version |
| `publishers/` (Stage 2) | `stage2-open.txt`, KC-01 confirmations, disclosure notes, checklists, written acceptances (M-07) | yes | forever |
| `characters/CH-nn/` (Stage 2) | fixed character description block, owner's bootstrap pick list, copy of the character manifest | yes | forever |

### Identifiers
Design `D-0001` (one per prompt) → candidate `D-0001-c07` → run record `D-0001-c07.run.json` → `final/D-0001-c07_w2a.png`, `final/D-0001-c07_w2b.png` → master `master/D-0001-c07_A3.png|tif`. The owner types the candidate ID into the Shopify SKU field, so a listing finds its master in one lookup (NFR-013). Training attempt `TA-01` → LoRA `style-v1` (`TA-01.manifest.json` next to it). Stage 2: character `CH-01` → bootstrap candidates are ordinary design candidates (`D-nnnn-cnn`) whose run record has `purpose: character-bootstrap`, `character: CH-01` → training attempt `CH-01-TA-01` → LoRA `char-CH-01-v1` (`CH-01-TA-01.manifest.json`).

### Run record
JSON, one per candidate, schema `pipeline/schema/run-record.md` (fields checked by `wclab record`; written to a temp file and renamed): `id`, `design`, `purpose` (`shop` | `character-bootstrap` | `publisher-set`; `listing-check` refuses anything but `shop`), `character` (Stage 2 only), `workflow` (API graphs: W1, or W2a + W2b, each with SHA-256 and `wf_version`), `prompt`, `negative`, `seed`, `sampler`, `scheduler`, `steps`, `cfg`, `width`, `height`, `upscale` (all W2 settings incl. tile values), `models` (file, SHA-256, register ID each), `custom_nodes` (name, repo, commit, register ID each; required, `[]` in Stage 1 — R-006, NFR-005), `lora_manifest`, `env` (copy of env lock: ComfyUI tag + commit, Python, PyTorch, CUDA, driver, GPU, launch args, Pillow), `duration_s` (from ComfyUI's history entry), `fallback_check` (log scan result; W2b repeat diff), `keep` (keep/reject/null), `review_date`, `resemblance_check`, `disclosure` (R-013: C-11 label text or Publisher A note ref; `label_confirmed` date from `listing-check`), `master` (file, SHA-256, format, size — written only after the rename, [master export](#master-export)), `regen_checks[]`. The PNG's embedded ComfyUI metadata is kept but is not the record.

## Integrations
| External party | Purpose | Interface | Limits / terms | Failure handling |
|---|---|---|---|---|
| Hugging Face | One-time SDXL download | Browser download; no token (no gate notice on the [model page](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/tree/main), 2026-10-17) | [OpenRAIL++-M](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md) | Local copy + hash on USB (NFR-015) |
| GitHub (downloads) | ComfyUI portable, Real-ESRGAN weights, sd-scripts | Release assets / git clone at pinned commit | Per register entry | Archived in `<DATA>/env` and `models/` |
| GitHub (private repo) | Remote for this repo (Q-035) | git over HTTPS, Git Credential Manager | Files > 100 MiB blocked; repo ideally < 1 GB ([docs](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)) | pre-push hook; local repo is the source of truth; weekly bundle on USB makes restore independent of GitHub |
| RunPod (fallback only) | Cloud LoRA training on Secure Cloud RTX 4090 (ADR-0006, Q-038) | Web console + pod's web terminal/upload; **no API key created** | Prepaid credits; auto-pay is opt-in; at $0 pods stop and pods without a network volume are terminated, data unrecoverable; 1 h of credit needed to deploy; per-second billing ([billing](https://docs.runpod.io/accounts-billing/billing)). Minimum credit: new users "can start with as little as $10"; prepaid cards need ≥ $100 per deposit, so a normal card is used (same page, 2026-10-17; ADR-0006) | Checkpoints downloaded at each 25 % (NFR-018); top-up covers the estimate × 1.5 within the NFR-022 cap |
| Shopify | Manual listing; orders export for C-02 and KC-05 | Admin UI; orders CSV export (`Created at`, `Lineitem name` — [help](https://help.shopify.com/en/manual/orders/export-orders)) read once outside `<DATA>` and the repo, then deleted (Q-045) | [AUP](https://www.shopify.com/legal/aup) | Manual; nothing automated (Q-001) |
| Print lab | 3 A3 proofs (M-02) | Owner orders manually | Cost counts against NFR-022 cap | — |

## Pipeline graph
All graphs are stored twice: `*.api.json` (what `wclab` posts, and what is hashed into the run record) and `*.ui.json` (for the owner to open in ComfyUI). Graph changes are one work item each and bump a `wf_version` field. Plain `VAEDecode` / `VAEEncode` are not used in any graph ([determinism rules](#determinism-rules)).

### W1 gen-candidate
`CheckpointLoaderSimple(sd_xl_base_1.0)` → `LoraLoader(style-vN, strength)` → `CLIPTextEncode` ×2 (positive with trigger word, negative) → `EmptyLatentImage(848×1200, batch_size 1)` → `KSampler(seed, steps, cfg, sampler, scheduler, denoise 1.0)` → `VAEDecodeTiled(fixed tile_size, overlap)` → `SaveImage(prefix D-nnnn-cnn)`. 848 × 1200 is ≈ 1 MP at the A3 aspect ratio (both multiples of 8). Default 8 candidates per prompt, configurable (R-003); unattended overnight queues are just long prompt CSVs (R-014). NFR-009's "20-image candidate batch" is **read as 20 queue items at `batch_size 1`**; the owner accepted this reading for GATE-3 (Q-044, owner's words: a "batch" for me is a queue of 20 images, one per seed). A single latent batch of 20 would break the [determinism rules](#determinism-rules) (NFR-006).

### W2 final-a3
Two graphs, posted by `finalize` one after the other:
- **W2a hires:** exactly W1's nodes and values for the kept candidate, then `ImageScaleBy(1.5, lanczos)` → `VAEEncodeTiled(fixed tile_size, overlap)` → `KSampler(denoise d)` → `VAEDecodeTiled(fixed tile_size, overlap)` → `SaveImage` (`final/…_w2a.png`, 1272 × 1800).
- **W2b upscale:** `LoadImage(…_w2a.png, copied into comfy-in/)` → `UpscaleModelLoader(RealESRGAN_x4plus)` → `ImageUpscaleWithModel` → `ImageScale(3508×4961, lanczos, crop center)` → `SaveImage` (`final/…_w2b.png`). Run after `POST /free` and repeated once (see [determinism rules](#determinism-rules)).

`d`, the 1.5 factor and the tile values are set by the upscale experiment against KC-06 and then frozen in the workflows (ADR-0004). `wclab export` then writes the master without changing pixels ([master export](#master-export)).

### Master export
`wclab export D-nnnn-cnn [--size WxH] [--retouched <file>]` answers NFR-018's first clause ("an interrupted or failed run never produces a master marked kept") in five steps: (1) preconditions — the W2b output has a run record, `keep` = keep, `fallback_check` passed, and its decoded pixels re-hash to the recorded value; (2) write `master/<id>_A3.<ext>.tmp` in the same folder; (3) verify the temp file — reopen and fully decode it, check pixel size, 300 DPI, embedded sRGB ICC, and decoded pixels equal to the W2b output (or the retouched file); (4) rename it to its final name (same NTFS volume, replace); (5) hash the final file and only then write the run record's `master` block (record via temp + rename).

A failure or kill before step 5 leaves no `master` block, so `listing-check` and `delivery-check` refuse; a re-run of `export` overwrites the orphan. `.tmp` files are never read and are deleted by `retention`. `listing-check` re-hashes the master file against `master.sha256` on every call. An interrupted W1/W2a/W2b leaves no output or a truncated PNG: `record` fully decodes each PNG and checks that its embedded prompt is the queued one, so it gets no record and can never reach `export`.

### W3 character-set
Stage 2 only: blocked until KC-03 **and** KC-01 have both passed (brief Scope, Q-031); every Stage 2 hour, bootstrapping included, counts against Stage 2's 12 h. `queue` refuses `--purpose character-bootstrap | publisher-set` until the owner has written `publishers/stage2-open.txt` (KC-03 and KC-01 pass dates, KC-01 confirmation file names). Input: ADR-0007 option A (Q-036). The character LoRA is trained on pipeline-generated images curated by the owner, never on publisher art (unless KC-01 / Q-016 confirm model use in writing) and never on new paintings. The work runs in three steps:
1. **Bootstrap:** W1 unchanged + the fixed description block from `characters/CH-nn/` in the positive prompt, queued with `--purpose character-bootstrap --character CH-nn`. Each image gets a normal run record. The owner marks keep/reject with `wclab curate` and lists 10–20 consistent kept candidates (no visible generator artifacts) in the pick list. Bootstrapping trains nothing, so it needs no NFR-002 change, but it is Stage 2 work and waits for KC-03 and KC-01 like the rest.
2. **Character training:** see [training run](#training-run). It must not start before a change request amending NFR-002 is approved through `/ai-lab:change-request` (NFR-002 still allows only the 42 scans).
3. **Set generation:** W1 + a second `LoraLoader(char-CH-nn-vN, strength)` after the style LoRA + the same description block, `purpose: publisher-set`; 12 images judged against the checklist (M-05).

Publisher masters go through `wclab export --size WxH`. Known requirements (Q-040): 300 dpi, TIFF or PNG, sRGB. Those already match `export`. The pixel size per publisher (C-10) is **open Q-040** (owner: owner, to be asked in the KC-01 letter, Q-014). It blocks only the first Stage 2 export: `--size` has no default for publisher masters and `export` refuses to run without one. Retouched files are exported with `--retouched <file>`: the run record keeps both hashes; exact re-generation reproduces the pre-retouch image, and the retouched master is the archived deliverable (C-12 fallback).

### Training run
`train.bat TA-nn` → `wclab manifest` (refuses any image hash not in `scans.sha256`, NFR-002) → `accelerate launch sdxl_train_network.py` with `pipeline/train/style-vN.toml` + `dataset-vN.toml`. Images are the **original scan files** (bucketing resizes in memory), so manifest hashes match the 42-scan list; any crop goes through a derivation entry (source hash → derived hash). Checkpoints every 25 % of steps (`save_every_n_steps`, NFR-018). Manifest fields (R-001, NFR-002): attempt ID; `subset` (which of the 42 scans and the selection reason, e.g. "all 42"); per image: file name, SHA-256, rights note "owner's own work — no publisher-set characters or commissioned art, Q-028", caption file + SHA-256, derivation if any; config file hashes, sd-scripts commit, base-model SHA-256, output LoRA SHA-256.

**Character training (Stage 2, ADR-0007 A).** `train.bat CH-nn-TA-nn` → `wclab manifest --character CH-nn` → the same sd-scripts commit, on SDXL base 1.0, with `pipeline/train/char-vN.toml`. The same local-first rule and RunPod fallback apply (NFR-010, NFR-021). The character manifest lists only the owner's picks, each with its run-record ID, the image SHA-256 (must equal the output hash in that record), a `keep` mark, `purpose: character-bootstrap` and the owner-written caption. It refuses any image without a kept bootstrap record and any file from outside the pipeline. **Precondition:** an approved change request amending NFR-002 to allow such manifests. Until it is approved, `wclab manifest` applies NFR-002 unchanged to every attempt, and the character mode is not built (its work item depends on the CR).

### Determinism rules
For NFR-006 / KC-07, executors must keep:
- `batch_size 1` (one queue item per seed — a batch position changes the noise); ComfyUI's default CPU noise, no custom noise nodes; non-ancestral, non-SDE samplers only (they draw extra noise per step); fixed launch args from the env lock; models referenced by file name and verified by hash at `record` and `regen`; Pillow version pinned for export.
- **No memory-dependent code paths.** On ComfyUI master (checked 2026-10-17), plain `VAEDecode`/`VAEEncode` retry with tiled decoding/encoding when memory runs short (`comfy/sd.py`, warning "Ran out of memory when regular VAE decoding, retrying with tiled VAE decoding"), and `ImageUpscaleWithModel` halves its hard-coded 512 tile on OOM **without any log line** and has no tile input (`comfy_extras/nodes_upscale_model.py`). The rules below hold whether or not the pinned tag has these fallbacks:
  1. Every VAE step is `VAEDecodeTiled` / `VAEEncodeTiled` with tile values fixed in the graph; these nodes call the tiled path directly, so an OOM fails the run instead of changing pixels. `record` and `regen` refuse any graph that contains `VAEDecode` or `VAEEncode`.
  2. `record` and `regen` scan the run's segment of the ComfyUI console log (`<DATA>/logs/comfyui/`, from its "got prompt" line to the next one) and refuse the run on any line matching `out of memory` or `retrying with tiled` (case-insensitive).
  3. W2b, the only step with a silent fallback, runs from a saved PNG after `POST /free {"unload_models": true, "free_memory": true}` (unloads models and resets ComfyUI's execution cache — `main.py` → `PromptExecutor.reset()`), so only the upscaler is loaded and nothing is served from cache. `finalize` then repeats W2b after a second `/free`; `record` accepts the W2b output only if both runs are pixel-identical (`fallback_check`). A halved tile in either run shows up as a difference: the output gets no record, so no master, and W2b is re-queued.
  4. `regen` always posts `/free` first, for the same reason.
- If the first KC-07 check fails, retry once with ComfyUI's `--deterministic` launch flag (exists in [`comfy/cli_args.py`](https://github.com/comfyanonymous/ComfyUI/blob/master/comfy/cli_args.py) on master, verified 2026-10-17: "Make pytorch use slower deterministic algorithms when it can. Note that this might not make images deterministic in all cases."; re-confirm at the pinned release) before applying the C-12 fallback. The flag changes the env lock, so a retry with it means a new reference image.

## Models and assets
| Model / LoRA / node | Source | Hash / version | License |
|---|---|---|---|
| SDXL base 1.0 `sd_xl_base_1.0.safetensors` (6.94 GB) | [HF](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/tree/main) | SHA-256 at download → register | CreativeML Open RAIL++-M (ADR-0001) |
| Style LoRA `style-vN` | Trained here (R-001) | SHA-256 + `TA-nn.manifest.json` | Derivative: Open RAIL++-M use restrictions flow down; data owner's own (C-05, Q-028) |
| `RealESRGAN_x4plus.pth` | [release v0.1.0](https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth) | SHA-256 at download | BSD-3-Clause (repo licence; no separate weights statement on the [repo](https://github.com/xinntao/Real-ESRGAN)) — snapshot the repo LICENSE |
| ComfyUI portable `ComfyUI_windows_portable_nvidia.7z` (CUDA 13.0, Python 3.13) | [docs](https://docs.comfy.org/installation/comfyui_portable_windows), [releases](https://github.com/comfyanonymous/ComfyUI/releases) | Release tag (≥ v0.3.76; v0.41.0 latest on 2026-10-17) + `.7z` SHA-256 | GPL-3.0 (code, local use) |
| ComfyUI-Manager | Bundled, **not enabled** ([docs](https://docs.comfy.org/manager/install)) | — | Not used; NFR-016 version bound applies if ever enabled |
| Custom nodes | **None in Stage 1** (run record `custom_nodes: []`) | — | NFR-017 review before any addition |
| kohya-ss sd-scripts | [repo](https://github.com/kohya-ss/sd-scripts) | Pinned commit; Python 3.10, PyTorch ≥ 2.6.0 per README; venv in env lock `training` section | Apache-2.0 (parts MIT/BSD-3) |
| Character LoRA `char-CH-nn-vN` (Stage 2) | Trained here from owner-curated pipeline images (ADR-0007 A), after the NFR-002 change request | SHA-256 + `CH-nn-TA-nn.manifest.json` | As style LoRA; character rights per KC-01 / Q-016 |

## Compute budget
- **Local:** targets of ≤ 60 s per candidate and ≤ 10 min per A3 (NFR-008); the A3 time is W2a + both W2b runs. Volume: ≤ 22 designs × 8 candidates ≈ 176 candidates + 22 A3 runs per month, inside the [nfr#operating-cost](../02-definition/nfr.md#operating-cost) estimate (≤ 33 GPU-h, ≤ €4 electricity).
- **Electricity in `cost.csv`:** one estimated row per month = GPU-hours (run-record `duration_s` + training logs) × whole-PC draw (the nfr's 0.4 kW until metered once with a plug-in meter during the first timed batch, if the owner has one) × the owner's tariff from their bill (the nfr's €0.40/kWh upper bound until known). It counts toward the NFR-011 totals, which is stricter than leaving it out.
- **Training:** local overnight run ≤ 8 h (NFR-010); sd-scripts states SDXL LoRA training fits 8 GB (10 GB recommended) with `--network_train_unet_only`, cached text-encoder outputs, cached latents and gradient checkpointing ([SDXL doc](https://github.com/kohya-ss/sd-scripts/blob/main/docs/train_SDXL-en.md)). Caching text-encoder outputs rules out caption shuffling.
- **Cloud fallback:** RunPod Secure Cloud RTX 4090 at $0.89/h ([pricing](https://www.runpod.io/pricing), 2026-10-17; ADR-0006, Q-038). Billing runs from pod start to termination, including setup and upload time (profile pitfall), so a run is costed by the time the pod was up, not by training steps. At the nfr's ~3 pod-hour estimate a run costs ≈ $2.7. That is far under €30 and still inside the nfr's ≤ ~$3 operating-cost line, which was priced at the Community rate. The monthly cap is enforced by prepaid top-ups only (NFR-022), logged in `logs/cost.csv` in euros as charged on the card.
- **Per kept design:** ≤ €2 all-in (NFR-011), checked monthly from `cost.csv`.

## Evaluation
- **Style match (M-01, R-010, KC-02):** `pipeline/eval/heldout_prompts.csv` holds 30 prompts written **before** attempt 1 and never used during tuning; attempt *n* uses prompts 10n−9…10n with fixed seeds, so no attempt is judged on prompts seen before (profile pitfall). `wclab blind TA-nn` mixes the 10 generations with 10 random real scans; every file is centre-cropped to the 848 : 1200 aspect, resized to 848 × 1200, saved as 8-bit sRGB PNG with all metadata stripped, renamed randomly and given the same file time; the key goes to `eval/TA-nn/key/`. The owner fills `verdict.csv` (match yes/no); `wclab verdict` tallies the AI images only. Threshold ≥ 6/10; three attempts maximum. **Known limit:** the owner painted the 42 scans and may recognise them; this is recorded in each `verdict.csv` header and not engineered away.
- **A3 quality (M-02, KC-06):** 3 masters from different designs and 1 A3 print of a hand-painted scan, from the same print lab, judged side by side; verdict logged per master.
- **Re-generation (M-08, KC-07):** pixel diff of decoded pixels (not file bytes) = 0 on one reference master per LoRA combination in use, after a restart and after each update.
- **Character consistency (M-05, KC-04, Stage 2):** the owner writes `publishers/consistency-checklist.md` before iteration 1. One iteration = re-curate the bootstrap picks, retrain the character LoRA and regenerate the set (ADR-0007 A). Each of the 12 images is scored; the target is ≥ 10/12 within 2 iterations. If KC-04 fires, the character LoRA is not used.
- **Publisher retouch (M-06, Stage 2):** the owner times each image from opening the file to `export --retouched` and logs it in `logs/retouch.csv` (design ID, minutes, date); target ≤ 30 min.
- **Publisher acceptance (M-07, Stage 2):** the publisher's written answer is saved in `publishers/<publisher>/<set>/` and logged in `logs/publisher.csv` (set, sent date, answer, answer date, file); acceptance criteria stay open (Q-017).
- **Time (M-03, M-10):** minutes per design logged in `shop-test.csv`.
- **Buyer reaction (RISK-009):** during the shop test the owner logs each review, message or complaint in `logs/comments.csv` (date, design ID, channel, text without buyer name, mentions AI yes/no); read at the KC-05 check.
- **Shop sales (M-04, KC-05):** see [shop comparator](#shop-comparator-m-04).

### Shop comparator (M-04)
The owner does not know when the hand-painted listings went live (Q-039). Shopify's products CSV has no publish-date column. `wclab shoplog --orders <file>` therefore uses each hand-painted listing's **first order date as its go-live date** (A-016). This changes how M-04's comparator is measured, not its target or KC-05.

- **Input and buyer data (Q-045):** the Shopify orders export, "Orders by date" from the shop's first order to the export date ([help](https://help.shopify.com/en/manual/orders/export-orders)). The C-02 baseline is one export taken before the build; a second export, taken after the 15th AI-assisted listing's 8-week window has closed, gives the AI-assisted units. The owner downloads each export to a folder outside `<DATA>` and the repo; `shoplog` refuses a path inside either, reads only `Created at`, `Lineitem name`, `Lineitem SKU`, `Lineitem quantity`, `Canceled at`, stores only per-listing counts, and deletes the export once the counts are written. The RUNBOOK step "Shop export" covers where to download and checks the file is gone. Orders with `Canceled at` set are ignored.
- **Hand-painted listing** (grouped by `Lineitem name`; rows whose `Lineitem SKU` is a candidate ID are AI-assisted, NFR-013):
  - proxy go-live = its earliest `Created at`;
  - units = sum of `Lineitem quantity` with `Created at` in [proxy go-live, proxy go-live + 56 days);
  - a listing counts only if that window ended before the export's end date.
  - `shoplog` prints the distinct names it found, so the owner can merge a renamed listing in the optional `logs/listing-aliases.csv`.
- **Comparator:** the median of those units, written to `logs/comparator.csv` with the export's date range and SHA-256. Following M-04, the median of hand-painted units in the same 8 weeks as the AI test is recorded for context only.
- **KC-05 statistic (Q-041):** one aggregate, not a listing-by-listing comparison. For each of the 15 AI-assisted listings, go-live = the listing date logged in `shop-test.csv` (R-011) and units = its `Lineitem SKU` rows in [go-live, go-live + 56 days); a listing with no order counts 0. Statistic = the **mean** of the 15 values; KC-05 fires when mean < comparator. `shoplog` computes it only when all 15 windows have closed before the export's end date (otherwise it prints "n of 15 windows closed" and computes nothing) and writes one row to `logs/kc05.csv`: export date range and SHA-256, the 15 values, mean, comparator, result.
- **Known bias, accepted by the owner (Q-043):** the proxy window starts at a first sale, not at publication, and hand-painted listings that never sold are missing from the export, while AI-assisted listings with no sale count as 0. Both push the comparator up, so KC-05 leans toward "do not scale". The owner accepted this bias; no gap test is run, and the risk entry waits for the next risks.md change request ([deferred](../deferred.md)).

| ID | Assumption | Confidence | How to test | Source |
|---|---|---|---|---|
| A-016 | A hand-painted listing's first order date (orders export `Created at`, matched on `Lineitem name`) stands in for its go-live date; the first-8-weeks window of M-04 starts there. Stricter than the true go-live window. | medium | Not tested — the owner knows no go-live dates and accepted the bias toward "do not scale" (Q-043, audit #4); to be entered in risks.md as a RISK at the next change request ([deferred](../deferred.md)) | Q-039, Q-043 |

## Security
- **Exposure:** ComfyUI keeps its default `127.0.0.1:8188`; `--listen` must never appear in the launch file (`doctor` checks the command line and the listening socket) — NFR-016. ComfyUI-Manager stays disabled (no `--enable-manager`), so no remote node install exists (RISK-002).
- **Code supply:** Stage 1 runs core nodes only; any node later goes through the NFR-017 review, is cloned at a pinned commit and added to the register before it is copied into `custom_nodes/`.
- **Credentials (NFR-023):** no Hugging Face token (SDXL is not gated); RunPod used through the web console, no API key; GitHub through Git Credential Manager (Windows credential store). `scan-secrets` looks for `hf_`, `ghp_`, `github_pat_`, `-----BEGIN` and `key=`/`token=` patterns in run records, manifests, workflows and logs before each backup and push; the git bundle carries no credentials (Git Credential Manager keeps them outside the repo).
- **Repo hygiene:** the `pre-push` hook rejects image, weight and archive extensions, files > 5 MB, and token hits (Q-035).
- **Training data in the cloud:** only the manifest subset + captions are uploaded; pod terminated without a network volume, so its container storage is deleted ([RunPod guide](https://runpod.io/articles/guides/keep-data-secure-cloud-gpus)); deletion screenshot in `training/TA-nn/` (NFR-021).

## Verification strategy
<!-- How each NFR and kind of requirement will be proven: test levels, tools, environments, evidence produced. -->
| Target | How proven | Environment | Evidence |
|---|---|---|---|
| `wclab` logic (R-003, R-006, R-009, NFR-002, NFR-005, NFR-012, NFR-023) | `unittest` (stdlib) with tiny fixture PNGs, fake graphs, fake register; includes refusal cases (unregistered model file blocks `doctor`/`queue`/`record`/`export`; missing `custom_nodes`; manifest without rights note or subset) | Embedded Python, no GPU | Test output in the evidence file |
| Workflows (R-002, R-004) | Reproducible run: graph hash, seed, model hashes in the run record | Owner's PC | Run record + output link |
| NFR-001, NFR-017 | Register review: every model file and code component has a row and a snapshot; `doctor` reports 0 unregistered files | PC | `doctor` output |
| NFR-006, NFR-007, M-08 | `wclab regen` after a restart and after an update via the [update procedure](#operability), one reference per LoRA combination in use; if no newer release appears before 2026-11-07, install the previous stable release first and update to the current one. `unittest`: `record`/`regen` refuse a graph with `VAEDecode`/`VAEEncode`, a log segment with an OOM line, a W2b repeat diff ≠ 0; `doctor` flags sd-scripts venv drift | PC; embedded Python | `logs/regen.csv` row, diff = 0; test output |
| NFR-018 (generation and export) | `unittest` with an injected failure between temp write and rename, and between rename and record update; on the PC, kill ComfyUI during W2a and during W2b, and kill `wclab export` mid-write. Each time: no master under its final name without a `master` block, `listing-check` refuses; a normal re-run then succeeds | Embedded Python; PC | Test output + directory listing in evidence |
| NFR-008, NFR-009 | Timed 20-item queue and 3 timed A3 runs (W2a + both W2b runs); 0 failed runs and no OOM line in the console log. "20-image batch" = 20 queue items at `batch_size 1`, the reading the owner accepted (Q-044, [W1](#w1-gen-candidate)) | PC | Timings in evidence |
| M-04, KC-05, R-011 (`wclab shoplog`) | `unittest` with a fixture orders CSV: cancelled orders, a window still open at the export date, SKU-matched AI rows, an AI listing with no order (counts 0), KC-05 refused with fewer than 15 windows closed, mean vs comparator, a refused path inside `<DATA>`, export deleted after the run; then a run on the C-02 baseline export | Embedded Python; PC | `logs/comparator.csv`, `logs/kc05.csv` + test output |
| R-012 character manifest (Stage 2, after the NFR-002 CR) | `unittest` refusal cases: image without a run record, reject mark, wrong `purpose`, hash ≠ record output hash; first real manifest reviewed by the owner | Embedded Python; PC | Manifest + test output in `training/CH-nn-TA-nn/` |
| NFR-010, NFR-018 (training), NFR-021, NFR-022 | First training attempt timed; kill at ~40 % and resume from the last 25 % checkpoint with `--save_state` + `--resume` (verified in sd-scripts `library/args.py`, 2026-10-17; ADR-0003); cloud: billing settings screenshot (auto-pay off) before the run, cost + deletion after | PC / RunPod | `training/TA-nn/` records |
| NFR-011 | Monthly `cost.csv` total (electricity row included) ≤ €50 and ÷ kept designs ≤ €2 | — | Monthly log |
| NFR-003, NFR-004, NFR-013, NFR-019, M-09 | `listing-check` / `delivery-check` pass before each listing/delivery. For NFR-003 `listing-check` cannot see Shopify: it asks the owner to confirm the C-11 label is in the first lines of the description, records the answer and date in `disclosure.label_confirmed`, and fails on "no" | PC | Check output per design |
| NFR-014, NFR-015, NFR-020 | `retention` monthly; `backup` log ≤ 7 days old with bundle verified; restore test before the first listing from the USB drive alone (1 master + record, and a clone of the latest bundle whose register and env-lock hashes match the backup log); rebuild drill ≤ 4 h before Stage 2 with no GitHub or internet downloads | PC + USB | Backup log, drill time log |
| NFR-016 | Port check from a phone/other PC on the LAN; `doctor` version line | LAN | Screenshot / output |
| Owner judgments (M-01, M-02, M-05, M-06, M-07) | Protocols in [evaluation](#evaluation) | — | Verdict files, `retouch.csv`, `publisher.csv` |

## Operability
- **Setup order (KC-03, ≤ 18 h to the first A3):** (1) `winver` → note Home/Pro (Q-034); (2) block driver updates via Windows Update — Pro: Group Policy "Do not include drivers with Windows quality updates"; Home: `ExcludeWUDriversInQualityUpdate=1` registry value (community-reported as unreliable, [elevenforum](https://www.elevenforum.com/t/enable-or-disable-include-drivers-with-windows-updates-in-windows-11.2232/post-109355)) — on both editions `doctor`'s driver check is the real guard; (3) rename the old portable folder to `…_retired` ([old install](#operability) below), extract the new portable `.7z`, write `env.lock.json`; (4) models + register; (5) W1; (6) sd-scripts: Python 3.10 from the installer archived in `<DATA>/env`, venv, env lock `training` section + attempt 1; (7) W2a/W2b + export — after the first A3, delete the retired folder; (8) run records.
- **Session start:** `wclab doctor`. Any drift (driver, ComfyUI, sd-scripts venv, packages, launch args) → no commercial runs until the update procedure has run. **R-009:** the ComfyUI UI can load any file placed in the model folders, so the refusal is enforced by keeping unregistered files out: an unregistered model file or custom node blocks the session — `doctor` exits non-zero and `queue`, `finalize`, `record` and `export` repeat the check and stop — until the file is registered or moved out.
- **Update procedure (NFR-007):** backup → copy the portable folder to `ComfyUI_portable_prev` → update (stable release or driver) → new env lock → `regen` on each reference image → diff 0: keep, log; diff ≠ 0: swap folders back / reinstall the archived driver, log, KC-07 note.
- **Backup (NFR-015):** `wclab backup E:\` = `scan-secrets` → `robocopy` of `<DATA>` to `E:\wclab-backup\data` without purge (a source loss never deletes the backup copy) → `git bundle create E:\wclab-backup\repo\wclab-<date>.bundle --all` + `git bundle verify` (last 8 bundles kept) → log line (bundle SHA-256, HEAD commit, `components.csv` and `env.lock.json` SHA-256). Restore and rebuild need only the drive (NFR-020): Git for Windows from the backed-up `env/` → `git clone` the latest bundle → extract the archived `.7z` → Python 3.10 + offline wheels for sd-scripts → restore `<DATA>` → `regen`.
- **Recurring operations time (C-09, estimate):** session checks ~6 min/week (3 sessions), weekly backup ~15 min, comments log ~5 min, monthly retention/cost/3-record spot check ~40 min (≈ 10 min/week) → ≈ 35 min/week, ≈ 2.5 h/month of the ~26 h. Occasional: an update with its regen ~1 h; a cloud run adds ~20 min of checkpoint downloads. Logged as `ops` in `logs/time.csv`. It fits the 15-listing test; at M-10's 22-design ceiling (22 h + ~4 h retouch ≈ 26 h) it leaves no slack, which RISK-010's trigger watches.
- **Recovery (Q-032):** every `wclab` failure ends with one `Recovery:` line pointing to an anchor in `pipeline/RUNBOOK.md`, written as copy-paste steps.
- **Old ComfyUI install (Q-033, Q-037):** retired (ADR-0002). At setup step 3 its folder is renamed to `…_retired` and is never launched again (it would also take port 8188). Before deleting it, the owner copies out any personal images from its `output/` folder, outside `<DATA>`. It is deleted after the new install produces its first A3 (setup step 7). None of its models or nodes are reused: every model is downloaded fresh and hashed into the register. `doctor` flags any listener on 8188 whose process path is not `C:\wclab\ComfyUI_portable`.

## Decisions
<!-- Index of ADRs with one line each. -->
| ADR | Decision | Status |
|---|---|---|
| [ADR-0001](../decisions/ADR-0001-base-model.md) | SDXL base 1.0 as the base model | draft |
| [ADR-0002](../decisions/ADR-0002-comfyui-runtime.md) | Clean pinned ComfyUI portable, core nodes only, env-lock drift guard; old install retired — renamed at setup, deleted after the new install's first A3 (owner, Q-037) | draft |
| [ADR-0003](../decisions/ADR-0003-lora-training-tool.md) | kohya-ss sd-scripts, same pinned config locally and in the cloud; venv in the env lock | draft |
| [ADR-0004](../decisions/ADR-0004-a3-upscale-export.md) | Core-node hires pass (W2a) + Real-ESRGAN ×4 (W2b, repeated) + safe script export for A3 masters | draft |
| [ADR-0005](../decisions/ADR-0005-run-records-storage.md) | File-based run records and logs under one data root, written by `wclab` | draft |
| [ADR-0006](../decisions/ADR-0006-cloud-training-host.md) | RunPod Secure Cloud RTX 4090, prepaid, no network volume, as training fallback (owner, Q-038) | draft |
| [ADR-0007](../decisions/ADR-0007-stage2-character-input.md) | Stage 2 character LoRA bootstrapped from owner-curated pipeline images (owner, Q-036), after KC-03 and KC-01; NFR-002 CR first | draft |

## Open design questions
<!-- optional -->
Design inputs taken from the approved artifacts (owner may correct): runtime = ComfyUI on the owner's Windows 11 PC, RTX 4070 12 GB, 64 GB RAM, 2 TB free (C-07); cloud GPU only for training after a failed local attempt, prepaid, ≤ €30/run, ≤ €50/month (Q-027, C-08, NFR-021, NFR-022); data store = local file system + weekly USB backup (Q-024, NFR-015); retention per Q-026 / NFR-014; operator = the owner alone, ~6 h/week (C-09); no web app, no auto-posting (Q-001); weights commercial-use only, FLUX.1 [dev] excluded (C-04).

| ID | Question | Answer | Date |
|---|---|---|---|
| Q-032 | How comfortable is the owner with running commands in a terminal and editing small text files? | "I can follow copy-paste steps." | 2026-10-17 |
| Q-033 | Is ComfyUI installed on the PC today, and in which form? | "Windows portable package — I've used it casually for text-to-image with downloaded workflows; I've never trained a LoRA." | 2026-10-17 |
| Q-034 | Which Windows 11 edition runs on the PC? | "I don't know." — the design covers Home and Pro; the first setup step checks the edition. | 2026-10-17 |
| Q-035 | Where do the pipeline's workflow files, scripts and run-record schema live under version control? | "This git repo plus a private remote, e.g. a private GitHub repository (Recommended)." | 2026-10-17 |
| Q-036 | Which input may train the Stage 2 character (C-05)? | "A. Your pipeline's own generated images, picked by me, train a character LoRA (Recommended)." — ADR-0007 | 2026-10-17 |
| Q-037 | Retire the existing ComfyUI portable install? | "Retire it (Recommended)." — ADR-0002 | 2026-10-17 |
| Q-038 | RunPod Secure or Community Cloud for a fallback training run? | "Secure Cloud, RTX 4090 (Recommended)." — ADR-0006 | 2026-10-17 |
| Q-039 | How are the hand-painted listings' go-live dates known for the M-04 comparator? (Shopify's [products CSV help](https://help.shopify.com/en/manual/products/import-export/using-csv) lists no publish-date column, only "Published on online store" true/false — checked 2026-10-17) | "I don't know them." → each hand-painted listing's first order date in the orders export stands in for its go-live date (stricter comparator). | 2026-10-17 |
| Q-040 | Each publisher's required pixel size for Stage 2 masters (C-10) | "I don't know yet; I'll ask in the KC-01 letter (Q-014) — all I know is they want 300 dpi TIFF or PNG, sRGB." → stays open, owner: owner; blocks the first Stage 2 export only. | 2026-10-17 |
| Q-041 | Which statistic decides KC-05? (audit #3) | "A. The average 8-week units of the 15 AI-assisted listings (Recommended)." — mean of the 15 vs the comparator; matches KC-05's wording, no supersede. | 2026-10-17 |
| Q-042 | Which audit majors are fixed in the revision pass? (audit #1, #2, #5, #6) | "#1, #2, #5 and #6 — fix all four." | 2026-10-17 |
| Q-043 | How is the A-016 proxy tested? (audit #4) | "B. No gap test — I don't know my listings' go-live dates, so I accept that KC-05 may lean toward "do not scale"." | 2026-10-17 |
| Q-044 | How is NFR-009's "20-image candidate batch" read? (audit #7) | "A. Accept the reading at GATE-3 (Recommended) — a "batch" for me is a queue of 20 images, one per seed." | 2026-10-17 |
| Q-045 | How is buyer data in the Shopify orders export handled? (audit coverage, privacy) | "A. Download the export outside the data folder and repo, keep only per-listing counts, delete the export (Recommended)." | 2026-10-17 |
