---
id: WI-032
type: work-item
status: draft
version: 0.2
depends_on: [WI-031, design, ADR-0001, ADR-0004, ADR-0005]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-01
traces: [R-009, NFR-001, NFR-017]
kind: new
execution: todo
risk_flags: []
files: [pipeline/registry/, pipeline/tools/wclab.bat, pipeline/tools/wclab/cli.py, pipeline/tools/tests/test_cli.py]
size: S
---

# WI-032: Create the license register and the wclab skeleton

## Goal
SDXL and Real-ESRGAN are downloaded and hashed. They and ComfyUI core have checked rows in the license register. `wclab` runs package-style with ComfyUI's embedded Python, returns its exit code, and validates the register.

## Context
- [design § models and assets](../../03-design/design.md#models-and-assets) — the three components, sources, licences, what to snapshot.
- [ADR-0001 § Consequences](../../decisions/ADR-0001-base-model.md#consequences) — SDXL row: quoted output clause, Attachment A noted.
- [ADR-0004 § Consequences](../../decisions/ADR-0004-a3-upscale-export.md#consequences) — Real-ESRGAN: quote the repo BSD-3-Clause licence.
- [nfr § requirements](../../02-definition/nfr.md#requirements) — NFR-001 fields; NFR-017 fields for code (repo, maintainer, last-commit date, pinned commit, > 12 months needs an owner OK).
- [ADR-0005 § Decision](../../decisions/ADR-0005-run-records-storage.md#decision) — stdlib + Pillow CLI on ComfyUI's embedded Python.
- [design § operability](../../03-design/design.md#operability) — every failure ends with one `Recovery:` line to a `pipeline/RUNBOOK.md` anchor (Q-032).
- [WI-031](WI-031-install-comfyui-runtime.md) — RUNBOOK sections "Data root" and "License register" (the anchors used here); model folders under `<DATA>/models`.
- [backlog § assumptions](../backlog.md#assumptions-added-in-planning) — A-022 (`-I` keeps the script folder off `sys.path`).
- Planner decisions:
  - **Invocation (package-style):** `wclab.bat` runs `C:\wclab\ComfyUI_portable\python_embeded\python.exe -I "%~dp0wclab\cli.py" %*`, then `exit /b %ERRORLEVEL%` on its own line. `cli.py` puts only `pipeline/tools` on `sys.path` and imports commands as `wclab.<module>` (namespace package, no `__init__.py`), so `wclab/queue.py` and `wclab/secrets.py` never shadow the stdlib `queue` / `secrets`. Other `.bat` files call it with `call`.
  - **Command table** in `cli.py`, `command → module:function`: doctor→`doctor`; queue, finalize→`queue`; record→`record`; curate→`curate`; export→`export`; regen→`regen`; manifest→`manifest`; blind, verdict→`blind`; listing-check, delivery-check→`checks`; shoplog→`shoplog`; scan-secrets→`secrets`; backup, retention→`backup`. A missing module or function prints "not built yet" and exits 2.
  - **Built-ins:** `register` and `test [module]` (unittest discovery with start and top-level dir `pipeline/tools/tests`; fixtures built at run time, never committed). Neither needs `local.toml`.
  - **Register columns:** `id,name,kind(weights|code|service),file,source_url,sha256_or_commit,version,license,snapshot,output_clause,maintainer,last_commit_date,owner_ok,added`. `id` is a slug (`sdxl-base-1.0`). Dates `YYYY-MM-DD`; `snapshot` = `licenses/<id>.txt`. Required: all rows `id,name,kind,source_url,license,snapshot,added`; weights + `file`, 64-hex `sha256_or_commit`, `output_clause`; code + `sha256_or_commit` (commit), `maintainer`, `last_commit_date`, and `owner_ok` when `last_commit_date` is > 12 months before `added`. ComfyUI core row: `file` = the `.7z` name, `sha256_or_commit` = the release commit, `version` = the tag. SDXL's `output_clause` quotes the clause and ends "Attachment A use restrictions apply".

## Acceptance criteria
### AC-1: Register rows are complete
- Given `sd_xl_base_1.0.safetensors` in `<DATA>/models/checkpoints`, `RealESRGAN_x4plus.pth` in `<DATA>/models/upscale_models`, and ComfyUI core installed (WI-031)
- When the owner fills the three rows and snapshots following RUNBOOK "License register"
- Then each SHA-256 or commit matches, each snapshot exists, SDXL quotes the output clause, Real-ESRGAN quotes the repo licence
- Verify: `certutil -hashfile <file> SHA256` equals the row; `pipeline\tools\wclab.bat register` exits 0 and lists 3 rows (D8)

### AC-2: Register validation refuses bad rows
- Given fixture registers
- When `register` validates them
- Then it refuses: a weights row without `output_clause`; a missing snapshot; a malformed SHA-256; a code row missing an NFR-017 field; a code row > 12 months old without `owner_ok`. Each ends with `Recovery: pipeline/RUNBOOK.md#license-register`
- Verify: `pipeline\tools\wclab.bat test test_cli`

### AC-3: Config, exit codes, imports, anchors
- Given `local.toml` missing or without `data_root`
- When any command except `register` and `test` runs
- Then it exits non-zero with `Recovery: pipeline/RUNBOOK.md#data-root`, and `wclab.bat` returns that code; tests also check that `queue` and `secrets` imported inside `wclab` resolve to the stdlib, and that every `RUNBOOK.md#<anchor>` in `pipeline/tools/wclab/*.py` matches a heading slug in `pipeline/RUNBOOK.md`
- Verify: `pipeline\tools\wclab.bat test test_cli`; then `pipeline\tools\wclab.bat doctor` with `local.toml` renamed, and `echo %ERRORLEVEL%` on the next line prints a non-zero value (D9)

## Files / components
- `pipeline/registry/` — `components.csv` (3 rows) + `licenses/*.txt`
- `pipeline/tools/wclab.bat` — the launcher above
- `pipeline/tools/wclab/cli.py` — command table, config loading, register reader, `Recovery:` helper, `register`, `test`
- `pipeline/tools/tests/test_cli.py` — AC-2, AC-3

## Behavior
<!-- optional -->

## Run specification
Entry point `pipeline\tools\wclab.bat`. Embedded Python of the WI-031 install. Inputs: the two model files and their source pages. No GPU. Pass = all tests pass and the register validates.

## Out of scope
- sd-scripts row (WI-061), trained LoRAs (WI-036), RunPod terms (WI-055). Blocking unregistered files (`doctor`, WI-033).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass.
2. `pipeline\tools\wclab.bat register` — exit 0, 3 rows.
3. `git diff --stat` shows no weight or file > 5 MB (snapshots are text). The D17 grep finds nothing.

## Rollback
<!-- optional -->
