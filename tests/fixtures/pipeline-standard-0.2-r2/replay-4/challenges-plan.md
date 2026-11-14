---
type: log
---

# Challenges — Podcast pipeline

<!-- Append-only. Every objection the challenger or the acceptance check raised, shown or not (interaction.md §5). The challenger reads this file and never repeats a point that is "noted" or "fixed". Every point has one category: legal, money, data loss, irreversible, stop rule (the owner's own stop rule) or other. The first five are always "high", and a "high" point is always shown (never "logged"). A "logged" point was not shown; it may be raised again only if it ranks among the 3 most severe in a later step. -->

| ID | Step | Severity | Category | Objection (problem · what it puts at risk · fix) | Shown | Status (open / fixed / noted / logged) | Owner's words |
|---|---|---|---|---|---|---|---|
| O-001 | 2-plan | high | legal | The licence list has a rule: write "commercial use of outputs allowed" only when the licence text says so. Common open-source licences never mention outputs. Neither do the graphics-card maker's (NVIDIA's) libraries, which the GPU software needs. So the first item will either stop, or the builder will guess "yes" for more than a hundred packages. Puts the first item and the licence record behind the sold books at risk. Fix: write down once how that column is filled: "yes" for licences that put no limit on use (the common open-source ones, such as MIT, BSD and Apache), "yes — runtime only" with a licence link for NVIDIA's libraries, "no" for any non-commercial or use-restricted licence, and stop for the owner on anything else. | yes | open | |
| O-002 | 2-plan | high | legal | The price sheet checks each channel's price on its own, but three rules tie the prices together: | yes | open | |
| O-003 | 2-plan | high | stop rule | Your own show-notes stop rule (3 tuning attempts, then stop if editing still takes over 15 minutes) has no place in the plan. The show-notes item records one attempt and passes whatever the minutes are, and nothing says what an attempt is, so building can carry on without the rule ever being judged. Puts your stop rule at risk. Fix: define an attempt as one prompt change, run on a new practice episode, which you edit until it is ready to publish and then note your minutes. The item passes only when an attempt takes 15 minutes or less; if the third attempt still takes over 15, the build stops for your decision. | yes | open | |
| O-004 | 2-plan | high | stop rule | The word-error stop rule (stop above 8% errors) is first measured on the uncleaned transcript against your hand-cleaned version. Ums, repeats and false starts then count as errors and can trigger a false stop. Fix: treat that first figure as provisional, and judge the stop rule on the cleaned transcript when the clean-up stage is scored. | yes | open | |
| O-005 | 2-plan | high | legal | The covers imitate 19th-century engravings of real people and events. From August 2026, the EU's AI law requires AI images that look like real people or events, and could pass as authentic, to be labelled as AI-made. Nothing in the plan labels them. Fix: add a fixed line "Illustration generated with AI" to every show-notes draft, to the book's copyright page and to the release checklist, and log how far the law reaches as unverified. | yes | open | |
| O-006 | 2-plan | high | legal | Nothing in the files deals with the EU accessibility law for e-books sold to consumers. A business with fewer than 10 staff and under €2 million turnover appears to be exempt, but that is neither recorded nor checked. Fix: record the exemption and its source as unverified, to be checked before the release item, or add the accessibility details to the e-book. | yes | open | |
| O-007 | 2-plan | medium | other | The item hours alone fill the 24 h available by 2026-12-12. Your hand-correction of the 3 reference episodes and the show-notes editing rounds come out of the same 6 h a week, so the date and the stop-rule checks set for 2026-12-12 slip without anyone saying so. Location: plan.md#item-order (Total), A-059, A-061. Fix: count the owner's reference and editing hours in the total, and re-date the 2026-12-12 checks or the 2026-12-12 deadline. | no | logged | |
| O-008 | 2-plan | medium | other | The clean-up guard accepts any deletion. A dropped "not", or a whole sentence, passes and is only listed among hundreds of filler deletions. A builder would also have to decide alone what a "false start" is. Location: WI-006 AC-2; plan.md#pipeline-flow (Clean rule). Fix: allow only deletions from a listed set of filler words, back-to-back repeats, and false starts up to a stated word count; never allow deleting negations, numbers or listed names; add a test with a deleted "not" planted in it. | no | logged | |
| O-009 | 2-plan | medium | other | The no-network whole-flow run starts `ollama serve` inside the isolated namespace, but nothing says which model store it uses. The system service and the user each have their own store, so the downloaded model may not be found. Location: WI-010 AC-5. Fix: put the Ollama model path in `config/models.yaml` and the Text model calls shared rule. | no | logged | |
| O-010 | 2-plan | medium | other | Nothing records a fallback if safe rename or the read-only flag fails on the Windows drive. Nothing checks whether `Documents` is synced by OneDrive, which can leave files online-only or create conflict copies. Location: WI-002 AC-4; D-11; A-034. Fix: record the fallback (for example, Windows' own read-only attribute), and have WI-002 report whether the folder is cloud-synced. | no | logged | |
| O-011 | 2-plan | low | other | The grep scan cannot prove nothing is sent. `llm.py` sends requests to the local Ollama server, "token" and "upload" match harmless text, and a call to an outside server through another HTTP client would pass. Location: WI-010 AC-5; WI-017 AC-4. Fix: add a test that the only network address in the code is localhost Ollama, and rest the proof on the no-network run. | no | logged | |
| O-012 | 2-plan | low | other | The fact-check rule flags every "capitalised name". Without a rule for sentence-initial words, it will flag ordinary words ("The", "In") and hide the real flags. Location: plan.md#shared-rules (Fact check). Fix: ignore sentence-initial capitals and a stop-word list, and say so in the rule. | no | logged | |
| O-013 | 2-plan | low | other | The book items use a real 2026Q4 sample. That needs about 12 back-catalogue episodes run and approved, roughly 6 h of owner review that appears in no hours. Location: WI-011 AC-5; WI-012 to WI-017. Fix: allow a sample quarter of 3 approved episodes, or count the time. | no | logged | |

## Coverage

<!-- Log only, never shown to the owner (interaction.md §5.5). For each challenged step, one row per universal-list line (U1 … U12, agents/challenger.md) and per checklist line of each active type (`<type> <n>`, profiles/<type>.md). Result: "finding — O-nnn", "covered by <ID>" or "not relevant — <reason>". lab_check refuses a step with a missing row. -->

| Step | Line | Result |
|---|---|---|
| 2-plan | U1 | covered by K-02 (flagged-quote gate, WI-017), K-11 (Gallica refused, WI-001 AC-4, WI-010 AC-3), K-01 |
| 2-plan | U2 | finding: objection 1c (KDP covered by Q-01; Shopify by A-026 in WI-016; EU AI labelling not covered) |
| 2-plan | U3 | finding: objection 1d |
| 2-plan | U4 | finding: objection 2 |
| 2-plan | U5 | covered by Q-13, Q-14, Q-16, C-08, A-046 (WI-017 checklist lines) |
| 2-plan | U6 | not relevant — the pipeline holds no buyer or listener data: nothing is uploaded, no account is configured (R-006, Q-10), and sales data stays in Shopify and KDP; inputs are the owner's own voice (A-018) |
| 2-plan | U7 | covered by D-11, A-034 (WI-002 Verification 3); fallback gap in More line 4 |
| 2-plan | U8 | covered by Q-10, DONE-11 (no account, key or token in the project) |
| 2-plan | U9 | finding: More line 1 (owner time against C-06/C-07); running cost covered by Q-10 |
| 2-plan | U10 | covered by D-01, plan § Models, tools and licences (pinned, fetched once, offline runs), K-01 |
| 2-plan | U11 | covered by Q-08, Q-03, plan § Monitoring and off switch, DONE-5 |
| 2-plan | U12 | covered by Q-09, DONE-12, WI-003 AC-3, WI-010 AC-5 |
| 2-plan | automation 1 | covered by Q-01, D-06 (Apple episode art), A-026 (WI-016), K-01; AI labelling law under U2 |
| 2-plan | automation 2 | finding: objection 1 |
| 2-plan | automation 3 | covered by A-018, K-11, K-02 |
| 2-plan | automation 4 | covered by Q-03, WI-002 AC-4/AC-5, WI-009 AC-2, WI-011 AC-4 |
| 2-plan | automation 5 | covered by Q-04, WI-003 AC-1, WI-010 AC-2, WI-013 AC-2 |
| 2-plan | automation 6 | covered by Q-05, Q-06, WI-005 (tuning guard AC-4); stop-rule use of it is objection 1b |
| 2-plan | automation 7 | covered by Q-08, WI-002 AC-3, DONE-5 |
| 2-plan | automation 8 | not relevant — no outside service is called at run time (C-01; brief's not-relevant line) |
| 2-plan | automation 9 | not relevant — no account or key exists in the project (Q-10, DONE-11) |
| 2-plan | automation 10 | covered by Q-10 |
| 2-plan | automation 11 | covered by Q-11, plan § Data stored and for how long, `manifest.json` (WI-009, WI-017) |
| 2-plan | digital-product 1 | covered by Q-12, D-09, WI-012 AC-2, K-11, WI-013 (no style images) |
| 2-plan | digital-product 2 | covered by Q-01, K-01, A-019 (WI-017), A-026 (WI-016) |
| 2-plan | digital-product 3 | covered by Q-13, WI-011 AC-2, WI-017 checklist |
| 2-plan | digital-product 4 | covered by Q-14, A-021, A-046 (WI-017); accessibility under U3 |
| 2-plan | digital-product 5 | covered by Q-16, A-079, A-083, WI-014 |
| 2-plan | digital-product 6 | covered by R-011, WI-015 (A-030 checked first, AC-5 calculator match) |
| 2-plan | digital-product 7 | covered by brief's not-relevant line (Shopify Digital Products limits) and Q-15 |
| 2-plan | digital-product 8 | finding: objection 2 (cross-channel rules); per-channel fees covered by Q-17, WI-014 |
