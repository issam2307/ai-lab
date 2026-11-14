---
id: WI-015
type: item
status: approved
version: 1.0
depends_on: [plan]
last_updated: 2026-11-14
type_profile: digital-product
traces: [Q-13]
kind: new
execution: todo
risk_flags: []
files: [<data_root>/book/terms.md]
size: S
hours: 1
---

# WI-015: Write the pre-order sales terms before the announcement

## Goal
Before the first Shopify pre-order is announced in December 2026, the EU VAT and withdrawal-right facts are checked at their official sources, and `<data_root>/book/terms.md` holds the refund policy, the checkout consent wording and a checklist of the Shopify settings the owner applies by hand.

## Context
- [plan § Book formats and packaging per channel](../plan.md#book-formats-and-packaging-per-channel) — "Pre-order terms" bullet: Shopify pre-orders take payment up front, so the VAT setting (A-025), the checkout consent that ends the withdrawal right (A-029) and the refund policy are settled before the December announcement (O-018, A-067).
- [plan § Shared rules](../plan.md#shared-rules) — rows Book quarter folder (`book/terms.md` is store-wide, not per quarter; WI-014 reuses it) and Owner-only actions (the tool and builders never change store or tax settings).
- [plan § How it is checked](../plan.md#how-it-is-checked) — row "Q-13 pre-order terms (O-018)".
- [assumptions](../assumptions.md#unverified-outside-facts) — A-025 (EU B2C digital VAT from the first euro via OSS; KDP collects VAT on its own sales; the owner's country of establishment is unknown, so the owner states it first) and A-029 (withdrawal right lost on downloads only with consent to immediate delivery; Directive 2011/83/EU).
- [brief § Risks](../brief.md#risks) — K-07 (VAT through Shopify's tax settings and OSS) and K-08 (consent wording and refund policy). Q-13: the refund policy is consistent with each channel.
- Not book work: A-058 (book items wait for the 31 January 2027 stop-if check) does not apply, because pre-orders are paid before that date. It depends on no code and may run in any session before the announcement, assumed on or after 12 December ([A-070](../assumptions.md#assumptions)). The text is in French, the buyers' language (A-008, A-009).

## Acceptance criteria
### AC-1: Both facts are checked at their sources
- Given A-025 and A-029 marked `unverified` and the owner's country of establishment
- When each is looked up at its official source (EU VAT OSS pages, Directive 2011/83/EU and its national transposition, Shopify's tax and checkout help)
- Then each row is set to `verified` or `wrong` with its URL and date, including how the withdrawal rule applies to a pre-order paid now and delivered at release
- Verify: the A-025 and A-029 rows in `docs/lab/assumptions.md` with their URLs (qa-checklist)

### AC-2: Refund policy and consent wording
- Given the verified facts
- When `<data_root>/book/terms.md` is written
- Then it holds the dated refund policy (pre-order cancellation before release, and after delivery) and the checkout consent wording, each matching the verified rule and citing its source, and promising no release date beyond what the owner announces
- Verify: the owner reads `terms.md` and approves it (manual-check)

### AC-3: The owner's settings checklist
- Given the verified VAT and consent facts
- When the settings section of `terms.md` is written
- Then it lists each Shopify setting the owner changes by hand (VAT collection per A-025, the checkout consent, where the refund policy shows) as `- [ ] <setting> — done on:`. The builder changes no store or tax setting
- Verify: read the section (qa-checklist); the owner ticks each line

### AC-4: Ready before the announcement
- Given the date of the first pre-order announcement
- When the item closes
- Then `terms.md` is dated before it and the owner confirms every settings line is applied
- Verify: the date in `terms.md` against the announcement date, and the owner's confirmation, in the evidence (manual-check)

## Files
- `<data_root>/book/terms.md` — refund policy, checkout consent wording, the owner's Shopify settings checklist

## Behaviour
<!-- optional -->

## Asset specification
<!-- optional -->
- Format: one Markdown file in French, store-wide (not per quarter).
- Channel: Shopify only; KDP collects VAT on its own sales (K-07, A-025).
- Licence constraints: none; the buyer licence line is WI-012's.
- Checklist: A-025 and A-029 verified · refund policy · consent wording · settings ticked by the owner · dated before the announcement.

## Out of scope
- Changing any Shopify setting, creating the pre-order product or page (the owner's, A-058).
- Prices; the buyer licence line (WI-012); the download package (WI-014).
- Filling a gap the official sources leave open: it goes to the owner as an open question, not into the terms as a guess.

## Verification
1. A-025 and A-029 show `verified` (or `wrong`, with the owner told) with URLs.
2. The owner approves `terms.md` and ticks the settings lines.
3. `terms.md` is dated before the first pre-order announcement.

## Rollback
<!-- optional -->
Nothing is published by this item; the owner applies the settings. If the terms prove wrong after the owner applied them, the owner edits the policy and settings in Shopify admin (minutes). The correction is a new dated version of `terms.md`, and the earlier text stays in an "Earlier versions" section, so what each pre-order buyer saw stays on record.
