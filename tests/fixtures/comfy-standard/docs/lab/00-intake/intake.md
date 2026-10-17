---
id: intake
type: intake
status: approved
version: 1.0
depends_on: []
last_updated: 2026-10-17
---

# Intake — watercolor-lora-pipeline

## Description
<!-- The owner's raw description, verbatim or lightly cleaned. Do not interpret yet. -->
"I paint watercolor animals and sell printable nursery wall art on my Shopify store, and I license illustration sets to two small children's-book publishers. I want a ComfyUI pipeline on my own PC that generates new illustrations in my style — a LoRA trained on my paintings — keeps the same character consistent across a set, and upscales the result to print size. I'd go from about 8 to 30 new illustrations a month."

Why now (inferred, not contradicted by the owner): the target output (~30 illustrations/month) is beyond what the owner paints by hand today (~8/month).

## Classification

| Field | Value | Why |
|---|---|---|
| Mode | greenfield | Repo contains only `.git/`; `git log` reports no commits; no source, manifests or ComfyUI workflow JSON found (2026-10-17). |
| Profiles | processing-pipeline | ComfyUI workflow + style-LoRA training + character consistency + upscaling. Owner excluded automation (no automatic Shopify posting), saas (no web app) and digital-product (Q-001, 2026-10-17). |
| Tier | standard | No money handling, no third-party personal data, no customers at scale, no regulated domain, no costly irreversible actions → not Full. Lite excluded: likely > 2 weeks of work and outputs are commercially licensed to publishers under contract. Owner chose Standard (Q-002, 2026-10-17). |

## Tier rationale
<!-- Which of these apply: handles money · personal data · customers at scale · regulated domain · irreversible actions · >1 month of work. Any of the first four → Full. -->
No Full criterion fired: no money handling (sales happen on Shopify and through publisher contracts, outside this pipeline), no personal data of others (training data = the owner's own paintings), no customers at scale (one user, local PC), no regulated domain, no costly irreversible actions (nothing is published automatically). Not Lite: LoRA training + character consistency + print upscaling is likely > 2 weeks of work, and outputs are licensed commercially to publishers.
Owner (Q-002): "Standard — because publishers and contracts are involved, I want the Standard level of rigor, not the lightest one."

## Known constraints
<!-- optional -->
<!-- Deadlines, budget, platforms already chosen, things the owner said are non-negotiable. -->
- Runs locally on the owner's own PC, in ComfyUI.
- Style comes from a LoRA trained on the owner's own watercolor paintings.
- Same character must stay consistent across an illustration set.
- Output upscaled to print size (nursery wall-art printables; publisher illustration sets).
- Volume target: from ~8 to ~30 new illustrations per month.
- Out of scope (owner, Q-001): automatic posting to Shopify; any web app.
- Outputs are used commercially: sold as printables on Shopify and licensed to two children's-book publishers.

## Questions log

| ID | Date | Question | Answer |
|---|---|---|---|
| Q-001 | 2026-10-17 | Which project profile(s)? | "processing-pipeline only — I don't want automatic posting to Shopify or a web app." |
| Q-002 | 2026-10-17 | Which rigor tier? | "Standard — because publishers and contracts are involved, I want the Standard level of rigor, not the lightest one." |
| Q-003 | 2026-10-17 | Project slug? | "watercolor-lora-pipeline." |
