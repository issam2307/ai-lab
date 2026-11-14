---
type: log
---

# Challenges — Watercolor ComfyUI pipeline

<!-- Append-only. Every objection the challenger or the acceptance check raised, shown or not (interaction.md §5). The challenger reads this file and never repeats a point that is "noted" or "fixed". Every point has one category: legal, money, data loss, irreversible, stop rule (the owner's own stop rule) or other. The first five are always "high", and a "high" point is always shown (never "logged"). A "logged" point was not shown; it may be raised again only if it ranks among the 3 most severe in a later step. -->

| ID | Step | Severity | Category | Objection (problem · what it puts at risk · fix) | Shown | Status (open / fixed / noted / logged) | Owner's words |
|---|---|---|---|---|---|---|---|
| O-001 | 2-plan | high | stop rule | Your stop rule counts three training attempts, but the plan gives the second and third attempts no time, no step and no rule for what changes between them. The weeks between the first style score (about 5 January) and the 31 January check are already filled by the enlarging, finishing and listing work, so the plan's line "about four weeks of further style attempts" does not hold. This puts your decision to stop at risk: it would either be made after only one real attempt, or slip past the date while building carries on. Fix: right after the first style score, add a short step that runs attempts 2 and 3, with a written list of what each attempt changes (for example how long it trains and how fast it learns, taken from the training tool's guide) and about 1 hour of your marking for each. Place it before the enlarging work, or move the check date to when three scores can exist. | yes | open | |
| O-002 | 2-plan | high | data loss | Until a piece is finished, the untouched enlarged image sits in the same folder as your touch-up, and nothing protects it from being written over: one plain "Save" in your editor replaces it. The finish step also never checks that it is unchanged. This puts at risk the original image and the record of your hand-finishing, which is your proof of your own contribution. Fix: make the enlarged image read-only as soon as it is written. Have the finish step refuse to run when the image's fingerprint (a code that changes if the file changes) no longer matches the one logged at enlarging. | yes | open | |
| O-003 | 2-plan | high | legal | The export step removes every piece of embedded information from the files you sell. But the European Union's AI law may require images made with AI tools to carry a "made with AI" mark that software can read. That duty started on 2 August 2026, and whether it applies to you depends on your country and your buyers' countries, which are still unknown. This puts the first sales at risk of breaking that law, and the export code at risk of being rebuilt. Fix: add this law to the first line of the listing check. Change the export rule from "no embedded information" to "no prompt or settings text", with one optional built-in "made with AI" field that the export writes when the listing check says it is needed. | yes | open | |
| O-004 | 2-plan | high | data loss | If no backup drive turns up, nothing holds back the later steps. Generating, enlarging and your touch-ups go ahead while every file sits only inside the PC's Linux area, and no command warns that there is no recent backup. Fix: make the generating step wait for the first real backup, or for your recorded answer that there is no drive. Have the finish step print the date of the last real backup, and say "back up now" when the piece is newer than that backup. | yes | open | |
| O-005 | 2-plan | medium | other | How images move between ComfyUI and the data folder is never decided. It is not said where ComfyUI saves its results, how `wcp` copies them through the create-only writes, whether ComfyUI's own copies are deleted, or how picks and in-between passes get into ComfyUI's input folder (`POST /upload/image` is not one of the four allowed calls). ComfyUI's output folder would also fill up with full-size copies that still carry the prompt text. — plan.md#shared-rules "ComfyUI calls"; WI-002 AC-4, WI-008, WI-010 — fix: add a Shared rule. Set the input and output folders with `--input-directory` and `--output-directory`, have `comfy.py` copy each result in with `write_new`, hash it, delete ComfyUI's copy, and place inputs by file copy. | no | logged | |
| O-006 | 2-plan | medium | other | kohya's SDXL training downloads two tokenizers from Hugging Face on its first run unless `--tokenizer_cache_dir` is set. That breaks "downloads only in `install.sh`", and the download is not in any lock. — WI-002 AC-3, WI-006, plan.md#pc-safety — fix: have `install.sh kohya` save both tokenizers into a cache folder recorded in `lock/tools.yaml`, put `tokenizer_cache_dir` in `config/train-style.toml`, and have `wcp train` set `HF_HUB_OFFLINE=1`. | no | logged | |
| O-007 | 2-plan | medium | other | `wcp finish` does not say how it handles a touched master saved in a colour space other than sRGB, at 16 bits, or with transparency. Embedding an sRGB profile on pixels that are, for example, Adobe RGB would sell files with wrong colours. — WI-011 AC-2/AC-3, A-053 — fix: convert from the embedded profile to sRGB at 8 bits with no transparency (`ImageCms`), or refuse with a message, and add the case to the AC-3 refusals. | no | logged | |
| O-008 | 2-plan | medium | other | WI-010 cannot be delivered as written. AC-1 asks for memory to stay within the card "with both LoRAs loaded", but no character model can exist in this version, and its Verify line has no memory log. AC-5 needs one run with 10 picks, but `wcp enlarge` takes one run, picks allow one per scene, and the only scene list has 6 scenes. — WI-010 AC-1, AC-5 — fix: re-check memory with the style LoRA only, add the `nvidia-smi` peak to Verify, and add a 10-scene list (or allow several run IDs) for the print check. | no | logged | |
| O-009 | 2-plan | medium | other | `challenges.md` is empty, yet the brief, plan and CR-001 cite O-018, O-019, O-034 and O-035 as decisions the owner accepted. Those closed points are not recorded, so a later challenger cannot treat them as closed. — docs/lab/challenges.md — fix: record those rows through the challenge-logging step, with the owner's words and status. | no | logged | |
| O-010 | 2-plan | medium | other | WI-007 likely runs over its 4 hours and one builder session. It covers three kinds of changed file, dated copies, the prefix rule, the git bundle, the trial rule, the free-space check and Ctrl-C. — WI-007 — fix: split it into "copy, check and log, trial rule" and "changed files and dated copies", or raise the estimate. | no | logged | |
| O-011 | 2-plan | low | other | An API-format workflow has no "bypass", so how the character loader is skipped when there is no character is left to the builder. — WI-008 Files, plan.md#shared-rules "ComfyUI calls" — fix: state it (drop the node and rewire it in `comfy.py`, or keep two workflow files). | no | logged | |
| O-012 | 2-plan | low | other | WI-002 measures card memory only. A 7200×10800 image and cached training data also need PC memory, which WSL2 caps by default, so a PC-memory crash would be recorded as "does not fit the card". — WI-002 AC-3, AC-4 — fix: also log peak `free -m` and the WSL memory limit. | no | logged | |
| O-013 | 2-plan | low | other | No storage estimate. Each final keeps a raw master, in-between passes, a touched master, a layered copy and 5 exports. At 30 finals a month, the WSL virtual disk on C: grows and never shrinks by itself, and the drive's size is unknown. — plan.md#data-stored-backup-and-retention — fix: record the measured size per final from WI-010, and have `wcp doctor` warn below a free-space floor. | no | logged | |
| O-014 | 2-plan | low | other | Restoring from the drive is out of scope and never tried once. — WI-007 Out of scope — fix: add one restore-to-temporary-folder test to WI-007 AC-1. | no | logged | |
| O-015 | 2-plan | low | other | `--offline` only sets a browser content policy (cli_args.py). It does not stop ComfyUI's back end from making calls, but the plan reads as if it makes ComfyUI offline. — plan.md#pc-safety, D-06 — fix: reword. The WI-016 code search stays the real check. | no | logged | |
| O-016 | 2-plan | low | other | Stale text. Plan Coverage R-003 says the brief's Not now "needs a line", but it already has one. state.md `next_action` asks for a change that is already made. A-069 says the Solution still lists the style check after the pipeline, which it no longer does. — plan.md#coverage, state.md, A-069 — fix: align the wording on the next change. | no | logged | |

