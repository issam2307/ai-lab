---
id: WI-015
type: item
status: approved
version: 1.0
depends_on: [plan, WI-011]
last_updated: 2026-11-14
type_profile: digital-product
traces: [Q-12, Q-10]
kind: new
execution: todo
risk_flags: []
files: [checklists/listing-check.md]
size: S
hours: 2
---

# WI-015: Write the listing check for AI-assisted listings

## Goal
The owner has one listing check to fill and sign for each AI-assisted listing before it goes live, starting with the law check (A-020). A piece whose check is not signed is not listed; every `wcp finish` already says so (WI-011).

## Context
- [plan § Owner approvals, delivery and listing](../plan.md#owner-approvals-delivery-and-listing): `checklists/listing-check.md`, filled once per listing as `listings/<final-id>-v<nnn>.md`; built straight after finishing (O-019); the "Not for sale yet" line; a check stays unsigned until the countries are entered; upload stays manual.
- [plan § How it is checked](../plan.md#how-it-is-checked): rows Q-10 and Q-12. [Done rules](../plan.md#done-rules): DONE-10.
- [brief § Quality requirements](../brief.md#quality-requirements): Q-10 and Q-12 wording. [brief § Risks](../brief.md#risks): K-01, K-02, K-07, K-10.
- [plan § Shared rules](../plan.md#shared-rules): rows Final version folder (`shopify/`), Run log (`exported` lines), Repository layout (`checklists/`), No image viewing.
- [assumptions § Unverified outside facts](../assumptions.md#unverified-outside-facts): A-016 (Shopify has no AI disclosure rule, verified), A-020 (law, unverified; the owner answered "I don't know", so line 1 stays open). [Assumptions](../assumptions.md#assumptions): A-015 (Shopify only), A-024 (existing wording), A-032 (SDXL use limits), A-060 (where a filled check lives).

## Acceptance criteria
### AC-1: The check covers every listing risk
- Given the brief's Q-10 and Q-12 and the profile's channel lines
- When `checklists/listing-check.md` is written
- Then it has, in this order: (1) the law gate: the owner's country and the buyers' main countries, the rule found and its source, or "stop, do not list"; (2) the final ID, version and each `shopify/` file with its size and hash; (3) wording claims no hand-painting and no original painting; (4) the AI-assisted disclosure decision and its reason (Q-10); (5) the buyer licence grants no right the owner may not hold (K-02); (6) previews and listed sizes match the delivered files; (7) not a publisher set or publisher character (K-01, K-10); (8) the SDXL use limits (A-032); (9) the owner's sign-off with the date.
- Verify: a qa-checklist review of the file against this list, line by line, in the evidence

### AC-2: Mechanical lines match the files
- Given the first real final from WI-011
- When the builder copies the check to `listings/<final-id>-v<nnn>.md` and fills line 2 only
- Then every file name, pixel size and hash equals its `exported` run-log line and the file's `sha256sum`. Lines 1 and 3–9 stay blank for the owner.
- Verify: `sha256sum ~/watercolor-data/finals/<final-id>/v<nnn>/shopify/*` against line 2 and the run log

### AC-3: The finish line points at this check
- Given the "Not for sale yet" line that `wcp finish` printed for that final
- When it is compared with the filled copy from AC-2
- Then the path it names is exactly that file's path from the data root
- Verify: the finish output (or the last `finish-<nn>-report.md`) next to the file's path, in the evidence

## Files
- `checklists/listing-check.md`: the template, 9 numbered lines with blanks

## Behaviour
<!-- optional -->

## Asset specification
- Format: a Markdown checklist, one numbered line per check with a blank to fill; no tool needed to fill it.
- Channel: Shopify listings only (A-015). One filled copy per listing, kept as `listings/<final-id>-v<nnn>.md` in the data root (A-060), so it is backed up as a hand-edited file (WI-007) and never committed.
- Licence lines: name only what the licence table already records; add no new legal claim.
- Checklist lines: the 9 in AC-1. Line 1 stays unanswered until the owner records the law (A-020 is unverified). An unsigned check means the listing does not go live.

## Out of scope
- Filling lines 1 and 3–9, signing, and the upload: all the owner's. Looking up the law before the owner names the countries. Listing text, mockups or previews (brief "Not now"). The version bump (WI-016).

## Verification
1. Review `checklists/listing-check.md` against AC-1.
2. Copy it for the first final and fill line 2; compare with `sha256sum` and the run log.
3. Compare the finish output's "Not for sale yet" path with the filled copy.
