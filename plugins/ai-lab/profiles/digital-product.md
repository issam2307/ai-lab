---
name: digital-product
label: Digital product
user_word: buyer
item_word: deliverable
max_files: 6
size_guide: "one sellable or deliverable asset, or one set of variants of the same asset, produced and checked"
builder_roles: [asset-builder]
verification_types: [qa-checklist, format-validation, manual-check]
---

# Profile: Digital product

Products made as files and sold or given away: printables, templates and presets, e-books and print-on-demand books, designs for printed goods, courses and content packs. Sold through marketplaces, an own store, or licensing deals.

## Shape prompts
Sources of assumptions, answered from the description, the repository or a lookup. Never asked as a list: only the questions of `rules/interaction.md` §3 reach the owner.
- Who buys it, through which channels, at what price? Which channel matters most?
- What does the buyer do with it in the first 10 minutes, and which tool or device do they need?
- Formats, sizes and variants per product and per channel? How many products in the first version?
- Why would a buyer pick it over the best 3 offers in the same niche?
- Licence for buyers (personal or commercial use)? Which third-party assets go into it?

## Checklist
Every line is covered in the brief (a quality requirement, a constraint, a risk) or marked "not relevant — <reason>". The challenger answers each line by its number, as `<type> <n>` (`rules/interaction.md` §5.5).
1. Rights to every embedded asset (fonts, images, icons, AI-generated content) for resale on each channel.
2. Each channel's content and listing rules, including disclosure of AI-generated content where required (cite the channel's policy page).
3. Buyer licence text; refund policy consistent with each channel.
4. Consumer law for digital goods where the buyers live.
5. Sales tax or VAT: who collects it, the platform or the seller.
6. Print products: identifiers, metadata, trim size, bleed and cover dimensions from the printer's own calculator.
7. File delivery: size limits, link expiry, access after purchase, per-channel file requirements.
8. Fees and royalties per channel, so the price covers them.

## Plan sections
How each asset is produced · Formats, sizes and variants per channel · Licences and attribution · Packaging and delivery per channel · Listing content (title, description, keywords, preview images).

## Builder roles
- `asset-builder` — every item: source files, exports, variants per channel, listing content.

## Done additions
- The asset opens correctly in the target tool and passes its checklist; each channel's file checks pass.
- Every third-party element has a recorded licence that allows resale.
- Preview images and listing text match what is delivered.

## Known pitfalls
- Fonts licensed for personal use embedded in a commercial product.
- Listings that promise more than the file delivers, leading to refunds and account flags.
- One master file reused across channels whose technical requirements differ.
