---
id: intake
type: intake
status: approved
version: 1.0
depends_on: []
last_updated: 2026-10-16
---

# Intake — PaperNest Listing Drafter

## Description
<!-- The owner's raw description, verbatim or lightly cleaned. Do not interpret yet. -->
"I run an Etsy shop, PaperNest Studio, that sells printable planners and worksheets as PDF downloads. Each new product means writing a title, 13 tags and a description, and ordering the mockup images. That takes me about 45 minutes per listing. I want a small tool that reads a product folder and drafts the listing text for me so I just review and paste it."

## Classification

| Field | Value | Why |
|---|---|---|
| Mode | greenfield | Repo has no commits and no files outside `.git/` (no source, manifests or docs) — checked 2026-10-16 |
| Profiles | automation | Automates one step of an e-commerce shop (listing generation); owner chose automation only on 2026-10-16 |
| Tier | lite | Owner-only tool; drafts text the owner reviews and pastes (reversible); no money, no third-party personal data, not regulated, small scope |

## Tier rationale
<!-- Which of these apply: handles money · personal data · customers at scale · regulated domain · irreversible actions · >1 month of work. Any of the first four → Full. -->
No Full criterion fires: the tool moves no money and sets no prices, handles no personal data of other people (it reads the owner's own product folders), has a single user (the owner), sits in no regulated domain, and takes no irreversible action (output is a draft the owner reviews and pastes into Etsy by hand). All Lite criteria fire: internal and small, reversible, no personal data of others, no money movement, expected to be about two weeks of work or less. Owner confirmed Lite on 2026-10-16.

## Known constraints
<!-- optional -->
<!-- Deadlines, budget, platforms already chosen, things the owner said are non-negotiable. -->
- Platform: Etsy (shop "PaperNest Studio"); products are printable planners and worksheets sold as PDF downloads.
- Each listing needs a title, exactly 13 tags, a description, and an ordering of the mockup images.
- Input is a product folder; output is draft listing text the owner reviews and pastes manually (human in the loop; no publishing to Etsy stated).
- Baseline effort: about 45 minutes per listing today.
