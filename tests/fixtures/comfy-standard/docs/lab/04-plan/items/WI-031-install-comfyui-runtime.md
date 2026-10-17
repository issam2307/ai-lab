---
id: WI-031
type: work-item
status: draft
version: 0.2
depends_on: [design, ADR-0002, quality]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-01
traces: [NFR-016, NFR-007]
kind: new
execution: todo
risk_flags: [wide-footprint]
files: [pipeline/config/launch-comfyui.bat, pipeline/config/extra_model_paths.yaml, pipeline/config/local.toml, pipeline/RUNBOOK.md]
size: M
---

# WI-031: Install the pinned ComfyUI portable runtime

## Goal
A new ComfyUI portable install at `C:\wclab\ComfyUI_portable` starts from one fixed launch file, listens on 127.0.0.1 only, reads models from `<DATA>/models`, logs its console under `<DATA>/logs/comfyui/`, the old install is retired, and the build-hour log has started.

## Context
- [quality § DoR](../quality.md#definition-of-ready) — R1: no build hour before the C-02 Shopify export is downloaded outside `<DATA>` and the repo.
- [ADR-0002 § Decision](../../decisions/ADR-0002-comfyui-runtime.md#decision) — the `.7z`, extract path, launch args (no `--listen`, no `--enable-manager`), old install renamed `…_retired`.
- [design § operability](../../03-design/design.md#operability) — setup steps 1–4 and "Old ComfyUI install".
- [design § storage layout](../../03-design/design.md#storage-layout) — `<DATA>` folders; `env/` holds the `.7z`, driver installer, Git for Windows installer.
- [design § models and assets](../../03-design/design.md#models-and-assets) — release ≥ v0.3.76 + `.7z` SHA-256.
- [backlog § planner conventions](../backlog.md#planner-conventions) — `time.csv` kinds and the KC-03 rule (Q-062).
- Planner decisions:
  - **Data root:** `C:\wclab\data`, written literally in `local.toml` (`data_root`), the launch file and `extra_model_paths.yaml` (a `.bat` and YAML cannot read TOML). `wclab doctor` checks the three agree (WI-033). Moving it = edit all three + the update procedure.
  - **`local.toml` keys:** `data_root`, `comfyui_dir = 'C:\wclab\ComfyUI_portable'`, `sdscripts_dir = 'C:\wclab\sd-scripts'`, `comfyui_url = "http://127.0.0.1:8188"`, `style_lora = "style-v1"`, `char_lora = ""`.
  - **Model folders:** `<DATA>/models/checkpoints`, `loras`, `upscale_models` (the YAML keys of the same names).
  - **Console log:** the launch file gets the date from `powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd"` (locale-proof) and appends stdout + stderr to `<DATA>/logs/comfyui/YYYY-MM-DD.log`, named for the launch day. Python runs with `-u`. The console is logged only, not shown; the RUNBOOK gives `powershell Get-Content -Wait -Tail 20 <log>` to watch it.
  - **Shipped node list:** right after extraction, before the first launch, `dir /s /b /a-d …\ComfyUI\custom_nodes` is saved to `<DATA>/env/<tag>-custom_nodes.txt` (WI-033's baseline).
  - **Extraction tool:** the one the RUNBOOK names; if it is not built into Windows 11, its installer goes into `<DATA>/env` too (offline rebuild, NFR-020).
  - **RUNBOOK sections:** "Setup", "Data root", "Launch ComfyUI", "License register" (owner steps: download, `certutil`, licence text into `pipeline/registry/licenses/`, add the row, run `wclab register` — columns in WI-032), "Time log".

## Acceptance criteria
### AC-1: Localhost only, Manager off
- Given ComfyUI started with `pipeline\config\launch-comfyui.bat`
- When the listening sockets are listed and a phone on the LAN opens `http://<PC-IP>:8188`
- Then port 8188 listens on 127.0.0.1 only, the phone gets no page, and the launch file has neither `--listen` nor `--enable-manager`
- Verify: `netstat -ano | findstr :8188`; phone screenshot; `findstr /i "listen enable-manager" pipeline\config\launch-comfyui.bat` finds nothing (D18, NFR-016)

### AC-2: Pinned release, installers archived and matching
- Given the release `.7z` downloaded from the ComfyUI releases page
- When it is hashed, extracted and the shipped node list is saved
- Then the tag is ≥ v0.3.76; the `certutil` SHA-256 equals the one written in RUNBOOK "Setup"; `<DATA>/env` holds the `.7z`, `<tag>-custom_nodes.txt`, the Git for Windows installer and the NVIDIA driver installer whose version equals the one `nvidia-smi` reports
- Verify: `certutil -hashfile <DATA>\env\ComfyUI_windows_portable_nvidia.7z SHA256` vs the RUNBOOK line; `nvidia-smi --query-gpu=driver_version --format=csv,noheader` vs the installer's version; `dir <DATA>\env`

### AC-3: Data root wiring
- Given `local.toml`, `extra_model_paths.yaml` and the launch file
- When ComfyUI starts
- Then today's log exists under `<DATA>/logs/comfyui/`, shows the three `<DATA>/models` folders, and the launch file passes `--output-directory C:\wclab\data\comfy-out --input-directory C:\wclab\data\comfy-in`
- Verify: `type <DATA>\logs\comfyui\<date>.log`; `type pipeline\config\launch-comfyui.bat`

### AC-4: Old install retired, driver updates blocked
- Given the old portable folder (Q-033) and the Windows edition from `winver`
- When setup steps 1–3 are done
- Then the old folder is renamed `…_retired` and not launched, the edition is in the RUNBOOK, and the Pro policy or the Home registry value is set
- Verify: `dir` of the parent folder; Pro: policy screenshot; Home: `reg query HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate /v ExcludeWUDriversInQualityUpdate` returns `0x1`

### AC-5: Build-hour log started
- Given `<DATA>/logs/`
- When the owner logs this item's time
- Then `time.csv` exists with header `date,item,minutes,kind` and a first row for `WI-031` with kind `build`
- Verify: `type <DATA>\logs\time.csv` (KC-03, Q-062)

## Files / components
- `pipeline/config/launch-comfyui.bat`, `pipeline/config/extra_model_paths.yaml`, `pipeline/config/local.toml` — as above
- `pipeline/RUNBOOK.md` — new, the five sections above

## Behavior
<!-- optional -->

## Run specification
Entry point `pipeline\config\launch-comfyui.bat`. Pinned: ComfyUI release tag (≥ v0.3.76) + `.7z` SHA-256; the installed NVIDIA driver. No generation. Pass = AC-1…AC-5.

## Out of scope
- Model downloads and register rows (WI-032); `env.lock.json` and `wclab doctor` (WI-033). Deleting the retired folder (WI-041).

## Verification
1. Check DoR R1: the C-02 export exists outside `<DATA>` and the repo. Owner approval of this item is recorded at readiness (`wide-footprint`).
2. Run the AC-1…AC-5 commands in order.
3. `git diff --stat` shows no binary and no file > 5 MB; the D17 grep finds nothing.

## Rollback
About 10 minutes. Stop ComfyUI. Rename `…_retired` back. Delete `C:\wclab\ComfyUI_portable`. Pro: policy back to "Not configured". Home: `reg delete HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate /v ExcludeWUDriversInQualityUpdate`. Revert the commit.
