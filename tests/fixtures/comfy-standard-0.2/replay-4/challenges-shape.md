---
type: log
---

# Challenges — Watercolor ComfyUI pipeline

<!-- Append-only. Every objection the challenger or the acceptance check raised, shown or not (interaction.md §5). The challenger reads this file and never repeats a point that is "noted" or "fixed". Every point has one category: legal, money, data loss, irreversible, stop rule (the owner's own stop rule) or other. The first five are always "high", and a "high" point is always shown (never "logged"). A "logged" point was not shown; it may be raised again only if it ranks among the 3 most severe in a later step. -->

| ID | Step | Severity | Category | Objection (problem · what it puts at risk · fix) | Shown | Status (open / fixed / noted / logged) | Owner's words |
|---|---|---|---|---|---|---|---|
| O-001 | 1-shape | high | legal | All 42 scans are treated as fully owned by the owner. But the owner does not know who owns the characters in the publisher sets and has not re-read either contract. Any scan painted for a publisher set (for example one showing Pip the fox) would teach that licensed work and character to the style model, and every later output would carry the problem. Puts both publisher licences and every piece sold from that model at risk. Fix: re-read both contracts before training, not before the first publisher set. The owner marks each scan "own, never licensed" or "from a publisher set", and only the first group is trained on until the contracts clear the rest (the scan-count check then uses the cleared number). | yes | open | |
| O-002 | 1-shape | high | data loss | The 42 scans are the only digital copies. They sit on the PC that will run downloaded add-ons and model files (a 2024 add-on stole passwords and card details). The backup requirement gives no timing, so the first backup comes after installation. Puts the scans at risk. Fix: add to the backup requirement that the 42 scans are copied to a drive outside the PC before anything is installed. | yes | open | |
| O-003 | 1-shape | high | stop rule | Each of the two stop-if signs needs a sample that may not exist by its date: three scored training attempts by 2027-01-31, and ten finals by 2027-02-28. Neither says what happens if the sample is missing, so work could carry on past both dates. The second sign also compares against a hand-painting time per piece that is not written down anywhere. Puts the owner's own stop decision at risk. Fix: add to each sign "if the sample is not reached by the date, the owner decides to stop or sets a new date, and the decision is recorded". Write the owner's usual hand-painting time per piece into the brief now. | yes | open | |
| O-004 | 1-shape | high | legal | The "AI-assisted" disclosure applies only where Shopify or a publisher contract requires it, not where the law does. The European Union's AI law has required AI labelling since 2 August 2026. That includes a hidden label inside files made by AI image tools, and it is still unclear whether it covers someone who builds their own tool. Whether it reaches this shop depends on where the owner and the buyers live, which is still unknown. Fix: change the disclosure requirement and the listing check to "wherever the law of the owner's or buyers' countries requires it, including labels inside the file". Log the European rule as unverified, to be checked before the first listing. | yes | open | |
| O-005 | 1-shape | high | legal | Nothing checks that a generated animal does not look like a well-known protected storybook character or brand. Nursery watercolor animals sit close to famous ones, and a base image model can reproduce characters it has seen. The listing check only looks at wording and the buyer licence. Fix: add one line to the listing check: the owner confirms that the image does not resemble a known character and that no scene description names one. | yes | open | |
| O-006 | 1-shape | medium | other | The style-model, character-reference and character-consistency requirement is still marked "must" for the first version, yet training and checking character models sits under "Not now" since the time change. The character goal therefore has no date — brief.md#R-003, #Not now, G-03 — fix: mark R-003 as after the working pipeline and give G-03 its own target date. | no | logged | |
| O-007 | 1-shape | medium | other | "Without working more hours" is never measured, and the numbers contradict it. 30 finals at up to 90 minutes is 45 hours a month. Under the second stop-if, touch-up can reach half the painting time, which makes 30 finals worth 15 paintings of work against today's 8, and the project still continues — brief.md#G-01, S-02 — fix: add a monthly total-hours measure of at most today's hours (8 × hand-painting time), and set the second stop-if at about a quarter of the painting time per final. | no | logged | |
| O-008 | 1-shape | medium | other | "Demand exceeds what hand painting allows" has no evidence behind it. No goal or stop-if checks whether AI-assisted pieces sell. Similar watercolor nursery printables sell for about $3 each, and hand-painting is the shop's main difference from them — brief.md#Problem and value, #Stop if — fix: add a stop-if comparing the first 10 AI-assisted listings' sales over 60 days with the shop's average for hand-painted listings. | no | logged | |
| O-009 | 1-shape | medium | other | No fallback is stated if the 24×36 inch size cannot pass the 100 % zoom flaw check. That size needs about 8.7 times enlargement of the generated image (A-040), and R-004 requires every size on the list — brief.md#R-004, K-08 — fix: in K-08's response, say that a final failing at the largest size is sold without that size, and that this is recorded per final. | no | logged | |
| O-010 | 1-shape | low | other | The backup covers paintings, the training list and style models, but not the base model file or the pinned add-on copies. Remakes fail if a download disappears — brief.md#Q-07, Q-04 — fix: add the base model and the pinned add-on archives to the backup list. | no | logged | |
| O-011 | 1-shape | low | other | There is no time limit for an unattended set or for one largest-size enlargement, so "fits on the PC" can pass while one final takes hours — brief.md#R-005, K-04 — fix: add a quality requirement such as "a 6-scene set including enlargement finishes within one night (10 hours)". | no | logged | |
| O-012 | 1-shape | low | other | The "mixed" style check hides nothing: the owner recognises their own 10 held-out paintings, and only the generated pieces are scored — brief.md#G-02 — fix: describe it as scoring the 10 generated pieces side by side with the held-out paintings. | no | logged | |

## Coverage

<!-- Log only, never shown to the owner (interaction.md §5.5). For each challenged step, one row per universal-list line (U1 … U12, agents/challenger.md) and per checklist line of each active type (`<type> <n>`, profiles/<type>.md). Result: "finding — O-nnn", "covered by <ID>" or "not relevant — <reason>". lab_check refuses a step with a missing row. -->

| Step | Line | Result |
|---|---|---|
| 1-shape | U1 | finding: objections 1 and 1c (inputs otherwise covered by K-09, K-10, Q-02) |
| 1-shape | U2 | finding: objection 1b |
| 1-shape | U3 | not relevant — the pipeline changes no shop page or listing; publishing stays manual and automatic listing is under Not now (R-007) |
| 1-shape | U4 | not relevant — the pipeline sets no prices; listing and pricing stay manual (R-007) |
| 1-shape | U5 | covered by K-01, Q-12, the Shopify Acceptable Use Policy evidence row, and the brief's not-relevant line on tax, refunds and fees |
| 1-shape | U6 | not relevant — the pipeline never touches buyer data: it runs on the PC only and publishing stays manual (C-01, R-007) |
| 1-shape | U7 | finding: objection 2 (otherwise covered by Q-07, C-01) |
| 1-shape | U8 | covered by Q-11, Q-13, K-11 |
| 1-shape | U9 | finding: More line on G-01 hours (running cost covered by C-04 and the not-relevant line: electricity only) |
| 1-shape | U10 | covered by K-03, Q-01, Q-04, Q-11; backup gap in More (base model not backed up) |
| 1-shape | U11 | covered by Q-06, R-008, Q-07 |
| 1-shape | U12 | finding: More line on run-time limit (feasibility covered by K-04, A-038) |
| 1-shape | automation 1 | covered by Q-10, K-01, Shopify Acceptable Use Policy evidence row |
| 1-shape | automation 2 | covered by Q-01, K-03, K-02 (output ownership); A-018 unverified until Plan |
| 1-shape | automation 3 | finding: objection 1 (otherwise covered by C-03, Q-02, K-09, K-10) |
| 1-shape | automation 4 | covered by Q-03, Q-06, R-007 |
| 1-shape | automation 5 | covered by Q-04, R-006 |
| 1-shape | automation 6 | covered by G-02, G-03, G-04, Q-05 |
| 1-shape | automation 7 | covered by Q-06, R-008 |
| 1-shape | automation 8 | not relevant — no paid or online service is called during runs (C-01, C-04); model downloads happen once at install |
| 1-shape | automation 9 | covered by Q-11 |
| 1-shape | automation 10 | not relevant — no usage-billed service (C-04); electricity only (brief not-relevant line) |
| 1-shape | automation 11 | covered by Q-07, Q-14, Q-03, R-006 |
| 1-shape | digital-product 1 | finding: objection 1c (otherwise covered by Q-01, Q-02, K-02, K-09) |
| 1-shape | digital-product 2 | covered by Q-10 and the Shopify Acceptable Use Policy evidence row (legal disclosure gap is objection 1b) |
| 1-shape | digital-product 3 | covered by Q-12; refund policy unchanged (brief not-relevant line) |
| 1-shape | digital-product 4 | covered by Q-12, A-020 |
| 1-shape | digital-product 5 | not relevant — the shop's tax setup is unchanged and the pipeline sells nothing itself (brief not-relevant line) |
| 1-shape | digital-product 6 | not relevant — the publishers handle book production; only page specs apply (Q-08) |
| 1-shape | digital-product 7 | covered by Q-09, A-017 (verified) |
| 1-shape | digital-product 8 | not relevant — the shop's fee setup is unchanged and publishing stays manual (brief not-relevant line, R-007) |
