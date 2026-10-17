---
id: ADR-0005
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0005: Review files with inline flag marks, approval per output in a fixed order, frozen "received" copy

## Context
The owner reviews in their own editor and then runs one `approve` command (Q-038). R-009 says only approved outputs are final and feed the ID3 chapters and the books. Several requirements shape the review files and the approval:
- R-003: flags are shown "for the owner to check first".
- M-09 and NFR-004: the transcript the owner received is compared with the owner's corrected one, so the received version must survive the owner's edits.
- NFR-007: approved files are never overwritten unless the owner explicitly asks.
- NFR-010: the backup runs after each approval; intermediates are deleted once the episode is approved.
- NFR-019: no cover is published without approval, recorded per episode.
- NFR-002 and NFR-013: GPU work runs only after the preflight checks (design-audit-2 #1).
- M-01 and KC-01: every second of review time counts.
- Q-050 and Q-052: the cover is built from the episode title and the chapter titles (the validated proposed titles in the unattended run, the approved titles for the published cover); outputs can be switched off after KC-01, KC-02 or KC-03 ([design#output-modes](../03-design/design.md#output-modes)).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. One Markdown file per output. A "À vérifier" list at the top (timestamp, word, reason). Flagged words wrapped in `⟦…⟧` in the text. `approve` strips the list and the marks | The owner sees each flag in place and nothing has to be deleted by hand. The marks never occur in French prose | Unicode brackets need a UTF-8 editor, which every current Windows editor is | Low |
| B. Flag list at the top only, text unmarked | Cleanest text | The owner has to search for each flagged word, which costs review time (M-01) | Low |
| C. Inline marks that the owner must remove, with `approve` refusing while any remain | Forces a check of every flag | Every date and number is flagged on purpose (R-003). Removing marks by hand costs minutes per episode, against KC-01 | Low |

## Decision
**Option A** is recommended, because it is the only one that puts each flag in place without adding manual work. The marking style is a review-comfort preference, so the owner confirms it (Q-041).

Owner decision Q-041, 2026-10-17: Option A, inline `⟦…⟧` marks plus the flag list at the top; `approve` strips the marks.

Owner decision Q-053, 2026-10-17 (design-audit-2): `approve` never runs a GPU step; outputs that no longer match their inputs are marked stale, never rewritten silently; series covers need a per-episode approval. Owner decision Q-054, 2026-10-17: `approve chapters --replace` replaces the chapter list and ID3 copy in the same command, old files kept in `approved/replaced/<date>/`.

Review files, in `<data>/episodes/<ep>/review/`:
- `transcript.md`: `[hh:mm:ss]` at the start of each paragraph.
- `chapters.md`: one `hh:mm:ss Titre` line per chapter.
- `notes.md`: sections Résumé · Personnes, dates et lieux · Chapitres · Sources · notice line (only when notes are on).
- Cover candidates: `cover-01.png` … `cover-04.png`.

Approval order (NFR-007, R-009):
- `transcript` and `chapters` may be approved in either order, so chapters (and the cover that depends on them) can be approved for cover evaluation without a full transcript review.
- `notes` refuses until both the transcript and the chapters are approved and none of them is stale.
- `cover <n>` refuses until the chapters are approved and not stale, and candidate `n` was built from the approved chapter titles (its recorded chapters SHA-256 matches).
- `cover series` refuses unless `config/run.yaml` has `cover: series`; it is run once per episode, so the approval is recorded per episode (NFR-019).
- `all` approves transcript, chapters and notes in that order, stopping at the first refusal; the cover always needs its number or `series`.

**Approval state.** `approved/approvals.json` records, per approved file, its SHA-256, the SHA-256 of the inputs it was approved from (transcript, chapters, candidate) and any stale mark with its reason. It sits in `approved/`, so every backup copies it. A stale output stays in place, unchanged, until the owner replaces it.

`pod approve <ep> <output>` does the following:
1. Validates the file. Each paragraph must keep its timestamp. Chapter times must rise and stay inside the duration. For chapters and notes, the grounding re-check of [ADR-0004](ADR-0004-grounded-generation.md) runs (against the approved transcript for notes); a failing token makes it refuse unless the owner passes `--confirm TOKEN`.
2. Strips the flag list and the `⟦⟧` marks.
3. Writes the approved file to `approved/` as `<ep>-<output>.<ext>`. It refuses if a file is already there, unless `--replace` is given; the old file then moves to `approved/replaced/<date>/`.
4. Triggers the dependent work that needs no GPU:
   - chapters: ID3 copy (R-006, NFR-009), plain chapter list (R-007), chapter section re-rendered in `review/notes.md` only. If the approved titles differ from those the cover candidates were built from, the candidates are marked stale and `pod` prints `pod run <ep>`; that run passes S0 (disk and VRAM checks, update gate, pending-backup block) and its S5 manifest, keyed on the approved chapters hash, rebuilds them ([ADR-0006](ADR-0006-cover-generation.md)). `approve` never runs S5–S6 itself, so a cover failure can only happen inside `pod run`, as an ordinary step failure with its resume command.
   - transcript: the approved chapter titles, if any, are re-checked against it; a failure marks the chapters, the ID3 copy, the chapter list and any approved cover stale (ADR-0004). The transcript is still approved.
   - notes: plain-text export with the notice line (NFR-018).
   - cover `<n>`: export and format check (NFR-014), notice file. Cover `series`: the fixed series cover named in `series_cover` is copied to `approved/`, after the NFR-014 check.
5. **Runs the backup**, every time (NFR-010, RISK-020). A missing drive or a SHA-256 mismatch is reported; the next `pod run` refuses until `pod backup` succeeds.

**`--replace` and stale dependents (NFR-007).**
- `chapters --replace` replaces the outputs that chapter approval itself writes: `<ep>-chapters.txt` and the ID3 copy `<ep>.mp3`. The old files move to `approved/replaced/<date>/` and each one is listed on screen, so nothing is rewritten without the owner's command. After clean-up, the ID3 copy is rebuilt from the original audio at the path in the run record, re-hashed first; a missing or changed file makes it refuse and ask for `--audio FILE` with the recorded SHA-256.
- Dependents built from the old titles are marked stale, never rewritten: approved notes (`pod approve <ep> notes --replace` printed) and an approved cover (`pod run <ep>` then `pod approve <ep> cover <n> --replace` printed; in series mode the cover does not depend on the titles and stays valid).
- `transcript --replace` marks approved notes stale the same way and re-checks the approved chapter titles as in step 4.
- A re-approval that leaves the input hashes unchanged (for example `chapters --replace --confirm TOKEN` with the same titles) clears the stale marks it caused.

Once every output enabled for the episode is approved and none is stale, `pod` runs the clean-up: input copy, unpicked candidates and `work/tmp/` (NFR-010). Only that deletion waits for the last approval; the backup does not.

## Consequences
- At the end of the transcript step, `received/transcript.md` is written once per run and never edited. M-09 and NFR-004 diff it against the approved transcript with the marks stripped. The owner's corrections are measured, not trusted.
- A broken paragraph timestamp or chapter line is reported with its line number and nothing is approved (NFR-012).
- Unpicked cover candidates stay until clean-up, except stale candidates, which are replaced when `pod run` rebuilds them. `pod cover <ep> --more` adds `cover-05` to `cover-08` with the next seeds (R-011).
- Each `--confirm TOKEN` is logged in the run record with the output it applied to, so M-03 reviews can see what the owner accepted.
- The owner uploads by hand (C-10), so `pod` cannot recall a published file: a stale mark on an already-published output is printed with the files concerned, and the runbook says to re-upload once the replacement is approved.
