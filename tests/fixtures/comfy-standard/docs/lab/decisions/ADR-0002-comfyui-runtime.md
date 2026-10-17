---
id: ADR-0002
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr, risks]
last_updated: 2026-10-17
---

# ADR-0002: Clean pinned ComfyUI portable runtime, core nodes only

## Context
Pixel-identical re-generation (C-12, NFR-006, KC-07) needs a pinned runtime that changes only through a recorded update (NFR-007). The rebuild must take ≤ 4 h from backups (NFR-020). Custom nodes are the main code-supply risk (RISK-002, NFR-017), and ComfyUI must stay on localhost with no remote node install (NFR-016). The owner already has a Windows portable install, used casually with downloaded workflows (Q-033), so its custom nodes and versions are unknown. The owner follows copy-paste steps (Q-032), and the Windows edition is unknown (Q-034), so blocking driver updates through Windows Update cannot be relied on.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Inventory and pin the existing install | No new download; workflows the owner knows still work | Unknown nodes from downloaded workflows must each be reviewed (NFR-017) or removed; versions never recorded, so there is no clean baseline for KC-07 | Hours of review; no clean rebuild source |
| **B. New portable install from a release `.7z`, core nodes only, plus an env-lock drift guard** | Known baseline; the archived `.7z` *is* the rebuild source (NFR-020); no custom nodes in Stage 1; Manager stays disabled ([docs](https://docs.comfy.org/manager/install)) | One ~2 GB download; owner's old workflows that need custom nodes do not run there | €0; easy to reverse (it is a folder) |
| C. Manual git + venv install | Commit-level pinning via git | More steps than a copy-paste operator should own; Python install on the PC | €0; more rebuild steps |
| D. ComfyUI Desktop app | Simplest UI | Manager enabled by default ([docs](https://docs.comfy.org/manager/install)); app-managed updates conflict with NFR-007 | €0; pinning not under owner control |

## Decision
**B.** Download `ComfyUI_windows_portable_nvidia.7z` (CUDA 13.0, Python 3.13 — [docs](https://docs.comfy.org/installation/comfyui_portable_windows)) for the current stable release (≥ v0.3.76; v0.41.0 is the latest on [releases](https://github.com/comfyanonymous/ComfyUI/releases), 2026-10-17). Extract it to `C:\wclab\ComfyUI_portable`, point it at `<DATA>/models` through `extra_model_paths.yaml`, and launch it from a fixed launch file (`--output-directory <DATA>/comfy-out`, `--input-directory <DATA>/comfy-in`, no `--listen`, no `--enable-manager`; console output appended to `<DATA>/logs/comfyui/`, which `record` and `regen` scan for memory-fallback lines — [design#determinism-rules](../03-design/design.md#determinism-rules)). `env.lock.json` records: release tag and its commit, `.7z` SHA-256, `comfyui_version`, Python, PyTorch, CUDA, the SHA-256 of `pip freeze`, NVIDIA driver, GPU and launch arguments, plus a `training` section for the sd-scripts venv (ADR-0003). `wclab doctor` compares the live values with it at each session; any drift blocks commercial runs until the update procedure has run ([design#operability](../03-design/design.md#operability)). Driver updates are also blocked through Windows Update (Pro: Group Policy; Home: registry value), but the doctor check is the guard that works on both editions.

**The existing install is retired:** rename the folder to `…_retired` and stop running it; delete it after the new install produces its first A3. Its unreviewed nodes would otherwise run with the owner's privileges on the same PC as the GitHub credentials and scans (RISK-002).

Owner decision Q-037, 2026-10-17: "Retire it (Recommended)."

## Consequences
- NFR-016's Manager version bound is satisfied by not enabling the Manager. If it is ever enabled, it must be ≥ v3.38 and the work goes through NFR-017.
- Stage 1 must be built from core nodes ([design#pipeline-graph](../03-design/design.md#pipeline-graph)). Any later node needs a register entry and a pinned commit.
- Rollback = swap in the `ComfyUI_portable_prev` folder kept by the update procedure (RISK-003).
- Unregistered model files or custom nodes block the session through `doctor` (R-009, [design#operability](../03-design/design.md#operability)).
- The `.7z` and the driver installer go to the USB backup with `<DATA>/env`; the env lock lives in the repo and reaches the drive in the weekly `git bundle` written by `wclab backup` (NFR-015, NFR-020).
