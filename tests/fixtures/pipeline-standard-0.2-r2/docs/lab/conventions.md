---
id: conventions
type: conventions
status: approved
version: 1.0
depends_on: [plan]
last_updated: 2026-11-14
---

# Conventions — Podcast pipeline

<!-- Only what a builder would get wrong by following common defaults. Each rule names its trigger (a path, a file type, a situation) and its evidence. -->

## Commands
| Action | Command | Verified |
|---|---|---|
| Install from the lockfile | `uv sync` | available after WI-001 |
| Run all tests | `uv run pytest` | available after WI-001 |
| Run one test group | `uv run pytest tests/<file>.py -k <name>` | available after WI-001 |
| Licence check | `uv run podpipe licences check` | available after WI-001 |
| GPU and driver facts | `nvidia-smi` | available after WI-001 (system tool) |
| Download pinned models once | `uv run podpipe models fetch` | available after WI-003 |
| Process new inbox files | `uv run podpipe run` | available after WI-002 |
| Re-run part of an episode | `uv run podpipe run E042 --from <stage>` · `--only <stage>` | available after WI-002 |
| Episode states | `uv run podpipe status` | available after WI-002 |
| Score against the reference set | `uv run podpipe score` | available after WI-005 |
| Approve an episode | `uv run podpipe approve E042 --cover N` | available after WI-009 |
| Offline proof run | `unshare -rn uv run podpipe run` | available after WI-010 |
| Build a quarter's book | `uv run podpipe book 2027Q1 [--cover N] [--new-cover]` | available after WI-011 |
| EPUB check | `epubcheck <file>.epub` (Java) | available after WI-011 |
| Kindle check | Kindle Previewer on Windows, opened by the owner; result pasted into the evidence | available after WI-011 (manual) |
| Listing drafts | `uv run podpipe listing 2027Q1` | available after WI-016 |
| Release a quarter | `uv run podpipe approve-book 2027Q1` | available after WI-017 |

## Rules
| Trigger | Rule | Why / evidence |
|---|---|---|
| Any shell command | Run from the repository root through `uv run …`; never `pip install` into the system Python. | Shared rules: Commands (plan.md); A-049 |
| Adding any package, model, tool, font or image | Add its row to `config/licences.csv` in the same item; never write "yes" for commercial use unless the licence text says so. | D-02–D-10, DONE-7, Q-02, Q-12 |
| GPU code | One model on the GPU at a time; free it (PyTorch: delete and empty the CUDA cache; Ollama: `keep_alive: 0`) before the stage returns. | Shared rules: GPU discipline; Q-09 |
| PyTorch install | Use the PyTorch CUDA 12.8+ wheel index pinned in `pyproject.toml`, never the default PyPI CPU or older CUDA wheels — they do not run on the RTX 5090. | D-03, A-045 |
| Model ids | Only from `config/models.yaml` (pinned revision or digest); runs set `HF_HUB_OFFLINE=1`. | Plan § Models, tools and licences; Q-04 |
| Writing any state file (`current.json`, `STATUS.md`, `.ledger`) | Write to a temp file in the same folder, then `os.replace`; never write in place. | Plan § Safe re-runs and retries; Q-03 |
| Inbox and `input/` | Never move, modify or delete. Copies only; `input/` is set read-only. | Q-11, R-006 |
| `review/` files | Replace only when the file's hash still matches `.generated.json`; otherwise leave it and report. | Plan § Safe re-runs and retries |
| Text model | Local Ollama only, temperature 0, fixed seed, JSON-schema replies; prompts in `prompts/`. Never tune on `reference/` episodes. | Shared rules: Text model calls; Q-05 |
| Clean stage | The model may only delete words and add punctuation, capitals and paragraph breaks; any inserted or substituted word is rejected and listed. | A-040; plan § Pipeline flow |
| Chapter times | Copied from segment start times, never written by the model. | Plan § Pipeline flow |
| Image model | Z-Image-Turbo only; no style images (the Gallica files are refused); no lettering in generated images — titles are set by the layout tool. | D-05, D-06, K-11, A-041 |
| Data folder | Lives on the Windows drive at `data_root` (seen from Linux as `/mnt/c/…`); code and models stay on the Linux side. | D-11, A-034 |
| Network | No upload, send or account code anywhere; nothing in the config holds a key. | R-006, Q-10 |
| Book files | Built only from `approved/` and `book.json`; titles and counts are never retyped. | Shared rules: Book data |

## Pitfalls
<!-- optional -->
| Pitfall | Where | How to avoid |
|---|---|---|
| `os.replace` and read-only flags behave differently on the Windows drive (`/mnt/c`) than on Linux | WI-002 | Test both on the real `data_root` in WI-002 before later stages rely on them |
| Ollama runs in its own process, so PyTorch memory counters miss it | WI-006–WI-008 | Sample whole-card use with `nvidia-smi` (A-051) |
| Whisper can invent text in silences and long audio | WI-003 | Use the long-audio settings from the Whisper model card; scoring in WI-005 catches it |
| One master PDF reused for home printing and KDP | WI-012, WI-015 | Separate A4 and 6×9 templates (D-08) |
