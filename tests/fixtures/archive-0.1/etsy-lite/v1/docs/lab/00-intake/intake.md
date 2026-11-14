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
| Mode | greenfield | Repo contains only `.git`; no commits, no source files or manifests (checked 2026-10-16). |
| Profiles | automation | Automates one e-commerce process step (Etsy listing generation): product folder in, draft listing out. Owner confirmed (Q-001). |
| Tier | lite | Internal single-user tool; output is a draft the owner reviews and pastes (reversible); no money movement; no personal data of others; small scope. Owner confirmed (Q-002). |

## Tier rationale
<!-- Which of these apply: handles money · personal data · customers at scale · regulated domain · irreversible actions · >1 month of work. Any of the first four → Full. -->
No Full criterion applies. There is **no money** (no pricing, payments or refunds), **no personal data of others** (the tool reads only the owner's product folders, not customer or order data), **no scale** (the owner is the only user), **no regulated domain**, and **nothing irreversible** (it drafts text only and never publishes to Etsy). The owner calls it a "small tool", so it should take two weeks of work or less. All Lite criteria hold, so the tier is **Lite**.

## Owner answers

| ID | Question | Answer | Date |
|---|---|---|---|
| Q-001 | Which project profile(s) apply? | automation only | 2026-10-16 |
| Q-002 | Which rigor tier? | Lite | 2026-10-16 |
| Q-003 | Project slug? | papernest-listing-drafter | 2026-10-16 |

## Known constraints
<!-- optional -->
<!-- Deadlines, budget, platforms already chosen, things the owner said are non-negotiable. -->
- Platform: Etsy. Products are printable planners and worksheets delivered as PDF downloads.
- Each listing needs a title, 13 tags and a description, plus an order for the mockup images.
- Baseline effort is about 45 minutes per listing (owner's estimate).
- The owner stays in the loop: the tool drafts and the owner reviews and pastes. It does not publish automatically.
- Input is a product folder. Its contents and structure are not yet described; discovery will cover them.
