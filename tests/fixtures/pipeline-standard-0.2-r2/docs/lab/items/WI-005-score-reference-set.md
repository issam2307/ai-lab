---
id: WI-005
type: item
status: approved
version: 1.0
depends_on: [plan, WI-004]
last_updated: 2026-11-14
type_profile: automation
traces: [Q-05, Q-06]
kind: new
execution: todo
risk_flags: []
files: [podpipe/score.py, podpipe/cli.py, reference/README.md, reference/tuning.txt, tests/test_score.py]
size: S
hours: 2
---

# WI-005: Add the reference set and the scoring command

## Goal
`podpipe score` measures word errors, name spelling and chapter starts on the owner's 3 reference episodes, and the first measurement is taken against the stop-if.

## Context
- [plan § Quality measure and reference set](../plan.md#quality-measure-and-reference-set) — what `reference/` holds, the tuning guard, how word error rate, name accuracy and chapter passes are computed.
- [plan § How it is checked](../plan.md#how-it-is-checked) — rows R-001/Q-05 and R-003/Q-06.
- [Shared rules](../plan.md#shared-rules) — Reference set, Transcript format, Chapters list, Names list, Timestamps.
- [brief § Stop if](../brief.md#stop-if) — S-01: word errors above 8% stops the local approach; Q-05 target is 3% and names 98% ([brief § Quality requirements](../brief.md#quality-requirements)).
- Which transcript is scored: A-053; the reference set comes from the owner: A-059 ([assumptions](../assumptions.md#assumptions)).

## Acceptance criteria
### AC-1: Word error rate matches a hand count
- Given a reference text and an output with 2 substitutions in 50 words, with `[hh:mm:ss]` tags and different punctuation and case
- When they are scored
- Then the rate is 4.0%, tags stripped, lowercased, punctuation removed before comparison (jiwer)
- Verify: `uv run pytest tests/test_score.py -k wer`

### AC-2: Name accuracy
- Given 10 `names.csv` entries present in a reference, 9 spelled exactly in the output
- When they are scored
- Then name accuracy is 90%, and the missed name is listed
- Verify: `uv run pytest tests/test_score.py -k names`

### AC-3: Chapter starts
- Given owner marks at 0, 600 and 1500 s and generated starts at 0, 612 and 1530 s
- When they are scored
- Then 2 of 3 chapters pass (within 15 s of the nearest mark) and the miss is listed; with no `chapters.json` the chapter score is "n/a"
- Verify: `uv run pytest tests/test_score.py -k chapters`

### AC-4: Tuning episodes are refused
- Given a reference episode also listed in `reference/tuning.txt`
- When `podpipe score` runs
- Then it exits non-zero and names the episode
- Verify: `uv run pytest tests/test_score.py -k tuning_guard`

### AC-5: First measurement on the real reference set
- Given the owner's 3 reference episodes in the Reference set format, ingested and run through names
- When `podpipe score` runs
- Then it prints and writes `<data>/score-<date>.md` with, per episode, which transcript it scored, word error rate against 8% (S-01) and 3% (Q-05), and name accuracy against 98%
- Verify: `uv run podpipe score`; the report goes in the evidence

## Files
- `podpipe/score.py` — the three measures and the report.
- `podpipe/cli.py` — `score` command.
- `reference/README.md` — the Reference set format for the owner, in plain words.
- `reference/tuning.txt` — episode IDs used for tuning prompts (starts empty or with the owner's picks).
- `tests/test_score.py` — the tests above.

## Behaviour
<!-- optional -->

## Run behaviour
Read-only over episode outputs and `reference/`; writes one report file per day; safe to run any time.

## Out of scope
- Making the reference transcripts (owner work, A-059); tuning any prompt (WI-006 onwards).

## Verification
1. `uv run pytest tests/test_score.py` — all pass.
2. `uv run podpipe score` on the 3 reference episodes — report written; if word errors exceed 8%, the evidence says so and the build stops for the owner (S-01).

## Rollback
<!-- optional -->
