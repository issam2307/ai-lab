---
id: ADR-0003
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0003: llama.cpp `llama-server` with Mistral Small 3.2 24B (GGUF) for chapters, show notes and cover prompts

## Context
R-005 (chapters) and R-008 (French show notes) need a local LLM. The LLM also writes the cover scene prompt (R-010) from the episode title and the chapter titles (Q-050). Constraints:
- Licence: NFR-016 and RISK-013 require one that allows commercial use.
- Memory and time: NFR-002 caps memory at 32 GB VRAM, and NFR-001 caps a whole episode at 1 h.
- Offline and reproducible: NFR-011 requires no network, and NFR-006 requires the same chapter titles on a re-run from the record.
- Installed only: C-08 allows installed tools only.
- Input size: a 60-min episode is roughly 6,000–9,500 words (estimate from A-015, not verified). The whole transcript must fit in the context, or chapters and notes will miss content.

Facts checked:
- Mistral Small 3.2 24B Instruct 2506 is Apache-2.0. It needs about 55 GB in bf16, so a quantised GGUF is required (https://huggingface.co/mistralai/Mistral-Small-3.2-24B-Instruct-2506).
- The 3.1 model card lists French and a 128k context (https://huggingface.co/mistralai/Mistral-Small-3.1-24B-Instruct-2503).
- `llama-server` is MIT licensed. Its flags include `--host` (default 127.0.0.1), `-c/--ctx-size`, `-s/--seed`, `--offline` and `--no-webui` (https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. `llama-server` with a Mistral Small 3.2 24B GGUF. `pod` starts it for the LLM steps and stops it before each cover generation. | Apache-2.0; French listed (3.1 card); long context; `--offline`; explicit context size and seed; leaves VRAM headroom | The quant file is a community conversion: its source URL is recorded, and it inherits Apache-2.0 | Low: the model path is one config line |
| B. Same runtime with Qwen3-32B GGUF | Apache-2.0 (NFR verified) | Larger, so less VRAM headroom for the context. French quality unmeasured | Low |
| C. Ollama | Easy model management | Small default context, which silently truncates long transcripts. The Windows app updates itself (NFR-013) | Low |
| D. Llama 3.3 70B | Strong model | Does not fit 32 GB at useful quants. Community licence with its own conditions | Excluded by NFR-002 |

## Decision
**Option A** is recommended. Options A and B are close: both have commercial licences and both should fit. The deciding reason is VRAM headroom for a full-episode context at a higher-quality quant. The owner confirms the model (Q-040). Both are judged only through KC-02, M-02 and M-03 on held-out episodes.

Owner decision Q-040, 2026-10-17: Option A, `llama-server` with Mistral Small 3.2 24B Instruct GGUF.

Fixed settings, all in `config/llm.yaml` (owner-tunable):
- `ctx_size` 32768, `temperature` 0.15 (the model card's recommendation), fixed `seed`.
- The server is bound to 127.0.0.1 and started with `--offline --no-webui`.

## Consequences
- Before each call, the LLM step counts prompt tokens through the server's tokenizer. If the prompt does not fit, the step fails instead of silently truncating.
- The quant level is picked at first run, as the largest that keeps the LLM step's peak VRAM under `min_free_vram_gb` (28 GB by default, [design#s0-preflight](../03-design/design.md#s0-preflight)) with `ctx_size`. It is recorded in the run record (NFR-002, NFR-006).
- Every request and response is saved under `work/llm/` and its SHA-256 goes into the run record, so a difference on re-run can be traced.
- **If a re-run from the record gives different chapter titles (NFR-006):** first fallback, `temperature` 0 and a single server slot (`-np 1` / `--parallel 1` per the llama.cpp server README, checked 2026-10-17; confirmed against the installed build's `--help`), re-tested on the same tuning episode. It is a committed `llm.yaml` change, so it counts as a KC-02 attempt if made during notes tuning. If titles still differ, it is reported to the owner as an NFR-006 failure with both run records; nothing is silently replayed from the cache.
- If the owner switches models during tuning, the switch counts as one of KC-02's 3 attempts.
- If neither model is actually installed, C-08 forbids downloading one. The owner then decides: R-005 falls back to hand-written chapters and R-008 is dropped (RISK-013).
