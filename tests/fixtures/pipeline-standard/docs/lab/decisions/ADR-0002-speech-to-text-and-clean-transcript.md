---
id: ADR-0002
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0002: faster-whisper large-v3 for recognition, deterministic code for the clean transcript

## Context
- What the transcript must contain: R-001 needs a French transcript with a timestamp on each paragraph. R-003 needs per-word confidence so low-confidence words can be flagged, against a threshold fixed at design. R-004 needs the names list to steer recognition.
- What the clean-up may change: R-002 and NFR-031 allow only three kinds of change between the raw and clean transcript — filler-list deletions; punctuation, capitals and paragraph breaks; and spelling fixes from the names list, each one logged.
- Accuracy and limits: NFR-004 wants names-list names 100 % correct. NFR-006 wants the same text on re-run. NFR-001 and NFR-002 cap time and memory. C-08 and NFR-016 limit the choice to installed engines with a commercial licence.
- Engine facts: faster-whisper's `transcribe()` has `language`, `beam_size`, `temperature`, `word_timestamps`, `initial_prompt` and `hotwords`. Each word it returns carries `start`, `end` and `probability`. It loads a model from a local directory. Licence: MIT. Source: https://github.com/SYSTRAN/faster-whisper and its `transcribe.py`. The large-v3 weights it loads are the CTranslate2 conversion of openai/whisper-large-v3, MIT (https://huggingface.co/Systran/faster-whisper-large-v3).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. faster-whisper, large-v3 weights, `language="fr"`, `word_timestamps=True`, `temperature=0` only, beam 5, `hotwords` and `initial_prompt` built from the names list | Gives word probabilities and timestamps; steered by the names list; deterministic settings; MIT licence | Slower than turbo (measured at first run, NFR-001) | Low: the model is one config line |
| B. Same engine, `large-v3-turbo` weights | Faster | Expected to be weaker on rare proper names. Not measured; it would be checked through M-09 | Low |
| C. openai-whisper reference implementation | The reference code | Slower; no `hotwords` | Low |
| D. LLM-based clean-up (punctuation, paragraphs) | More fluent paragraphs | Can add, replace or move words, which breaks NFR-031 and G-02 | Excluded by NFR-031 |

Clean-up stays deterministic, whichever engine is used:
1. Delete filler-list words. The list is `config/filler.txt`, matched as whole words, case-insensitive.
2. Fix spellings from the names list. `config/names.yaml` maps each canonical form to its variants. Only listed variants, plus accent- or case-only mismatches of the canonical form, are replaced, and each fix is logged in the run record. No fuzzy matching.
3. Split paragraphs at pauses of at least `paragraph_pause_s`, with a sentence cap. Each paragraph is stamped with its first word's start time (R-001).
4. Self-check: run a word diff of raw against clean. If any change falls outside NFR-031, the step fails.

Punctuation and capitals (R-002) come from Whisper's own output in S1. The clean-up never adds punctuation; it changes a capital only when a paragraph break it inserts makes a word paragraph-initial, or a filler deletion leaves a sentence starting lower-case.

## Decision
**Option A**, because it is the only option that gives both per-word confidence (R-003) and names-list steering (R-004) under an MIT licence. The threshold fixed at design (R-003) is `confidence_threshold: 0.50` in `config/transcript.yaml`. It is kept in config for transparency, not as a free tuning knob. Once the design is approved, the value changes only through `/ai-lab:change-request`, backed by results on tuning episodes and made before the held-out evaluation freeze (NFR-003); this ADR is not edited after approval, and the change request records the new value and supersedes this decision on that point. The value used is copied into every run record with the config, so a held-out run made on any other value is visible in its evidence. If M-09 shows names failing, the remedy is the names list (RISK-023), not a model switch.

Owner decision Q-045, 2026-10-17: accepted as recommended.

## Consequences
- Recognition hallucinations over intro music or silence surface as low-confidence flags and through the NFR-008 duration check. Silero VAD (`vad_filter`) is off by default. Its LICENSE file is MIT (checked 2026-10-17), so turning it on is a tuning choice made on tuning episodes only.
- Flags are produced by code. Low-confidence words use the threshold. Unknown proper names are capitalised words not in the names list, sentence-initial ones included, except a sentence-initial word whose lower-case form also appears in the transcript (so "Ensuite" is skipped, a leading "Turgot" is not). Every date and number is flagged on purpose: digits, plus the French number words in `config/transcript.yaml`.
- `hotwords` has no effect when a `prefix` is set (docstring), so the pipeline never sets `prefix`.
- The raw word list (`raw.json`) is kept with the approved outputs. It is the basis for the NFR-031 and M-09 checks.
- NFR-006: with `temperature=0` only and a fixed beam, a re-run is expected to give the same text; the repeatability check diffs it ([design#verification-strategy](../03-design/design.md#verification-strategy)). A difference is reported as a RISK-014 trigger, not hidden.
