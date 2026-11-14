---
id: conventions
type: conventions
status: approved
version: 1.0
depends_on: [plan]
last_updated: 2026-11-14
---

# Conventions — History podcast pipeline

<!-- Only what a builder would get wrong by following common defaults. Each rule names its trigger (a path, a file type, a situation) and its evidence. -->

## Commands
| Action | Command | Verified |
|---|---|---|
| Install (pinned) | `uv sync` | not yet — available after WI-001 |
| Tests | `uv run pytest -q` | not yet — available after WI-001 |
| Run the tool | `uv run pod <command>` (`run`, `regen`, `approve`, `eval`, `audit`, `book`) | not yet — subcommands arrive with WI-002 onward |
| Card check (run-log) | `uv run python scripts/smoke_gpu.py` | not yet — available after WI-001 |
| Licence check | `uv run python scripts/check_licences.py` | not yet — available after WI-001 |
| Sample run (dry-run / sample-run) | `uv run pod run eval/dev/<clip> --name sample` | not yet — available after WI-002 |
| Quality measure | `uv run pod eval reference` · `uv run pod eval chapters` · `uv run pod eval reference --proofread` | not yet — available after WI-004 / WI-005 |
| Folder audit | `uv run pod audit` | not yet — available after WI-007 |
| EPUB check (format-validation) | `java -jar epubcheck.jar <file.epub>` | not yet — tool installed in WI-012 |

## Rules
| Trigger | Rule | Why / evidence |
|---|---|---|
| Any GPU model code (`asr.py`, `imagegen.py`) | Runs only in a child process via `runner.run_child`; never import torch / faster-whisper / diffusers in the main `pod` process | D-08: process exit is the only reliable way to free video memory between stages |
| Any call to the text model | Only through `llm.generate` — pinned Ollama digest, temperature 0, fixed seed, `num_ctx` 32768, `keep_alive` 0, JSON-schema `format` | D-04; repeatable runs (Q-06) |
| Transcript cleaning code | No text model touches transcript words; only filler removal, repeat collapse and glossary substitution, enforced by the word-diff guard | D-03, K-02 |
| Model or package pins | Pin by revision, digest or sha256 in `config/pipeline.toml` / `uv.lock`; never `latest` or an unpinned range | Q-06, D-01 |
| Adding any package, model, tool, font or image | Write its `LICENCES.md` row first; FLUX.1 [dev] is never used (non-commercial licence) | Q-08, C-06 |
| Writing any output file | Write `<name>.part`, then rename; `run.json` last; never write inside `approved/` except from `approve.py` | Q-05, D-07 |
| Timestamps in chapters | Come from `paragraphs.json`; the text model only picks paragraph ids | Plan § Chapters stage |
| Tuning prompts, glossary or thresholds | Use `eval/dev/` only; `eval/reference/` is never read for tuning | Q-02, DONE-6 |
| Episode data | Lives under `data_root` outside the repo; never commit audio, transcripts or covers | Plan § Episode folder and retention |
| Text the tool writes for readers | French; covers carry no text | A-009, D-10 |
| Uploading, publishing, store/tax settings, ISBN | Never done by code or a builder; the item prepares files and a checklist line, the owner acts | Plan § Shared rules: Owner-only actions; interaction rules §6 |
| Shell use by builders | One command per call, from the repo root | Lab file contract §8 |

## Pitfalls
<!-- optional -->
| Pitfall | Where | How to avoid |
|---|---|---|
| CTranslate2 (faster-whisper) may not support the RTX 5090 (compute 12.0) | `asr.py`, WI-001 | Card check first; fall back to openai-whisper behind the same `transcribe()` interface (D-02, A-047) |
| PyTorch builds older than 2.7 / CUDA < 12.8 do not run on Blackwell | `pyproject.toml` | Pin the CUDA 12.8 wheel index in `uv` config (D-01) |
| A batch "succeeds" with an empty or truncated transcript | transcript validator | ≥ 60 words per minute check (A-041) |
| Measuring WER on the samples used for tuning | `eval.py` | `pod eval` refuses when a dev checksum matches a reference one |
| Unpinned Ollama model tag silently changes outputs | `config/pipeline.toml` | Pin the digest; record it in `run.json` |
