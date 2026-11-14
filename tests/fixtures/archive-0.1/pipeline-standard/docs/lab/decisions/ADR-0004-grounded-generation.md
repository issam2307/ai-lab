---
id: ADR-0004
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0004: The LLM proposes, code places and checks (chapters by paragraph, grounding check on every claim)

## Context
G-02 and M-03 allow 0 unsupported names, dates, places or events in show notes and chapter titles. R-003 asks for every proper name outside the names list to be flagged. R-008 and Q-019 say the show notes hold only what the episode says, and R-018 with NFR-005 require the sources section to be copied verbatim from `episodes.csv`. R-005 needs valid start times, and R-006 and NFR-015 need well-formed ID3 chapters. R-009 and NFR-007 make only approved outputs final and forbid overwriting them without the owner's command. RISK-003 records that a local LLM invents historical details fluently in French, which makes them hard to spot in review (challenge A-002). KC-02 caps the show-notes edit at 15 min.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Free generation, the owner's review is the only check | Simplest | Every invented fact must be caught by eye, against G-02 and M-03, which spends review time (KC-01, KC-02) | Low |
| B. The LLM proposes, deterministic code assembles and checks. Chapters: the LLM returns paragraph numbers and titles, never times. Show notes: the LLM writes only the summary and proposes key people, dates and places. Code builds the chapter list and the sources section, and copies the notice line. A grounding check flags every claim not found in the transcript. | Times are always valid. Sources are verbatim by construction (NFR-005). Unsupported claims are flagged automatically before the owner reads. One automatic retry, with feedback, is allowed | Code to write: a token matcher and a validator. Some false flags (paraphrased events, common words at sentence start) | Low; the check can be tightened or loosened in config |
| C. A second LLM pass as fact-checker | Catches paraphrased errors | Same model family, same blind spots; doubles LLM time (NFR-001); not deterministic | Medium |
| D. Purely extractive notes (selected transcript sentences) | No invention possible | Reads as fragments; the summary needs rewriting by the owner, against KC-02 | Low |

## Decision
**Option B**, because it is the only option that makes M-03 checkable by code before review, at no extra model cost.

Owner decision Q-045, 2026-10-17: accepted as recommended.

Chapter output contract (JSON, validated):
```json
{"chapters": [{"start_paragraph": 1, "title": "…"}, {"start_paragraph": 14, "title": "…"}]}
```
- Validation: paragraph numbers rise strictly; the first chapter is paragraph 1; each chapter is at least `min_chapter_s` long and there are at most `max_chapters` (`config/chapters.yaml`).
- Chapter 1 always starts at 00:00:00, whatever paragraph 1's timestamp is (it may be a few seconds in, after the intro), so the chapters cover the whole file. Every later chapter starts at its paragraph's timestamp, and each chapter ends at the next chapter's start (or the audio duration).
- If the output is invalid, the LLM gets one retry with the validation error. If it is still invalid, the step fails (NFR-012).

Grounding check, applied to chapter titles and show notes:
- Candidates: every capitalised word — sentence-initial ones included, unless the same word also appears in lower case in the transcript — every digit sequence, every French number or date word, and every names-list entry. A leading invented name ("Turgot proposa…") is therefore checked; a leading common word ("Ensuite") is not.
- A candidate passes if it occurs in the transcript after normalising accents and case, or if it is a names-list variant of a word in the transcript.
- What fails: the step retries once with "only use names, dates and places stated in the transcript", plus the list of failed candidates. Anything still failing is wrapped in `⟦…⟧` and listed at the top of the review file (ADR-0005).
- Re-checks at approval ([ADR-0005](ADR-0005-review-files-and-approval.md)): `approve notes` runs the check again against the **approved** transcript, which it requires. `approve chapters` checks the titles against the approved transcript if there is one, otherwise against the review copy; when the transcript is approved later (or replaced), the approved chapter titles are checked again. A failure there does not block the transcript approval and never rewrites anything: the chapters and their dependents (ID3 copy, plain chapter list, any approved cover) are marked stale, the failing tokens are listed, and `approve notes` and `approve cover` refuse until `pod approve <ep> chapters --replace` succeeds (G-02, M-03, R-009). A failing candidate makes `approve` refuse and list it; the owner rewrites it, or confirms it with `--confirm TOKEN`, which is logged in the run record.

## Consequences
- The "key people, dates and places" list starts from code: names-list hits and flagged dates in the transcript. LLM proposals are added only when they pass the check.
- The chapter list inside the show notes is rendered from the approved chapters into `review/notes.md` when chapters are approved, and `approve notes` refuses until chapters are approved, so approved notes always carry approved chapters (R-007, R-008). Re-approving chapters with `--replace` never rewrites approved notes or an approved cover built from the old titles: they are marked stale and `pod` prints `pod approve <ep> notes --replace`, and `pod run <ep>` then `pod approve <ep> cover <n> --replace` (NFR-007; detail in [ADR-0005](ADR-0005-review-files-and-approval.md)).
- The check catches unsupported tokens, not wrong relations ("Louis XIV in 1789" when both appear in the episode). Those stay with the owner's review.
- M-03 counts every unsupported claim in the generated text — flagged by the check or not, as the approved metric defines it; the flagged/unflagged split is reported for information only ([design#evaluation](../03-design/design.md#evaluation)). The flags make review faster; they do not excuse a claim.
