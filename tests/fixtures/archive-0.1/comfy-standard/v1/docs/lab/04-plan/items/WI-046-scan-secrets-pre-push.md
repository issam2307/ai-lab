---
id: WI-046
type: work-item
status: draft
version: 0.2
depends_on: [WI-032, design, ADR-0005]
last_updated: 2026-10-17
profile: processing-pipeline
epic: EP-04
traces: [NFR-023]
kind: new
execution: todo
risk_flags: [external-party]
files: [pipeline/tools/wclab/secrets.py, pipeline/tools/tests/test_secrets.py, pipeline/hooks/pre-push, pipeline/RUNBOOK.md]
size: S
---

# WI-046: Build wclab scan-secrets and the pre-push hook

## Goal
`wclab scan-secrets` finds token-shaped strings in run records, manifests, workflows and logs. A `pre-push` hook keeps binaries, files > 5 MB and token hits off the private GitHub remote, which now holds the repo.

## Context
- [design § security](../../03-design/design.md#security) — patterns `hf_`, `ghp_`, `github_pat_`, `-----BEGIN`, `key=`/`token=`; scanned before each backup and push; repo hygiene (image, weight, archive extensions; > 5 MB; token hits).
- [design § integrations](../../03-design/design.md#integrations) — private GitHub repo over HTTPS with Git Credential Manager; 100 MiB limit.
- [nfr § requirements](../../02-definition/nfr.md#requirements) — NFR-023: credentials only in the Windows credential store or environment.
- [WI-032](WI-032-license-register-wclab-skeleton.md) — package-style invocation (`wclab/secrets.py` does not shadow stdlib `secrets`).
- [quality § DoD](../quality.md#definition-of-done) — D17.
- Planner decisions:
  - **Match rules (token-shaped, so docs that name the prefixes do not match):** `hf_[A-Za-z0-9]{20,}`; `ghp_[A-Za-z0-9]{20,}`; `github_pat_[A-Za-z0-9_]{20,}`; `-----BEGIN [A-Z0-9 ]+-----`; `(?i)\b(key|token)=[A-Za-z0-9_\-]{16,}`. No skip list: test tokens are assembled at run time, so no file holds a token-shaped string.
  - **`--data`:** under `<DATA>`, files with `.json .csv .txt .log .toml .md .yaml .yml .bat`, skipping `env/`, `scans/`, `cache/`, `comfy-out/`, `comfy-in/` and `models/` except `*.manifest.json`. **`--repo`:** `git ls-files` with the same extensions plus files without one. **`--push <range>`:** files changed in the commits being pushed.
  - **Output:** `file:line` and the match with all but its first 4 characters masked; exit non-zero on any hit.
  - **Hook** (`git config core.hooksPath pipeline/hooks`): for each pushed ref, commits from `git rev-list <local sha> --not --remotes` (a new branch or empty remote = all its unpushed history). Refuses extensions `.png .jpg .jpeg .webp .tif .tiff .bmp .gif .psd .safetensors .ckpt .pt .pth .bin .onnx .gguf .7z .zip .rar .tar .gz .tgz .xz .exe .msi .whl`, any file > 5 MB, and any `scan-secrets --push` hit; calls `pipeline\tools\wclab.bat`.

## Acceptance criteria
### AC-1: Patterns found, prose ignored
- Given fixture records, manifests, workflows and logs each holding one run-time-built token of the five rules, and a fixture RUNBOOK naming `hf_`, `ghp_`, `key=` in prose
- When `scan-secrets --data` runs on the fixture root
- Then each token is reported masked as `file:line` with a non-zero exit; the prose file and a clean root exit 0
- Verify: `pipeline\tools\wclab.bat test test_secrets`

### AC-2: Real tree clean
- Given `<DATA>` and the repo on the PC (design, quality and this item included)
- When `scan-secrets --data --repo` runs
- Then the exit code is 0
- Verify: command output in the evidence (NFR-023)

### AC-3: Hook blocks bad pushes
- Given a throwaway clone with a local bare repo as remote and `core.hooksPath` set
- When commits with a `.png`, a 6 MB text file, and a token line are pushed one at a time, then a clean commit, then a new branch
- Then the first three are refused with the reason; the clean commit and the new branch go through
- Verify: the console output of the pushes (D17)

### AC-4: Private remote in use
- Given a private GitHub repository created by the owner and Git Credential Manager
- When the hook is enabled in the real repo and `git push` runs
- Then the push goes through the hook, and no credential is in `.git/config` or any repo file
- Verify: `git remote -v` (HTTPS URL without a token); `findstr /c:"ghp_" /c:"github_pat_" .git\config` finds nothing; `scan-secrets --repo` exit 0

## Files / components
- `pipeline/tools/wclab/secrets.py` — `scan-secrets`
- `pipeline/tools/tests/test_secrets.py` — AC-1
- `pipeline/hooks/pre-push` — extension, size and token gate
- `pipeline/RUNBOOK.md` — "Secrets scan", "Push to GitHub" (hooksPath, Git Credential Manager)

## Behavior
<!-- optional -->

## Run specification
`wclab scan-secrets`, `git push` (hook). Embedded Python, stdlib only. Metric: 0 hits on the real tree; 3 of 3 bad pushes refused.

## Out of scope
- The scan inside `backup` (WI-047). Any API key: none is created (design § security).

## Verification
1. `pipeline\tools\wclab.bat test` — all pass, the anchor test included (D9).
2. AC-2, AC-3, AC-4 on the PC, in order. 3. `git diff --stat` is clean.

## Rollback
About 5 minutes. `git config --unset core.hooksPath`; `git remote remove origin`. If wanted, delete the GitHub repository in its settings. The local repo stays the source of truth (design § integrations).
