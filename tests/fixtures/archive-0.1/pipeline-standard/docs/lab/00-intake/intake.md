---
id: intake
type: intake
status: approved
version: 1.0
depends_on: []
last_updated: 2026-10-17
---

# Intake — podcast-pipeline

## Description
<!-- The owner's raw description, verbatim or lightly cleaned. Do not interpret yet. -->
I make a solo French-history podcast, about 4 episodes a month, 45–60 minutes each. I want a pipeline on my own PC that takes each finished episode's audio and produces a clean transcript, chapter markers and show notes, one cover illustration per episode in a consistent engraving style, and every quarter a printable PDF booklet and an EPUB of the transcripts that I sell on my Shopify store and on Amazon KDP. Everything should run locally on my GPU — I don't want to pay for any API.

## Classification

| Field | Value | Why |
|---|---|---|
| Mode | greenfield | Repository holds one commit (`690072c init`, empty tree) and no files outside `.git/` — no source, manifests or workflow exports. |
| Profiles | processing-pipeline, digital-product | Core is a local GPU pipeline (audio → transcript, chapters, show notes; image generation for covers; PDF/EPUB generation); the quarterly booklet and EPUB are sold products on Shopify and Amazon KDP. Owner excluded automation ("I upload to Shopify/KDP by hand") and saas (2026-10-17). |
| Tier | standard | No Full criterion fired: no money handled by the pipeline (Shopify and KDP take payments), no personal data of others (solo show), no customers at scale, not a regulated domain, no high-cost irreversible actions. Lite does not fit: outputs are sold publicly and the scope exceeds ~two weeks. Owner confirmed Standard (2026-10-17). |

## Tier rationale
<!-- Which of these apply: handles money · personal data · customers at scale · regulated domain · irreversible actions · >1 month of work. Any of the first four → Full. -->
- **Handles money:** no — sales happen on Shopify and Amazon KDP; the pipeline produces files and never charges, refunds or prices anything.
- **Personal data of others:** no — solo podcast; only the owner's own voice and content.
- **Customers at scale:** no — a niche podcast's paying readers, served through third-party stores.
- **Regulated domain:** no.
- **Irreversible actions:** no — the owner uploads by hand; KDP/Shopify listings can be edited or withdrawn.
- **Size:** beyond Lite's ~two weeks — five output types per episode/quarter, a consistent illustration style, print-ready PDF and valid EPUB for two channels.
- **Owner's reason for Standard:** "I want the history to be right, not the lightest level" — transcript and show-notes accuracy on historical content is a quality concern for discovery and definition.

## Known constraints
<!-- optional -->
<!-- Deadlines, budget, platforms already chosen, things the owner said are non-negotiable. -->
- Everything runs locally on the owner's own PC and GPU — no paid APIs.
- Volume: about 4 episodes a month, 45–60 minutes of audio each.
- Input is the finished episode audio (editing is out of the pipeline).
- Per-episode outputs: clean transcript, chapter markers, show notes, one cover illustration in a consistent engraving style.
- Quarterly outputs: printable PDF booklet and EPUB of the transcripts, sold on the owner's Shopify store and on Amazon KDP.
- Publishing to Shopify and KDP stays manual (owner uploads by hand).
- Historical accuracy of the text outputs matters to the owner.
