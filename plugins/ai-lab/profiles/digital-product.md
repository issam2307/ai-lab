---
name: digital-product
unit_of_work: deliverable asset
max_files: 6
size_guide: "one sellable/deliverable asset or one variant set of the same asset, produced and QA'd"
ux: false
executor_roles: [asset-producer]
verifier_role: qa-reviewer
verification_types: [qa-checklist, format-validation, manual-check]
---

# Profile: digital-product

Products made as files and sold through one or more channels: printables, templates and presets; e-books and print-on-demand books (Amazon KDP, IngramSpark, Lulu); print-on-demand designs (Printful, Redbubble, Merch on Demand); courses and content packs. Channels: marketplaces (Etsy, Amazon, Gumroad, Creative Market), own stores (Shopify, WooCommerce) and publisher or licensing deals.

## Discovery prompts
- Who buys it, through which channels, at what price point? Which channel matters most?
- What does the buyer do with it in the first 10 minutes? What tool or device must they own (Canva, Notion, Excel, an e-reader, a printer)?
- Formats, sizes and variants per product and per channel (a PDF download, an EPUB, a print-ready interior and cover, a mockup set)? How many products in the first release?
- What makes it better than the top 3 offers in the same niche on the main channel?
- Licensing for buyers (personal / commercial use)? Third-party assets (fonts, images, AI-generated content) and their licences?

## NFR & compliance checklist
- Rights to every embedded asset (fonts, stock images, icons, AI-generated content) for resale on each channel.
- Channel content and listing rules, including AI-generated content disclosure where a channel requires it (cite each channel's policy page).
- Buyer licence text; refund policy consistent with each channel's rules.
- Consumer law for digital goods (EU withdrawal-right waiver at checkout where applicable).
- VAT/sales tax on digital goods (who collects: platform or seller).
- Book-specific where relevant: ISBN or platform identifier, metadata, print specifications (trim size, bleed, cover dimensions from the printer's calculator).
- File delivery: size limits, link expiry, access after purchase; per-channel file requirements.
- Fees and royalties per channel, so pricing covers them.

## Design sections
Asset production pipeline · Formats, dimensions and variants per channel · Licensing and attribution · Packaging and delivery per channel · Listing content (title, description, keywords, preview images).

## Executor roles
- `asset-producer` — every item: source files, exports, variants per channel, listing content.
- `qa-reviewer` (verifier, Standard/Full) — after the producer: runs the QA checklist and channel file checks, verifies licences and preview/listing accuracy; never edits the assets.

## DoD additions
- Asset opens correctly in the target tool(s) and passes the QA checklist; channel-specific file checks pass (e.g. a print previewer, an e-book validator).
- Every third-party element has a recorded licence allowing resale.
- Preview images and listing text match the delivered asset.

## Known pitfalls
- Fonts licensed for personal use embedded in commercial products.
- Listings promising features the file does not have → refunds and account flags.
- One master file reused across channels whose technical requirements differ (bleed, resolution, format).
