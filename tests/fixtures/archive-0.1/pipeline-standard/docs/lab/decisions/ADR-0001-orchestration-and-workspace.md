---
id: ADR-0001
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0001: One `pod` command, file-based step state, data kept outside the repository

## Context
R-012 needs one command per episode, plus re-running a single output. R-013 needs batches. NFR-007 says a failed step must resume and must never touch approved files. NFR-006 needs a run record, with configs under version control, and a re-run from that record. NFR-012 needs a failure message that prints the resume command. The constraints: C-08 allows only installed tools, so nothing is pip-installed. Q-036 puts everything in WSL2 Ubuntu with Python 3.12. Q-037 keeps everything the owner tunes in text or config files. C-11 and NFR-011 keep unpublished transcripts on the PC. Engines (faster-whisper, llama-server, ComfyUI) may each live in their own environment, and where they are installed is only known at first run. Whether PyYAML, mutagen and Pillow are installed in the WSL Python is not known (design-audit-1 #7).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Small Python CLI `pod` on the standard library, using PyYAML, mutagen and Pillow only where `pod doctor` finds them installed, with built-in fallbacks otherwise (Q-051). Each engine is called through the executable or interpreter path listed in `config/tools.yaml`. Step state is kept as files: one done-manifest per step, outputs written to `tmp/` and then renamed into place. | Runs on Python 3.12 alone, so C-08 holds whatever is installed. Resume, `--only` and batches come from one mechanism. The owner never edits code. | We write the resume logic and three fallbacks ourselves. | Low. The manifests are plain JSON, so another runner could replace this later. |
| B. Makefile or `just` recipes | File-based dependencies come for free. | Hard for an owner with "a little" Python skill to read (Q-037). Batches and per-step VRAM checks are awkward. `just` may not be installed (C-08). | Low |
| C. Workflow engine (Snakemake, Prefect) | Lineage, retries | Not installed, and installing it is forbidden (C-08). Heavy for a 4-episode-a-month workload. | Excluded by C-08 |

Data location. Code, configs, ComfyUI workflows, style reference images, evaluation lists and registers live in this git repository, which has no remote (C-11). Audio, transcripts, covers and run records live in a separate data folder that git never tracks. Where that folder sits is a choice for the owner (Q-039):
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| D1. WSL home (`~/podcast-data`), opened from Windows through the `\\wsl.localhost\Ubuntu\…` shortcut | Fast file access from WSL. Out of reach of OneDrive and Windows indexers. | The owner opens files through a network-style path. Its free space is bounded by the Windows drive holding the WSL virtual disk, so preflight checks that drive too. | Trivial: one path in `config/paths.yaml` |
| D2. A Windows drive folder outside any OneDrive-synced folder (`/mnt/c/…`) | Easy to find in Explorer | Slower I/O from WSL. If the folder ends up inside OneDrive, unpublished transcripts get uploaded (C-11). | Trivial |

## Decision
**Option A**, because it is the only option that meets C-08 and Q-037 together. For the data folder, **D1** is recommended: it removes the OneDrive leak path entirely. The final choice is the owner's (Q-039).

Owner decision Q-039, 2026-10-17: Option A with data folder D1, WSL home `~/podcast-data` with an Explorer shortcut.

Owner decision Q-051, 2026-10-17: `pod doctor` checks PyYAML, mutagen and Pillow at first run; if one is missing, `pod` uses its built-in-Python fallback (TOML via `tomllib`, own ID3 CHAP/CTOC writer, PNG export from ComfyUI). C-08 is unchanged: nothing is downloaded or installed.

Library fallbacks (detail in [design#models-and-assets](../03-design/design.md#models-and-assets)):
| Missing | Fallback | Requirement kept |
|---|---|---|
| PyYAML | Config files are TOML with the same keys, read with `tomllib` (standard library since 3.11, read-only — https://docs.python.org/3/library/tomllib.html); run records are written as JSON | Q-037, NFR-006 |
| mutagen | Own ID3v2 writer: one CHAP frame per chapter with a TIT2 sub-frame, one top-level ordered CTOC frame, existing frames of the copy kept (https://id3.org/id3v2-chapters-1.0) | R-006, NFR-015 |
| Pillow | ComfyUI saves the cover as PNG; a standard-library check reads the PNG header | NFR-014 |

Interface sketch:
```
pod doctor                          # first run and after any update: versions, driver/CUDA, model SHA-256, libraries, paths, registers, WSL limits
pod run <ep> [--audio FILE] [--only transcript|chapters|notes|cover]   # every step whose manifest no longer matches, after S0
pod rerun <run-id> [--audio FILE]   # re-run from a run record (NFR-006); audio re-hashed against the record
pod cover <ep> --more               # 4 more candidates (R-011)
pod approve <ep> transcript|chapters|notes|all | cover <n>|series  [--replace] [--confirm TOKEN] [--audio FILE]   # never runs a GPU step
pod backup                          # copy the NFR-010 backup set, compare SHA-256
pod batch <list.txt>                # R-013, per-episode report (NFR-008)
pod eval <list.txt> | m09 <list.txt> | names <list.txt>   # metrics (design#evaluation)
pod book build <book.yaml> | margin <book.yaml>           # release 2 only, see ADR-0007
```

## Consequences
- A step counts as done only when its manifest records the SHA-256 of its inputs and config and its outputs were renamed into place. A killed run therefore leaves nothing marked final (NFR-007).
- `pod` sets `HF_HUB_OFFLINE=1` and passes local model paths, never model names (NFR-011).
- If a changed config file is uncommitted when a run starts, `pod` commits it with the message "config before <run-id>". The owner never needs to use git directly (NFR-006, Q-037).
- The review parser accepts CRLF line endings and a UTF-8 BOM, because Windows editors may add them.
- `pod doctor` records which fallback is active in the run record. The config file names in the design are written `.yaml`; with the PyYAML fallback they are `.toml`, and `pod` refuses to start if both forms of one file exist.
- With the own ID3 writer, the read-back check uses the same code, so it is not independent: the manual check in two apps on the first publish (NFR-015) is the independent check.
- If `pod doctor` finds an engine missing (not a library with a fallback), C-08 forbids installing it. The owner then decides (RISK-013 path).
- **Every GPU step goes through S0.** Only `pod run`, `pod rerun`, `pod batch` and `pod cover --more` start GPU work, and each runs the S0 preflight first (disk, VRAM, update gate, pending-backup block). `pod approve` never starts a GPU step; it marks outputs stale and prints the `pod run <ep>` that rebuilds them ([ADR-0005](ADR-0005-review-files-and-approval.md)).
- **Update gate inputs (NFR-013, RISK-014).** The run record holds the tool versions, the NVIDIA driver and CUDA version read from `nvidia-smi`, and every model file's SHA-256; the gate compares all three with the last held-out evaluation record ([design#s0-preflight](../03-design/design.md#s0-preflight)).
- **Audio for a re-run.** The run record holds the owner's original episode file path and its SHA-256. Once the input copy is deleted at clean-up, `pod rerun` re-hashes that file and refuses if it is missing or differs, unless `--audio FILE` points to a file with the recorded hash.
- **`work/` retention.** Clean-up deletes the input copy, the unpicked cover candidates and `work/tmp/`; the manifests, `clean.json` and `work/llm/` are kept for good, so a later `pod run` re-runs only the steps whose inputs changed ([design#episode-files](../03-design/design.md#episode-files)).
- `config/tools.yaml` (engine paths), like every owner-tunable file, is in the repository: versioned by the auto-commit and copied by every backup (NFR-006, NFR-010).
