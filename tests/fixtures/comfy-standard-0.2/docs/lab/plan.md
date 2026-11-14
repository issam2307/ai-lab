---
id: plan
type: plan
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-11-14
---

# Plan — Watercolor ComfyUI pipeline

## Solution
<!-- Written by the architect. The simplest shape that meets every requirement and quality requirement in the brief within its constraints, in at most 10 lines; then one `###` subsection per component, stage or flow so items can link to it precisely. -->
A small Python command-line tool, `wcp`, kept in this repository, drives a pinned ComfyUI through its local web interface (`127.0.0.1` only). ComfyUI runs inside WSL2 on the owner's PC (D-05, D-06). Everything uses one base model, SDXL 1.0 (D-01). On top of it sit a style LoRA, a small add-on model that teaches the base model the owner's look, trained with kohya sd-scripts on the owner's own scans (D-02). Each owner-made character gets its own character LoRA (D-03). A tiled re-painting pass, run with the same style LoRA, enlarges a picked image to a print master (D-04).
Flow: scene list → candidates → owner picks → enlarge → owner touches up in their own editor → `wcp finish` exports every size, checks the files and records the approval.
Every output has a settings file beside it and a line in one append-only run log. Nothing is ever overwritten. Workflows, scripts, configs, scene lists and version locks live in git. Images and models live in a data folder outside the repository (D-07) and are backed up to an external drive (D-08).
Deliberately not built: Shopify listing or upload, delivery to publishers, cloud or paid services, publisher-set characters, training on anything but the 42 scans.
The working pipeline (C-07, A-061; about 2027-01-26, O-034) is stages 1–8 plus run folders, run report, PC safety, backup and the listing check, which comes before any piece is listed (O-019, O-035). These come after it, with their design kept: character models, remake and prune.

### Pipeline flow
| # | Stage | Trigger | Input → output | Serves |
|---|---|---|---|---|
| 1 | Prepare training set | `wcp dataset` | scan manifest, owner captions, reference list → `training/<n>/` + `training-list.csv` | R-001, Q-02, Q-05 |
| 2 | Train style model | `wcp train` | training list + settings TOML → `style-models/wc-style-v<n>/` | R-001 |
| 3 | Style check | `wcp eval` | style model, 10 test scenes, 10 reference paintings → shuffled review folder, `marks.csv`, score | G-02, S-01 |
| 4 | Generate set (unattended) | `wcp generate <scenes.yaml>` | scene list → `runs/<run-id>/` candidates + settings files + report | R-002, R-003, R-005, R-006, R-008 |
| 5 | Pick | owner fills `runs/<run-id>/picks.yaml` | candidates → one pick per scene | R-007 |
| 6 | Enlarge (unattended) | `wcp enlarge <run-id>` | picks → `finals/<final-id>/v<nnn>/raw-master.png` | R-004 |
| 7 | Touch up | owner, own editor | raw master → layered file + flattened `touched-master.png` | Q-14, K-02 |
| 8 | Finish | `wcp finish <final-id> --minutes <m> --layered <path>` | touched master → size exports, file checks, approval line in run log | R-004, Q-08, Q-09, Q-14 |

```yaml
# scenes.yaml (sketch)
set: hedgehog-garden          # slug; prefixes run-id and final-id
character: hazel-hedgehog     # optional; must exist in characters/ with owner_made: true
style_model: wc-style-v2
candidates: 4                 # per scene (A-029)
scenes:
  - {id: s01, text: "sitting under a foxglove, morning light", orientation: portrait}
```

### Models, add-ons and licences
Licence table (Q-01, Q-13). These are the only components. Adding one needs a row here first, through `/lab:change`.