## Coverage

<!-- Log only, never shown to the owner (interaction.md §5.5). For each challenged step, one row per universal-list line (U1 … U12, agents/challenger.md) and per checklist line of each active type (`<type> <n>`, profiles/<type>.md). Result: "finding — O-nnn", "covered by <ID>" or "not relevant — <reason>". lab_check refuses a step with a missing row. -->

| Step | Line | Result |
|---|---|---|
| 2-plan | U1 | covered by C-03, Q-02, K-09, K-10 |
| 2-plan | U2 | finding: objection 3 |
| 2-plan | U3 | not relevant — the pipeline only makes print files and changes no shop page (brief Not now: listing stays manual) |
| 2-plan | U4 | not relevant — the pipeline sets no prices; listing and pricing stay manual (R-007) |
| 2-plan | U5 | covered by K-01, Q-12, WI-015, and the brief's Not relevant line on tax, refunds and fees |
| 2-plan | U6 | not relevant — the pipeline keeps no buyer or user data; sales stay in the existing shop (R-007) |
| 2-plan | U7 | finding: objection 1b (and objection 2); otherwise covered by D-07, D-08, WI-007 |
| 2-plan | U8 | covered by Q-11, Q-13, D-10, WI-003 |
| 2-plan | U9 | covered by C-04, C-05, C-07 and the plan's time total; the missing hours for attempts 2–3 are in objection 1 |
| 2-plan | U10 | covered by D-06, Lock files, WI-001, WI-002; the training-time tokenizer download is a More line |
| 2-plan | U11 | covered by Q-06, Run report, Stop switch, WI-004; restore never tried is a More line |
| 2-plan | U12 | covered by WI-002 (peak memory, minutes per pass), WI-008 (minutes per image in the report) |
| 2-plan | automation 1 | covered by A-016, R-007, Q-10, WI-015 |
| 2-plan | automation 2 | covered by Q-01, plan licence table, D-01–D-04, WI-003 AC-3 |
| 2-plan | automation 3 | covered by C-03, Q-02, K-09, K-10, WI-005, WI-008 AC-5 |
| 2-plan | automation 4 | covered by Q-03, Create-only writes, WI-004 |
| 2-plan | automation 5 | covered by Q-04, Lock files, WI-001–WI-003 |
| 2-plan | automation 6 | covered by G-02, Q-05, WI-009 |
| 2-plan | automation 7 | covered by Q-06, Run report, Stop switch, WI-004, WI-008 AC-4 |
| 2-plan | automation 8 | not relevant — everything runs locally with no paid service (C-01, C-04, brief Not relevant) |
| 2-plan | automation 9 | covered by Q-11, WI-003 AC-4 |
| 2-plan | automation 10 | not relevant — no usage-billed services, only electricity (C-04, brief Not relevant) |
| 2-plan | automation 11 | covered by plan Run folders and Data stored, D-07, WI-007; storage growth is a More line |
| 2-plan | digital-product 1 | covered by Q-01, Q-02, WI-011 Asset specification (no font, frame or third-party image) |
| 2-plan | digital-product 2 | covered by A-016, Q-10, WI-015 line 4 |
| 2-plan | digital-product 3 | covered by Q-12, WI-015 line 5; refunds unchanged per the brief's Not relevant line |
| 2-plan | digital-product 4 | covered by Q-12, A-020, WI-015 line 1 (the AI-labelling law is in objection 3) |
| 2-plan | digital-product 5 | not relevant — the shop's existing tax setup is unchanged by the pipeline (brief Not relevant) |
| 2-plan | digital-product 6 | not relevant — publishers handle book production; only page specs apply (brief Not relevant, Q-08) |
| 2-plan | digital-product 7 | covered by Q-09, D-09, A-017, WI-011 AC-2 |
| 2-plan | digital-product 8 | not relevant — channel fees are unchanged by the pipeline (brief Not relevant) |
