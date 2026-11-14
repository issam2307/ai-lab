---
type: log
---

# Challenges — Podcast pipeline

<!-- Append-only. Every objection the challenger or the acceptance check raised, shown or not (interaction.md §5). The challenger reads this file and never repeats a point that is "noted" or "fixed". Every point has one category: legal, money, data loss, irreversible, stop rule (the owner's own stop rule) or other. The first five are always "high", and a "high" point is always shown (never "logged"). A "logged" point was not shown; it may be raised again only if it ranks among the 3 most severe in a later step. -->

| ID | Step | Severity | Category | Objection (problem · what it puts at risk · fix) | Shown | Status (open / fixed / noted / logged) | Owner's words |
|---|---|---|---|---|---|---|---|
| O-001 | 1-shape | high | other | Half the first version is the quarterly book: its files, covers, print files and listings. All of it gets built before anything shows that buyers will pay for transcripts Apple Podcasts already shows for free, or that Amazon will accept them. The sales stop-if is only checked in June 2027, and the size of the show's audience is not written down anywhere. Puts most of the build hours and the quarterly book at risk. Fix: keep the episode pipeline as the first version. Make the first quarter's book once with a free layout tool (for example Reedsy Studio, a free online book formatter that exports e-book and print files) and put it on sale. This week, ask Amazon's self-publishing support in writing whether it accepts the book, and record the current number of listeners per episode. Automate the book only if it passes the sales stop-if. | yes | open | |
| O-002 | 1-shape | high | legal | Tax is covered only for EU sales tax (VAT). Nothing says how sales to UK buyers are taxed, even though the brief expects UK buyers. Advisers say a seller based outside the UK must register for UK VAT from the first sale, with no minimum. The brief also does not say how the income from the store and Amazon is declared, or whether selling needs a registered business. Puts fines and back taxes at risk. Fix: widen the accountant check before the first sale to cover UK and US buyers, income tax and business registration. Until that answer is in, limit the store to the countries already checked. | yes | open | |
| O-003 | 1-shape | high | legal | Only Amazon's AI-disclosure form is covered. Since 2 August 2026, EU AI law requires saying so when an AI-made image shows real people, places or events in a way that could pass as authentic. The duty is lighter for clearly artistic work. An AI-made "old engraving" of a real historical scene, on a history show, may count, and it would appear in podcast apps, on the store and in the book. Puts the covers and the books at risk. Fix: add a requirement that every AI-made cover is credited as AI-made in the episode notes, on the book's credits page and in the store listing. | yes | open | |
| O-004 | 1-shape | high | legal | Nothing in the brief covers fixed book-price laws. Germany's law covers e-books and requires the publisher to set one price, VAT included, that every seller to German buyers must keep. It applies to foreign-language books only if they are mainly meant for sale in Germany. France has similar laws for publishers based there. Whether any of this applies depends on the book's language and your country, and neither is confirmed. Fix: add a brief line that sets one price per edition on both channels for buyers in those countries, or records why the laws do not apply. | yes | open | |
| O-005 | 1-shape | high | legal | The store's legal setup stops at refunds and the consent box. There is no privacy notice for the buyer data the store keeps (what is kept, why, for how long). The new EU rule requiring a "withdraw from contract" button, in force since 19 June 2026, is not in the brief, and it may cover these downloads. Fix: add a quality requirement for the store's privacy notice, seller details and withdrawal button, ticked in each release checklist. Check whether the button rule applies to downloads before the store delivery is set up. | yes | open | |
| O-006 | 1-shape | high | legal | Two book rules are missing. First, EU accessibility law covers e-books. Very small businesses (under 10 staff and under €2 million turnover) are exempt, but the brief does not record that. Second, the paperback's book number (ISBN), barcode and imprint name follow Amazon rules that no requirement names. Fix: add a "not relevant — very-small-business exemption" line, plus a paperback identifier line that is checked before the paperback is built. | yes | open | |
| O-007 | 1-shape | high | stop rule | Your show-notes stop rule cannot be checked as written. The time log only records total minutes per episode, not minutes spent editing show notes, and "tuning attempt" is not defined. Fix: log show-notes editing minutes separately. Define a tuning attempt as one change to the show-notes instructions, tried on episodes outside the test set. Judge the rule on the 3 episodes after the third attempt. | yes | open | |
| O-008 | 1-shape | medium | other | The brief does not record whether you write full scripts, yet the assumptions call the episodes "scripted". If scripts exist, the book could be built from them: fewer speech-to-text errors, no open question on how to declare AI-made text to Amazon, text that differs from Apple's free transcripts, and a cheap test set. — brief#Evidence, assumptions A-018, A-009 — fix: record whether full scripts exist. If they do, the book uses the scripts and speech-to-text is used only for chapter times and show notes. | no | logged | |
| O-009 | 1-shape | medium | other | The 2026-12-12 date does not fit the hours. The episode pipeline must be built in 24 h (6 h a week for 4 weeks), and that same time has to cover hand-correcting 3 full episodes (about 20,000 words) and marking their chapters for the test set. — brief#C-07, C-06, Q-05, Q-06 — fix: count the test-set correction inside the 6 h a week, and either move the date or name the "should" requirement that drops. | no | logged | |
| O-010 | 1-shape | medium | other | There is no baseline. The owner never said how long transcripts, chapters, show notes and covers take today, or whether they make them at all, and "why now" is not stated. So the 30-minute target cannot show the pipeline saves anything. — brief#Problem and value, G-01 — fix: log the minutes for one episode done by hand now (or record "not done today"), and add a one-line reason for doing this now. | no | logged | |
| O-011 | 1-shape | low | other | "Use an existing tool" is rejected without its cost being written down. Hosted services cover 4 episodes a month for about $6–35 a month (see Evidence), against 24+ h of building. — brief#Not now, C-01 — fix: add one line under Not now: existing services ruled out by the local-only constraint, with their price. | no | logged | |
| O-012 | 1-shape | low | other | Goal G-02's measure "accepted by Shopify on first upload" cannot fail, because Shopify does not review uploaded files. — brief#G-02 — fix: for Shopify, measure that a test purchase's downloads open correctly. | no | logged | |
| O-013 | 1-shape | low | other | "Same cover" is not defined: a file identical to the byte, or the same picture by eye. Image generation can differ slightly across driver or library versions. — brief#Q-04 — fix: define it as an identical file with the same recorded versions, or visually the same, as judged by the owner. | no | logged | |
| O-014 | 1-shape | low | other | Stop-if S-01's "smaller or other free models do not fix it" puts no limit on attempts, and there are 4 stop signs where 2–3 are expected. — brief#S-01, Stop if — fix: cap it at 2 alternative models by the date. | no | logged | |

## Coverage

<!-- Log only, never shown to the owner (interaction.md §5.5). For each challenged step, one row per universal-list line (U1 … U12, agents/challenger.md) and per checklist line of each active type (`<type> <n>`, profiles/<type>.md). Result: "finding — O-nnn", "covered by <ID>" or "not relevant — <reason>". lab_check refuses a step with a missing row. -->

| Step | Line | Result |
|---|---|---|
| 1-shape | U1 | covered by K-02, K-11, A-018 |
| 1-shape | U2 | finding: objection 3 |
| 1-shape | U3 | finding: objection 1d |
| 1-shape | U4 | finding: objection 1b |
| 1-shape | U5 | finding: objections 2 and 1c (VAT covered by Q-16; refunds and consent covered by Q-13, Q-14) |
| 1-shape | U6 | finding: objection 1c |
| 1-shape | U7 | covered by K-07, Q-11 (backup assumption A-015, checked through A-034) |
| 1-shape | U8 | not relevant — the pipeline uses no account, key or token (brief, "Checklist lines marked not relevant"); store and Amazon accounts are outside the pipeline |
| 1-shape | U9 | covered by Q-10, C-06, G-01, G-02, Q-17 |
| 1-shape | U10 | covered by K-01, K-03, C-08 |
| 1-shape | U11 | covered by Q-08, Q-03, K-07 |
| 1-shape | U12 | covered by Q-09 |
| 1-shape | automation 1 | covered by Q-01, A-022 (KDP, Apple artwork); finding: objection 3 for AI labelling outside KDP |
| 1-shape | automation 2 | covered by Q-02, K-03 |
| 1-shape | automation 3 | covered by K-02, K-11, A-018 |
| 1-shape | automation 4 | covered by Q-03 |
| 1-shape | automation 5 | covered by Q-04 |
| 1-shape | automation 6 | covered by Q-05, Q-06, Q-07 |
| 1-shape | automation 7 | covered by Q-08 |
| 1-shape | automation 8 | not relevant — no external service is called (C-01); the video-memory limit is covered by Q-09 |
| 1-shape | automation 9 | not relevant — no account or key in the pipeline (brief line) |
| 1-shape | automation 10 | covered by Q-10 |
| 1-shape | automation 11 | covered by Q-11 |
| 1-shape | digital-product 1 | covered by Q-12, Q-02, K-11 |
| 1-shape | digital-product 2 | covered by Q-01, Q-15, K-01; finding: objection 3 for Shopify and podcast apps (A-026 unverified) |
| 1-shape | digital-product 3 | covered by Q-13 |
| 1-shape | digital-product 4 | covered by Q-14, K-10; finding: objection 1c (withdrawal button) |
| 1-shape | digital-product 5 | covered by Q-16 for the EU; finding: objection 2 (UK, income tax) |
| 1-shape | digital-product 6 | covered by R-011, Q-15 (trim, bleed, cover calculator); finding: objection 1d (identifiers) |
| 1-shape | digital-product 7 | covered by the brief's Shopify file-delivery line and Q-15 |
| 1-shape | digital-product 8 | covered by Q-17, K-09 |