| Component | Pin | Licence | Selling and licensing outputs | Source |
|---|---|---|---|---|
| ComfyUI | release tag + commit | GPL-3.0 | allowed (private use) | [LICENSE](https://github.com/Comfy-Org/ComfyUI/blob/master/LICENSE) |
| SDXL 1.0 base (`.safetensors`) | SHA-256 | CreativeML Open RAIL++-M | allowed: royalty-free, licensor claims no rights in outputs; Attachment A use limits (A-032) | [LICENSE.md](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md) |
| kohya-ss sd-scripts | commit | Apache-2.0 | allowed (training tool) | [repo](https://github.com/kohya-ss/sd-scripts) |
| ComfyUI_UltimateSDUpscale + its submodule | commit | GPL-3.0 (both) | allowed (private use) | [repo](https://github.com/ssitu/ComfyUI_UltimateSDUpscale), [submodule](https://github.com/Coyote-A/ultimate-upscale-for-automatic1111) |
| Style and character LoRAs | SHA-256 | owner's own, trained on owner-made images | allowed | training lists |

Not used: enlarging models, image-reference adapters, ComfyUI-Manager, partner (paid) nodes. Python packages are pinned in one lock file per environment, and the builder records each package's licence there.

### Style model training
- Split the 42 scans: 10 go to the fixed reference list (Q-05), 32 to training. The owner writes the captions: trigger word plus subject, pose and background, and no style words (A-030). The originals in `scans/` are read-only. Training uses resized copies.
- Training runs `sdxl_train_network.py` in its own Python environment, with the memory-saving options from its docs (gradient checkpointing, cached latents and text-encoder outputs, `--no_half_vae` with fp16), to fit in 12 GB (C-06, A-038).
- Each attempt gets a new version folder holding the LoRA, `training-list.csv` (scan ID + SHA-256), the settings TOML, the log and the style-check score. Attempts are numbered for S-01.
- `wcp dataset` refuses any file whose hash is not in the scan manifest or is in the reference list (Q-02, Q-05).

### Character consistency
- Each character lives in `characters/<slug>/`, which holds `character.yaml` (name, `owner_made: true`, date, the marking and colour words added to every prompt, LoRA weights) and the owner-made sheet and views (A-031).
- The character LoRA is trained with the same tool and has its own trigger word. It is applied together with the style LoRA (R-003).
- A second round may add pipeline outputs of that character that the owner approved. They are tagged as such in the character's list and never go into style training (C-03).
- `wcp` refuses any character without `owner_made: true`, so publisher-set characters stay out (K-10).

### Enlarging and print sizes
- The master is 2:3 at 7200×10800 (portrait) or 10800×7200 (landscape), which is 24×36 in at 300 ppi (Q-08). Each smaller size is a crop of the master to its own ratio, then a downscale. Nothing is ever enlarged at export. Crops are centred unless `final.yaml` gives an offset. Each final has one orientation (A-028).
- The enlarge chain repeats two steps: a Lanczos resize of at most ×2, then a tiled refine (`UltimateSDUpscaleNoUpscale`) with SDXL, the style LoRA and the character LoRA at low denoise. The last pass lands exactly on the master size. Denoise, tile size and steps live in the workflow file and are copied into the settings file (K-08).
- `config/sizes.yaml` holds name, inches, ratio, pixels and channel for each size. Publisher specs become rows there later.
- Shopify files are JPEG in sRGB with the profile embedded and a 300 ppi tag. Each one is written fresh from pixels, so ComfyUI's embedded prompt and workflow text never reach a sold file. Limits: ≤ 500 MB per file and ≤ 5 GB per final (D-09, A-017).

### Run folders, versions and safe re-runs
- Data root: `~/watercolor-data/` on the WSL filesystem, outside the repository. The owner opens it through `\\wsl.localhost\`. It holds `scans/ reference/ training/ style-models/ characters/ models/ runs/ finals/ listings/ runlog.jsonl`.
- IDs: run `<set>-<YYYYMMDD-HHMM>-<n>`, output `<run-id>-<scene>-<k>`, final `<set>-<scene>`, version `v001`, `v002`, and so on.
- Every write goes to a `.partial` name first and is then renamed. Writes are create-only and refuse any existing path. An approved version folder is made read-only. A re-run means a new run-id. A second finish means the next version (Q-03).
- The settings file `<output-id>.json` records: scene text, full prompts, seed, size, sampler, steps and CFG, the workflow file and its git commit, the ComfyUI and add-on commits, every model file with its SHA-256, the style and character versions, and `ai_assisted: true` (R-006, Q-04, Q-07, Q-10).
- `runlog.jsonl` gets one line per event: made, picked, enlarged, approved (with minutes and the layered-file hash), exported. It is the source for G-01 and S-02.

### Owner approvals, delivery and listing
The owner approves the style-check marks, the picks, the touch-up and `wcp finish`, and the listing check: `checklists/listing-check.md`, filled once per listing as `listings/<final-id>-v<nnn>.md` (A-060, Q-12). The listing check is built as its own part straight after finishing (O-019). Every `wcp finish` ends by printing `Not for sale yet: <final-id> v<nnn> may not be listed until listings/<final-id>-v<nnn>.md is signed.` A check stays unsigned until the owner's and buyers' countries are entered (A-020, unverified). The owner uploads to Shopify by hand from `finals/<id>/v<nnn>/shopify/`. No code path uploads, emails or posts. The only network address `wcp` uses is `127.0.0.1` (R-007, C-01).

### Quality measure and reference set
- `reference/reference-list.csv` (10 scan IDs + hashes) and `config/test-scenes.yaml` (10 fixed descriptions) are read only by `wcp eval`.
- Style check: the 10 test images and the 10 reference paintings are mixed under random numbers. The key stays in a file the owner opens only after marking. The score is checked against G-02 (≥ 7) and S-01 (fewer than 6 after the 3rd attempt means stop).
- Character check: 6 fixed scenes per test character, marked against the sheet (G-03, ≥ 5). Print check: a script checks sizes, then the owner marks each final at 100 % zoom (G-04, ≥ 9 of 10).

### Run report and stop switch
- `report.md` is written at the end of every generate, enlarge and finish run, including stopped or crashed runs (it is written in a `finally` block). It lists what was asked for, produced, failed and missing. Each file must exist, decode fully, have the expected pixel size and not be blank (pixel spread above a floor) (Q-06, R-008).
- Ctrl-C or `wcp stop` (which creates a `STOP` file) is checked between jobs. On a stop, `wcp` calls ComfyUI `POST /interrupt` and clears the queue, deletes `.partial` files and marks the report "stopped". Generate never writes into `finals/`.

### PC safety
- ComfyUI is started only by `wcp comfy`, with `--listen 127.0.0.1 --disable-partner-nodes --offline` and never `--enable-manager` (D-06, D-10).
- `wcp doctor` checks the listen address, the ComfyUI commit, `custom_nodes/` against `lock/addons.yaml`, that every model file is `.safetensors` with a hash matching `lock/models.yaml`, and that no token appears in the repository or its history (Q-11, Q-13).
- Add-ons are installed by `git clone` plus checkout of the pinned commit, after a review recorded in the lock: network calls, subprocesses, `eval`, and downloads at import time.
- Builder agents never open image files (scans, outputs, character art), because viewing one sends it off the PC (C-01). All checks print numbers and paths.
- SDXL and kohya downloads need no account. If a token is ever needed, it lives in the user's Hugging Face cache, outside the repository (Q-11).

### Data stored, backup and retention
- Kept: scans, training lists, style and character models, model files and locks, every settings file, `runlog.jsonl`, and the raw master, layered file, touched master and exports of every final.
- `wcp backup <mount>` copies everything kept to `<mount>/watercolor-backup/`, re-checks each copy's SHA-256 and appends a line to `backup-log.csv` (date, mount, `trial`, files, dated copies, unexpected changes, failures). It never overwrites or deletes on the drive; append-only logs follow A-048. Run it after each training and each finished set (Q-07, D-08). A file that changed since its last copy is handled by kind (A-062):

| Kind | Files | When it changed |
|---|---|---|
| Hand-edited | `captions.csv`; in `characters/<slug>/`: `character.yaml`, `images.csv`, the owner's sheet and views; `runs/<run-id>/picks.yaml`; every `marks.csv` (style, character and print checks); `listings/*.md`; in an unsealed version folder: `final.yaml`, `touched-master.png`, the layered file; from the repository: `config/test-scenes.yaml`, `config/wcp.yaml`, `scenes/*.yaml` | the new content becomes a new dated copy `<stem>.<YYYYMMDD-HHMM><ext>` beside the old one on the drive |
| Must never change | `scans/` and its manifest, `reference/reference-list.csv`, every `training-list.csv`, every model file (`*.safetensors`), raw masters, exports, everything in a sealed version folder (one with an `approved` run-log line) | the backup stops: the drive copy stays untouched, the file is named in the report, a failure is counted, exit non-zero |
| Anything else (`wcp`'s create-only files) | settings files, reports, check keys | dated copy, listed as "unexpected change" in the report |

- The repository goes to the drive as a new dated git bundle each time; its hand-edited files are also copied as files, so uncommitted edits are kept.
- A target is a trial, logged `trial: true`, when `--trial` is given or it lies under `/tmp`, inside the data root or the repository, under `/mnt/c`, or on the data root's filesystem (A-063). A trial line never counts as a clean backup.
- With no drive mounted, `wcp backup` refuses and says so. The backup item then asks the owner; buying a drive needs an explicit yes (C-04, A-035).
- `wcp prune <set> --drive <mount>` is run by the owner after a set is approved; it only lists unless `--yes` is given (A-057). It deletes unpicked candidates and in-between enlargement images. Their settings files stay, so any of them can be made again. It refuses unless the drive is mounted at `<mount>` and the drive's own `backup-log.csv` has a line for that mount with `trial: false` and 0 failures, dated after the set's last `approved` line. Until a real-drive backup exists, it deletes nothing. Just before deleting each candidate, it re-hashes the drive copy; a missing or mismatched copy keeps the file and reports it. `work/` images are never on the drive (A-048), and the recorded passes re-make them (A-064).

## Decisions
<!-- Choices that are expensive to reverse, constrain several items, or carry cost or licence weight. Prices, limits and licence terms come with a source URL, or are logged as unverified in assumptions.md. -->
| ID | Decision | Chosen | Alternative considered | Why | Cost / licence | Source |
|---|---|---|---|---|---|---|
| D-01 | Base model | SDXL 1.0 base | FLUX.1 [dev] | Its licence allows selling outputs, it has mature style-training tools and it fits 12 GB (Q-01, C-06, R-002). FLUX.1 [dev] needs a paid commercial licence (C-04, K-03). | Free; CreativeML Open RAIL++-M, royalty-free, no claim on outputs, Attachment A use limits (A-032) | [LICENSE.md](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md), [FLUX licence](https://help.bfl.ai/articles/9272590838-self-serve-dev-license-overview-pricing) |
| D-02 | Style-training tool | kohya-ss sd-scripts `sdxl_train_network.py`, in its own environment, outside ComfyUI | A training add-on node inside ComfyUI | It is not an add-on running inside ComfyUI, so there is less code to vet (Q-13). It has documented SDXL memory-saving options (R-001, C-06). | Free; Apache-2.0 | [repo](https://github.com/kohya-ss/sd-scripts), [SDXL doc](https://github.com/kohya-ss/sd-scripts/blob/main/docs/sdxl_train_network.md) |
| D-03 | Character consistency | One character LoRA per owner-made character, used with the style LoRA | Image-reference adapter (IP-Adapter): needs the ComfyUI_IPAdapter_plus add-on, which has been maintenance-only since 2025-04-14, and a CLIP image encoder whose model card calls any deployed use "out of scope" | It adds no new model or add-on (Q-01, Q-13) and holds markings across poses (R-003, G-03). Costs owner painting time (A-031). | Free; owner's own | [IPAdapter_plus](https://github.com/cubiq/ComfyUI_IPAdapter_plus), [CLIP card](https://huggingface.co/laion/CLIP-ViT-H-14-laion2B-s32B-b79K) |
| D-04 | Enlarging method | Resize of at most ×2, then a tiled refine with SDXL and the style LoRA (UltimateSDUpscale "No Upscale" node), repeated to the master size | A dedicated enlarging model | The refine re-paints watercolor texture in the owner's style (K-08, R-004). No enlarging model means no extra licence (A-018) and no non-`.safetensors` file (Q-13). | Free; GPL-3.0 add-on and submodule | [repo](https://github.com/ssitu/ComfyUI_UltimateSDUpscale), [submodule](https://github.com/Coyote-A/ultimate-upscale-for-automatic1111) |
| D-05 | Orchestration | `wcp` (Python) calls ComfyUI's local web interface (`POST /prompt`, `GET /history/{id}`, `POST /interrupt`, `POST /queue`) with API-format workflow files kept in git | Batch runs from ComfyUI's browser interface or batch add-on nodes | Unattended sets, settings files, create-only writes and reports need code outside the graph (R-005, R-006, R-008, Q-03, Q-06). | Free | [server.py](https://github.com/Comfy-Org/ComfyUI/blob/master/server.py) |
| D-06 | Where it runs | ComfyUI installed by hand in WSL2 on the owner's PC, pinned to a release tag and launched with `--listen 127.0.0.1 --disable-partner-nodes --offline` | The Windows portable build | One environment for the repository, the lab checks, pinning and `wcp` (Q-04). Reachable from this PC only. No paid nodes (Q-13, C-01, C-04). | Free; GPL-3.0 | [cli_args.py](https://github.com/Comfy-Org/ComfyUI/blob/master/comfy/cli_args.py) |
| D-07 | Where files live | Text in git; images and models in `~/watercolor-data/`, outside the repository | Git LFS (large-file storage) inside the repository | Pushing the repository would upload paintings (C-01). Keeps git small (Q-04). | Free | design |
| D-08 | Backup target | An external drive the owner already has, kept unplugged between backups (A-035) | Cloud backup | Uploads are forbidden (C-01). The scans are the only copies (Q-07). | Free if the owner has a drive. Owner answered "I don't know", so the default stands (A-035): if no drive is mounted, the backup item asks the owner, buying one needs an explicit yes (C-04), and prune refuses until a backup on a real drive exists | owner answer (A-035) |
| D-09 | Shopify file format | One JPEG per size, sRGB, 300 ppi, written fresh without embedded metadata | One PNG per size | Smaller files under the delivery limits (Q-09). No prompt or workflow text in sold files (Q-12). | Free | [Shopify digital downloads](https://help.shopify.com/en/manual/products/digital-service-product/digital-downloads) |
| D-10 | Add-on control | No ComfyUI-Manager; add-ons installed by pinned git commit after a recorded review | Installing through ComfyUI-Manager | ComfyUI-Manager stays off unless `--enable-manager` is passed. Pinned installs keep unvetted code off the PC that holds the shop login (Q-13, K-11). | Free | [cli_args.py](https://github.com/Comfy-Org/ComfyUI/blob/master/comfy/cli_args.py) |

## How it is checked
<!-- For each quality requirement and each kind of requirement: how it is proven (test, tool, sample, measurement). Items turn these into Verify lines. -->
| What | Checked by | Evidence |
|---|---|---|
| Q-01 licences | `wcp doctor` lists every installed component and fails on any without a licence-table row | doctor output + licence table |
| Q-02, C-03 training rights | Unit test: `wcp dataset` rejects a file that is not in the scan manifest. Check `training-list.csv` hashes against the manifest. `wcp` refuses a character without `owner_made: true`. | test log, training list |
| Q-03 no overwrite | Run a 2-scene set twice and finish one final twice; first-run hashes unchanged; unit test: write to existing path refused | hash listing before/after |
| Q-04 repeatable | `wcp remake` on 3 outputs: mean absolute pixel difference ≤ 1 level in 255 (A-034) plus an owner side-by-side look. `wcp doctor` shows every pin. If the difference is too large, add `--deterministic`. | compare output |
| Q-05 reference set | Unit test: a planted reference scan makes `wcp dataset` fail; the reference list is stored apart from the training lists | test log |
| Q-06 failures visible | Sample run that forces a deleted output, a blank image, a truncated file and a Ctrl-C mid-batch. The report flags all four, no `.partial` file is left, `finals/` is untouched. | report.md |
| Q-07 traceable, backed up | Trace 3 finals: final → run log → settings file → style version → training list. Backup check re-hashes the drive copy. Test: after a first backup, edit `picks.yaml` and alter one scan; the second backup saves the picks as a dated copy beside the old one, stops on the scan, and leaves every drive copy unchanged. A backup into a temporary folder logs `trial: true`. | trace notes, backup-log.csv, test log |
| Q-07 prune safety | Tests: prune refuses with no drive mounted, with only a trial line, and with a clean line older than the set's last approval; it keeps and reports a candidate whose drive copy was removed or altered after the backup | test log, `prune-<k>.sha256` |
| Q-08 sizes | Size script on every export: pixels = inches × 300 for each orientation, a 300 ppi tag, an sRGB profile | finish report |
| Q-09 file limits | Each file ≤ 500 MB and each final ≤ 5 GB, checked in `wcp finish` | finish report |
| Q-10 AI flag | Every output line in the run log has `ai_assisted: true`; the listing check records the disclosure decision | run log scan |
| Q-11 tokens | `wcp doctor` searches the files and git history for token patterns | doctor output |
| Q-12 listing | One filled listing check per listing before it goes live; A-020 checked first. Every `wcp finish` output ends with the "Not for sale yet" line naming that listing check | `listings/*.md`, finish output |
| Q-13 PC safety | `wcp doctor`: add-ons match the lock; only `.safetensors` model files with matching hashes; listening on `127.0.0.1:8188` only; partner nodes off | doctor output |
| Q-14 hand-finishing | Trace 3 finals: raw master, layered-file hash and minutes all present | run log + final folder |
| Training (R-001) | One training attempt makes a complete version folder; style-check score recorded | version folder, `marks.csv` |
| Generation and character (R-002, R-003) | Style check (G-02 ≥ 7 of 10, S-01) and 6-scene character check (G-03 ≥ 5 of 6) | `marks.csv` scores |
| Enlarging (R-004) | Enlarge 10 picks; the owner marks flaws at 100 % zoom (G-04 ≥ 9 of 10) | marks file |
| Unattended set (R-005, R-008) | Run 6 scenes from one scene list with the owner away; report complete | report.md |
| Settings saved (R-006) | Unit test: settings-file schema validation on every output; remake (Q-04) | test log |
| Nothing leaves the PC (R-007) | Code search: no network address other than `127.0.0.1` and no upload, mail or Shopify calls | search output |
| Stop-ifs (S-01, S-02) | `wcp eval` score per attempt; average touch-up minutes from the run log over the first 10 finals, against the owner's hand-painting time (A-036) | eval scores, run log |

## Done rules
<!-- Every item meets these before it is accepted. The base lines, plus the type profile's "Done additions", plus one line per quality requirement items must prove. -->
| ID | Rule | Evidence expected |
|---|---|---|
| DONE-1 | Every acceptance criterion's Verify command ran and passed | evidence record |
| DONE-2 | No test or check weakened or removed | the diff |
| DONE-3 | Re-running the step causes no duplicate effect and overwrites nothing (Q-03) | a test or dry run showing first-run files unchanged |
| DONE-4 | A dry run or sample run was executed | its log or `report.md` in the evidence |
| DONE-5 | The failure path was tested: the report flags the failure and no `.partial` or half-written file is left (Q-06) | report.md of the forced-failure run + file listing |
| DONE-6 | Where outputs are judged, the score is reported against its threshold on the reference set only: style ≥ 7 of 10 (G-02), character ≥ 5 of 6 (G-03), print flaws ≥ 9 of 10 clean (G-04) | `marks.csv` / marks file with the score |
| DONE-7 | No model, add-on, library or package added without a licence-table or lock-file row giving its source and licence (Q-01) | licence table / lock diff + `wcp doctor` output |
| DONE-8 | Every exported file opens, has the size and format its row in `config/sizes.yaml` gives, and meets the Shopify limits — ≤ 500 MB per file, ≤ 5 GB per final (Q-08, Q-09) | finish report |
| DONE-9 | Every third-party element has a recorded licence that allows selling and licensing outputs; no training or character image is outside the owner's own work (Q-01, Q-02) | licence table + training-list hashes against the scan manifest |
| DONE-10 | Files meant for buyers contain nothing that a listing could misstate: no embedded prompt or workflow text; the `ai_assisted` flag is set in the run log (Q-10, Q-12) | metadata dump of an export + run log scan |
| DONE-11 | Every output has its settings file with every field the schema requires, and 3 sampled outputs re-make within the agreed difference (R-006, Q-04) | schema test log + remake comparison |
| DONE-12 | `wcp doctor` passes: listening on this PC only, add-ons and model files match the locks, only `.safetensors` model files, no token in the repository or its history (Q-11, Q-13) | doctor output |
| DONE-13 | No builder agent opens an image file; checks print numbers and paths only; no code path calls any address other than `127.0.0.1` (C-01, R-007) | code search output + the builder's tool log |
| DONE-14 | Every final records its raw master, layered-file hash and owner minutes (Q-14) and can be traced to its run, settings and style version (Q-07) | trace of the final in the run log |

## Shared rules
<!-- Written by the planner: every format, naming rule or interface more than one item relies on, written once. Items link here instead of restating it. -->
| Rule | Definition | Used by |
|---|---|---|
| Repository layout | `pyproject.toml` (the `wcp` package and its exact pins). `wcp/`: `cli.py` (entry point, one subcommand per command, `load_config()`), then one module per job: `comfy.py doctor.py store.py runlog.py settings.py report.py dataset.py train.py backup.py scenes.py generate.py evaluate.py enlarge.py finish.py remake.py prune.py`. `workflows/` (`generate.json`, `enlarge.json`, ComfyUI API format). `config/` (`wcp.yaml`, `sizes.yaml`, `test-scenes.yaml`, `train-style.toml`). `scenes/` (scene lists). `lock/`. `scripts/install.sh`. `checklists/`. `tests/test_<module>.py`. `CHANGELOG.md` at the root. No image or model file is ever committed (D-07). | all items |
| Local paths and config | ComfyUI in `~/comfyui`, kohya sd-scripts in `~/kohya-sd-scripts`, each with its own `venv/`. `wcp` in `~/.venvs/wcp` (Python 3.11 or later, `pip install -e .`). Data root `~/watercolor-data` (A-039). `config/wcp.yaml` keys: `data_root`, `comfyui_dir`, `kohya_dir`, `comfy_host: 127.0.0.1`, `comfy_port: 8188`, `style_trigger`, `expected_scans: 42`, `reference_count: 10`, `blank_floor: 2.0`, `hand_painting_minutes` (left empty until the owner enters it, A-036). Items add keys from this list only. | WI-001, WI-003, WI-004, WI-005, WI-008, WI-011 |
| Commands | Tests: `~/.venvs/wcp/bin/python -m pytest tests/<file>`. Safety check: `wcp doctor` (exit 0 means pass). From WI-003 on, ComfyUI is started only with `wcp comfy`. | WI-003 onward |
| Data root and IDs | Folders and ID formats exactly as in [Run folders, versions and safe re-runs](#run-folders-versions-and-safe-re-runs). The data root also holds `captions.csv`, `STOP` and `backup-log.csv`. | WI-004 onward |
| Model locations | The base model sits in `<data root>/models/checkpoints/`. LoRAs stay in their version folders. `style-models/` and `characters/` are listed as LoRA folders in ComfyUI's `extra_model_paths.yaml`, which `scripts/install.sh` writes. A workflow therefore names a LoRA as `wc-style-v<n>/wc-style-v<n>.safetensors` (A-049). | WI-001, WI-003, WI-006, WI-008, WI-010, WI-012 |
| Lock files | `lock/tools.yaml`: one row per tool (`name, repo, tag, commit, licence, source, env_lock`), for ComfyUI and kohya sd-scripts. `lock/addons.yaml`: `name, repo, commit, submodules` (path and commit), `licence, source, reviewed` (date), `review` (what was found for network calls, subprocesses, `eval`/`exec` and downloads at import time). `lock/models.yaml`: `file` (path from the data root), `sha256, kind` (`base`, `style-lora` or `character-lora`), `licence, source`. `lock/env-comfyui.txt` and `lock/env-kohya.txt` hold one `name==version  # licence: <licence>` per line. `wcp`'s own pins sit in `pyproject.toml` in the same form. | WI-001, WI-002, WI-003, WI-006, WI-012 |
| Create-only writes | The rules in [Run folders, versions and safe re-runs](#run-folders-versions-and-safe-re-runs), through `wcp/store.py` only. `write_new(path, data)` writes `<path>.partial`, then renames it, and refuses a path that exists. `new_dir(path)` builds `<path>.partial/` and `finish_dir(path)` renames it. `seal(path)` makes a folder and its files read-only. `next_number(folder, pattern)` returns the next free number. `sha256(path)` hashes a file. | WI-004 onward |
| Settings file | `<output-id>.json` beside each image, with the fields from [Run folders, versions and safe re-runs](#run-folders-versions-and-safe-re-runs): `output_id, run_id, scene_id, scene_text, prompt, negative_prompt, seed, width, height, sampler, scheduler, steps, cfg, workflow_file, workflow_sha256, repo_commit, comfyui_commit, addon_commits, models` (a list of `file` and `sha256`), `style_version, character` (slug and LoRA file, or null), `ai_assisted: true, created`. Enlarge settings add `source_output_id` and `passes` (target size, denoise, tile size, steps and seed for each pass). Checked by `validate_settings()` in `wcp/settings.py`. | WI-004, WI-008, WI-009, WI-010, WI-012, WI-013 |
| Run log | `runlog.jsonl` holds one JSON object per line and is appended only by `append_event()` in `wcp/runlog.py`. Fields: `ts` (ISO 8601 with offset), `event` (`made`, `picked`, `enlarged`, `approved` or `exported`), `id`, `run_id`, `path` (from the data root), `sha256`, `ai_assisted: true`. `approved` adds `version, minutes, layered_sha256`. `exported` adds `size`. A version folder with an `approved` line is sealed. | WI-004, WI-007, WI-008, WI-009, WI-010, WI-011, WI-012, WI-013, WI-015 |
| Run report | Written by `wcp/report.py` in a `finally` block ([Run report and stop switch](#run-report-and-stop-switch)). Locations: generate writes `runs/<run-id>/report.md`, enlarge writes `runs/<run-id>/enlarge-<nn>-report.md`, finish writes `finals/<final-id>/v<nnn>/finish-<nn>-report.md` (one per attempt, so a failed attempt's report is kept), a style check writes `style-check-<k>/report.md`, a character check writes `characters/<slug>/check-<k>/report.md`, a remake writes `runs/remake-<YYYYMMDD-HHMM>-<n>/report.md`. Content: the command, start, end, status (`complete`, `complete with failures`, `stopped` or `crashed`), one row per expected file (path and a result of `ok`, `missing`, `undecodable`, `wrong size`, `blank` or `job failed`), and totals. Blank means the luminance standard deviation is below `blank_floor` (A-044). The exit code is non-zero unless every row is `ok`. A failed job is reported and the run goes on to the next job, with no retry (A-045). | WI-004, WI-008, WI-009, WI-010, WI-011, WI-012, WI-013 |
| Stop switch | Ctrl-C, or `wcp stop`, which creates `<data root>/STOP`. Checked between jobs, as in [Run report and stop switch](#run-report-and-stop-switch). The run that stops deletes `STOP`. A run that starts while `STOP` exists refuses to start and says why. WI-004 builds the handling; the `wcp stop` subcommand is added by WI-008, so before it only Ctrl-C exists. | WI-004, WI-007 (Ctrl-C), WI-008, WI-010, WI-012, WI-013 |
| Backup log | `backup-log.csv`, one line per `wcp backup` run, columns `date` (ISO 8601 with offset, compared with run-log `ts`), `mount, trial, files, bytes, dated_copies, unexpected_changes, failures, status` (`complete`, `stopped` or `failed`). The line is appended in the data root and in `<mount>/watercolor-backup/backup-log.csv`, the drive's own log, kept by the prefix rule (A-048). A **clean backup** is a line with `trial: false`, `failures: 0` and status `complete` (A-066). The drive copy of a data-root file sits at the same relative path under `<mount>/watercolor-backup/`. `is_trial(path)` in `wcp/backup.py` applies the trial rule of [Data stored, backup and retention](#data-stored-backup-and-retention) (A-063); prune uses it, so a trial target is never taken for the drive. | WI-007, WI-013 |
| Forced faults (tests only) | Environment variable `WCP_FAULTS`, ignored unless set. It holds a comma-separated list of `delete:<n>`, `blank:<n>` and `truncate:<n>`, each applied to the n-th file of the run just before the report checks. Used for the forced-failure run that DONE-5 requires. | WI-004, WI-008, WI-010, WI-011, WI-012, WI-013 |
| ComfyUI calls | Only through `wcp/comfy.py`, always to `127.0.0.1:8188` (D-05): `queue(workflow)` calls `POST /prompt`, `wait(prompt_id)` calls `GET /history/{id}`, `interrupt()` calls `POST /interrupt` and `clear_queue()` calls `POST /queue`. The inputs `wcp` fills sit on nodes whose `_meta.title` is one of `wcp:checkpoint`, `wcp:style-lora`, `wcp:character-lora`, `wcp:positive`, `wcp:negative`, `wcp:seed`, `wcp:size`, `wcp:image` and `wcp:save`. `wcp` fails when a title it needs is missing. | WI-001, WI-002, WI-003, WI-008, WI-009, WI-010, WI-012, WI-013 |
| Candidate size | 832×1248 for portrait and 1248×832 for landscape, an exact 2:3 like the master (A-040). | WI-001, WI-002, WI-008, WI-009, WI-010, WI-012, WI-013 |
| Scans, captions, reference list | `scans/manifest.csv`: `scan_id` (`scan-001` and so on), `file, sha256, width, height`. `reference/reference-list.csv`: `scan_id, sha256` (10 rows). `captions.csv`: `scan_id, caption`, written by the owner (A-030); `wcp` puts `style_trigger` first. `training/<n>/training-list.csv`: `scan_id, sha256, caption`. | WI-005, WI-006, WI-009, WI-012 |
| Style version folder | `style-models/wc-style-v<n>/` holds `wc-style-v<n>.safetensors`, `training-list.csv`, `settings.toml`, `dataset.toml`, `train.log`, `version.yaml` (dataset number, kohya commit, base-model hash, date), and one `style-check-<k>/` per style check. `<n>` is the attempt number S-01 counts. | WI-006, WI-007, WI-008, WI-009, WI-013 |
| Scene list | `scenes/<set>.yaml`, following the sketch in [Pipeline flow](#pipeline-flow): `set` (lowercase slug), `character` (optional), `style_model`, `candidates` (default 4, A-029), and `scenes` (each with a unique `id`, `text`, and `orientation` of `portrait` or `landscape`). Parsed and checked only by `wcp/scenes.py`. | WI-008, WI-012 |
| Character file | `characters/<slug>/character.yaml`, as in [Character consistency](#character-consistency): `name, owner_made, date, words, lora` (a file in that folder), `lora_weight`. Every command refuses a character whose file is missing or lacks `owner_made: true`. | WI-008, WI-010, WI-012 |
| Picks file | `runs/<run-id>/picks.yaml`, written by the owner: `picks:` maps a scene ID to an output ID, with at most one per scene. | WI-010, WI-013 |
| Final version folder | `finals/<final-id>/v<nnn>/` holds `raw-master.png` and `raw-master.json`, `work/` (the in-between pass images), and later `touched-master.png`, the layered file, `final.yaml`, `shopify/` and the `finish-<nn>-report.md` files. It is built as `v<nnn>.partial/`, renamed once the raw master is complete, and sealed by `wcp finish` (A-046). | WI-007, WI-010, WI-011, WI-013, WI-015 |
| No image viewing | Builders never open an image file. Checks print numbers and paths only ([PC safety](#pc-safety), DONE-13). | all items |

## Item order
<!-- Written by the planner: in dependency order; the first items test the riskiest assumption. -->
| # | Item | Size | Hours | Depends on | Risky because |
|---|---|---|---|---|---|
| 1 | [WI-001 Install pinned ComfyUI and SDXL on this PC](items/WI-001-install-comfyui-sdxl.md) | S | 3 | plan | First check of A-027 (the card is visible in WSL2). Installs outside code on the PC that holds the shop login (K-11). |
| 2 | [WI-002 Prove training and master enlarging fit in 12 GB](items/WI-002-prove-memory-fit.md) | M | 5 | WI-001 | Tests A-038, the riskiest assumption. If it fails, K-04 goes back to the owner before any more work. |
| 3 | [WI-003 Add the local launcher and the safety check](items/WI-003-wcp-launcher-doctor.md) | M | 5 | WI-001, WI-002 | Every later item must pass `wcp doctor` (DONE-12). |
| 4 | [WI-004 Build safe writes, run log, settings files and run report](items/WI-004-safe-writes-log-report.md) | M | 5 | WI-003 | Every command depends on it for no overwrite (Q-03) and visible failures (Q-06). |
| 5 | [WI-005 Prepare the training set from the owner's scans](items/WI-005-prepare-training-set.md) | S | 3 | WI-004 | The only path from the scans into training (Q-02, Q-05). |
| 6 | [WI-006 Train a numbered style model](items/WI-006-train-style-model.md) | M | 4 | WI-002, WI-005 | The first real attempt that S-01 counts. |
| 7 | [WI-007 Back up the data to the external drive](items/WI-007-back-up-data.md) | M | 4 | WI-004, WI-006 | The scans are the only copies (Q-07); the first real backup runs right after the first training. Needs a drive (A-035, owner: "I don't know"): with none mounted, the build stops and the owner is asked. |
| 8 | [WI-008 Generate a set of candidates unattended](items/WI-008-generate-set.md) | M | 6 | WI-004, WI-006 | The first unattended run (R-005, Q-06). |
| 9 | [WI-009 Run the blind style check](items/WI-009-style-check.md) | M | 4 | WI-008 | The only test of the owner's stop rule S-01 (O-035, A-069): the first score comes about 2027-01-05, before any pick is enlarged. Needs the owner's 10 test scenes (A-043). |
| 10 | [WI-010 Enlarge picks to print masters](items/WI-010-enlarge-masters.md) | M | 5 | WI-002, WI-008, WI-009 | K-08 (invented textures). Re-checks memory with the LoRAs loaded. |
| 11 | [WI-011 Finish a final and export its print files](items/WI-011-finish-and-export.md) (digital-product) | M | 6 | WI-004, WI-010 | Makes the first sellable files (Q-08, Q-09, DONE-10); every finish prints "Not for sale yet" (O-019). Completes the working pipeline (A-061). |
| 12 | [WI-015 Write the listing check for AI-assisted listings](items/WI-015-listing-check.md) (digital-product) | S | 2 | WI-011 | Legal guard straight after the first sellable files (O-019, A-068). A-020 is unverified (owner: "I don't know"), so every check stays unsigned and nothing is listed. |
| 13 | [WI-016 Close the working pipeline: network check and version bump](items/WI-016-close-working-pipeline.md) | S | 1 | WI-007, WI-009, WI-015 | Last item: final search that nothing leaves the PC (R-007), version `0.2.0` (A-067, A-069). |

Items 1–11 are the working pipeline the Solution names (stages 1, 2 and 4–8, run folders, run report, PC safety, backup) plus the style check, stage 3 (O-035), in dependency order with the PC check and the memory fit first. Every item from WI-003 to WI-011 edits `wcp/cli.py`, so they run one after another. [WI-014](items/WI-014-listing-check-version.md) is replaced by WI-015 and WI-016 (O-019).

Owner's own tasks in this version (A-065, A-069):

| Owner task | When | Hours | Source |
|---|---|---|---|
| Copy the 42 scans into `scans/` and confirm the folder | before WI-005 `init` | 0.5 | A-041 |
| Write the 32 captions | WI-005, after `split` | 2 | A-030 |
| Plug in the drive for the backups | WI-007 AC-5, and after the finished piece | 0.5 | A-035 |
| Write the 10 test scenes (0.5 h), then mark the 20-image blind review (1 h) | WI-009 AC-1 and AC-5 | 1.5 | A-043, G-02, S-01 |
| Fill `picks.yaml` (0.5 h), then mark 10 masters at 100 % zoom (1 h) | WI-010 AC-1 and AC-5 | 1.5 | stage 5, G-04 |
| Touch up one piece and note the minutes | WI-011 AC-5 | 1.5 | A-009, Q-14 |
| **Total** | | **7.5** | |

**Total:** 53 h of items plus 7.5 h of owner tasks = **60.5 h, against about 36 h of owner time by 2026-12-26** (6 h a week for 6 weeks from 2026-11-16, C-05 and C-07): **about 24.5 h over.** The working pipeline stays whole (O-034): every item is a stage, the style check, the backup, the safety check or the listing guard. **By 2026-12-26**, items 1–7 are done (29 h plus 3 h of owner tasks: scans, captions, first backup): a checked PC, a trained style model and its backup on the drive. Items 8–13 (24 h plus 4.5 h of owner tasks) follow at 6 h a week: the first style score about 2027-01-05, and **the full working pipeline about 2027-01-26**, the date C-07 is to record (O-034). That leaves about four weeks of further style attempts before S-01 is checked on 2027-01-31 (A-022).

## Coverage
<!-- One row per requirement in the brief: the items that deliver it, or "not now — reason" only when the brief already says so. -->
| Requirement | Items |
|---|---|
| R-001 train style model | WI-002, WI-005, WI-006, WI-009 (score per attempt) |
| R-002 generate in style | WI-001, WI-008, WI-009 (blind style check) |
| R-003 consistent character | WI-008 (owner-made check, loads an existing character LoRA). Not in this version: training and checking a character, WI-012. The must requirement is not delivered by the working pipeline; the brief's Not now needs a line (CR-001) |
| R-004 enlarge to print sizes | WI-002, WI-010, WI-011 (size exports) |
| R-005 unattended set | WI-008 |
| R-006 settings saved | WI-004, WI-008, WI-010. Not in this version: remake from settings, WI-013 |
| R-007 nothing leaves the PC | WI-003 (only 127.0.0.1 in code), WI-008, WI-016 (final code search) |
| R-008 run report | WI-004, WI-008, WI-010, WI-011 |
| Q-01 licences | WI-001, WI-002, WI-003 |
| Q-02 training and character rights | WI-005, WI-006, WI-008. Not in this version: character training set, WI-012 |
| Q-03 no overwrite | WI-004, WI-005, WI-006, WI-007 (drive copies), WI-008, WI-009, WI-010, WI-011 |
| Q-04 repeatable | WI-001, WI-002, WI-003 (pins). Not in this version: the remake check, WI-013 |
| Q-05 reference set apart | WI-005, WI-009 (refuses a reference hash). Not in this version: the character check, WI-012 |
| Q-06 failures visible | WI-004, WI-008, WI-010, WI-011 |
| Q-07 traceable, backed up | WI-007. Not in this version: trace and prune safety, WI-013 |
| Q-08 sizes | WI-010 (size list), WI-011 |
| Q-09 file limits | WI-011 |
| Q-10 AI flag | WI-004, WI-008, WI-011 (no text in sold files), WI-015 (disclosure decision) |
| Q-11 tokens | WI-003 |
| Q-12 listing check | WI-011 (no embedded text, "Not for sale yet" line), WI-015 |
| Q-13 PC safety | WI-001, WI-002, WI-003 |
| Q-14 hand-finishing record | WI-011. Not in this version: the trace, WI-013 |
| G-02 style goal, S-01 stop rule | WI-009 (score against 7 of 10 and the S-01 status per attempt, A-047) |

## Not in this version
<!-- optional -->
<!-- Items cut to fit the time available, with the hours each saves. -->
Cut to the parts the Solution places after the working pipeline (CR-001); together they save 11 h of items and about 0.5 h of owner marking, plus the character sheet and views. Their design and item files are kept; they come back through `/lab:change`, in this order, and the last of them bumps the version to `1.0.0` (A-067, A-069).

| Item | Size | Hours it saves | Serves | Why it waits |
|---|---|---|---|---|
| [WI-012 Train and check a character model](items/WI-012-train-check-character.md) | M | 5, plus the owner's sheet and views (A-031) and about 0.5 h of marking | **R-003 (must)**, G-03, Q-02, Q-05 | Character models come after the working pipeline. Reuses WI-009's scoring, built in this version. |
| [WI-013 Remake outputs and prune a finished set](items/WI-013-remake-and-prune.md) | M | 6 | Q-04 (remake check), R-006, Q-07 (trace, prune safety), Q-14 (trace) | Remake and prune come after the working pipeline. Prune needs a clean backup on a real drive (WI-007). The owner said "ok" to building it with its rollback plan. |
