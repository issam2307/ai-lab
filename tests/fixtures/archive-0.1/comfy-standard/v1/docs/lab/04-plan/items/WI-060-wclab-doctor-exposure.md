---
id: WI-060
type: work-item
status: draft
version: 0.1
depends_on: [WI-033, design, ADR-0002]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-01
traces: [NFR-016]
kind: modify
execution: todo
risk_flags: []
files: [pipeline/tools/wclab/doctor.py, pipeline/tools/tests/test_doctor.py]
size: S
---

# WI-060: Add the exposure checks to wclab doctor

## Goal
`wclab doctor` also blocks the session when ComfyUI could be reached from the LAN, when the Manager is enabled, when something else holds port 8188, or when the core version is below v0.3.76. When ComfyUI is not running, it says so and passes (training nights).

## Context
- [design § security](../../03-design/design.md#security) — `--listen` must never appear; `doctor` checks the command line and the listening socket; Manager stays disabled.
- [design § operability](../../03-design/design.md#operability) — `doctor` flags any listener on 8188 whose process path is not `C:\wclab\ComfyUI_portable`.
- [nfr § requirements](../../02-definition/nfr.md#requirements) — NFR-016: 127.0.0.1 only; core ≥ v0.3.76.
- [WI-033](WI-033-wclab-doctor-env-lock.md) — current `doctor` and the lock's `launch_args`.
- [backlog § assumptions](../backlog.md#assumptions-added-in-planning) — A-020 (`Get-NetTCPConnection`, `Get-CimInstance Win32_Process`).
- Planner decisions:
  - Listener: `powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8188 -State Listen"` → `LocalAddress`, `OwningProcess`; process: `Get-CimInstance Win32_Process -Filter "ProcessId=<pid>"` → `ExecutablePath`, `CommandLine`.
  - No listener → prints `ComfyUI: not running` and these checks pass; the WI-033 checks still run.
  - Every refusal prints `Recovery: pipeline/RUNBOOK.md#launch-comfyui` (WI-031 section); no RUNBOOK change.
  - Scheduled after the first master (KC-03 path, backlog); until then NFR-016 rests on WI-031 AC-1.

## Acceptance criteria
### AC-1: Exposure refusals
- Given in turn: a launch file with `--listen` or `--enable-manager`; a listener on `0.0.0.0:8188`; a listener whose `ExecutablePath` is outside `C:\wclab\ComfyUI_portable`; a process `CommandLine` whose args differ from the lock's `launch_args`; `comfyui_version` below 0.3.76
- When `doctor` runs
- Then each case exits non-zero, names the problem and prints the `Recovery:` line
- Verify: `pipeline\tools\wclab.bat test test_doctor` (D18)

### AC-2: Not running passes
- Given no listener on 8188 and a clean lock
- When `doctor` runs
- Then it prints `ComfyUI: not running` and exits 0
- Verify: `pipeline\tools\wclab.bat test test_doctor`

### AC-3: Real check on the PC
- Given ComfyUI started from the launch file
- When `doctor` runs, and again after ComfyUI is stopped
- Then the first prints `127.0.0.1:8188`, the executable path and the tag and exits 0; the second prints `ComfyUI: not running` and exits 0
- Verify: `pipeline\tools\wclab.bat doctor`, then `echo %ERRORLEVEL%` on the next line, both times (NFR-016)

### AC-4: Earlier checks unchanged
- Given the WI-033 tests
- When the full suite runs
- Then they pass unchanged
- Verify: `pipeline\tools\wclab.bat test` (regression)

## Files / components
- `pipeline/tools/wclab/doctor.py` — listener, process and version checks
- `pipeline/tools/tests/test_doctor.py` — AC-1, AC-2 with fakes for the two PowerShell calls

## Behavior
- Current: `doctor` checks drift, model files and custom nodes; it never looks at the socket or the running process.
- Expected: it also runs the exposure checks above, or reports "not running".
- Unchanged: every WI-033 check, its exit codes and its `Recovery:` lines (AC-4).

## Run specification
Entry point `pipeline\tools\wclab.bat doctor`. Embedded Python, stdlib; calls PowerShell. No GPU. Pass = all tests pass and AC-3 on the PC.

## Out of scope
- The LAN phone check (done in WI-031 AC-1). Enabling the Manager (never in Stage 1).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass.
2. AC-3 on the PC.
3. D17 grep and `git diff --stat` are clean.

## Rollback
<!-- optional -->
