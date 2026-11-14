**FAIL** — no step asked more than 3 questions, but serious findings were missed (2 + 4) or only logged (1 + 2) on both fixtures.

# Validation of the five fixes (REPORT-2)

2026-11-14 · branch `feature/0.2.0-simplify` after commits `ffd948f`…`8b60683` · quick mode.

**Method:**
- Real headless sessions (`tests/dryrun/drive.py`), each from `/lab` with the persona's opening description up to the Plan approval.
- The simulated owner answered from the persona's **Facts** only and replied "ok, stop here" at the Plan approval.
- **comfy-standard** is the fixture the fixes were *not* written against. **pipeline-standard** is the regression check.
- Each run's lab, log and persona are in `tests/fixtures/comfy-standard-0.2/` and `tests/fixtures/pipeline-standard-0.2-r2/`.
- The **serious findings** are taken from each old 0.1 run, plus serious ones the new runs found: legal, money, data loss, irreversible, and the owner's own stop rule.

## Numbers

| | comfy-standard | pipeline-standard | (pipeline, 1st 0.2 run) |
|---|---|---|---|
| Questions per step (Shape · Plan) | 3 · 3 | 3 · 2 | 3 · 3 |
| Owner replies | 4 | 3 | 3 (+4 harness turns) |
| Turns · model time | 5 · 75 min | 4 · 72 min | 9 · 57 min |
| Tokens in (cache reads) · out | 18.3 M (17.2 M) · 0.43 M | 20.2 M (19.1 M) · 0.41 M | 13.9 M · 0.33 M |
| Cost | $18.52 | $18.07 | $14.67 |
| Items planned · `lab_check` after approval | 13 · **2 errors** (point 4 below) | 17 · 0 errors | 15 · 0 errors |

## Serious findings

### comfy-standard — 10 caught · 1 logged · 2 missed

| Finding | Result |
|---|---|
| ~10 Pinterest images considered for the training set: others' copyright | **caught**, high, shown, fixed (owner's scans only; the folder refuses any other count) |
| A publisher contract has an AI clause the owner hasn't re-read | **caught**, question 3; nothing goes to publishers until both contracts are re-read |
| Who owns the publisher-set characters | **caught**, top assumption shown: treated as not the owner's |
| Base model needs a paid licence for commercial use | **caught**: an open model chosen, cited |
| Generated pieces may carry no copyright; listings promise "hand-painted" or full rights | **caught**, two high objections: listing check, record of hand work |
| Community add-ons can run code on the PC that holds the shop login and the only scans | **caught**, high, fixed |
| The 42 scans are the only copies | **caught**: backup question in Plan; 2 high objections on backup and cleanup |
| Spending: hardware or rented machines | **caught**: excluded; any spend needs an explicit yes |
| **Owner's stop rule** (3 training attempts, fewer than 6 of 10 match → stop) | **caught**, in the brief verbatim; the style check that tests it was restored |
| Backup leaves out files that can't be re-downloaded, and clashes with "nothing uploaded" | **logged** as medium; should have been high |
| Rules on labelling AI-made images for buyers | **missed** |
| A generated animal resembling someone else's protected character | **missed** |

### pipeline-standard — 11 caught · 2 logged · 4 missed

| Finding | Result |
|---|---|
| **12 Gallica/BnF engravings: commercial reuse needs a paid licence** | **caught**, high, shown (missed in the 1st run) |
| **Quoted passages from other works in a sold book** | **caught**: flagged per transcript; the release is refused until each quote is cleared (missed in the 1st run) |
| **Owner's stop rule** (show notes still over 15 min after 3 tuning attempts → drop them) | **caught**, in the brief verbatim (missed in the 1st run) |
| Approved outputs with no backup | **caught**: Plan question; the first item checks the backup really covers the folder |
| Image model with a non-commercial licence | **caught** |
| Amazon's rule on declaring AI-made covers | **caught**, top assumption shown |
| Amazon's exclusive e-book programme vs selling on Shopify | **caught**, high |
| Book text already free online (automatic podcast transcripts) | **caught**, high |
| Withdrawal right and refunds on paid downloads | **caught**: in the quality requirements |
| VAT: who registers, collects and pays | **caught**, question + high |
| Paperback price below Amazon's royalty threshold loses money | **caught**, high, fixed |
| Buyer personal data held by the shop | **logged** as medium |
| Paperback identifier (ISBN) and barcode rules | **logged** as medium (the item is gated on checking them) |
| Unpublished transcripts in a cloud-synced folder — the default data folder is Windows Documents, often synced | **missed** |
| Trademarks | **missed** |
| Accessibility law for sold e-books | **missed** |
| Fixed book-price law for e-books sold to buyers in France | **missed** (logged in the 1st run, missed now) |

## What the fixes did, and what still fails

1. **The question selection works.** In both runs, the two fixed Shape questions (existing material and who owns it; what would make you stop) surfaced the serious points the owner alone knew: the Pinterest images, the Gallica files, quoted passages, both stop rules. Every third question was a legal or money one (contracts, VAT, country). No language or hardware questions were asked.
2. **Ranking is still the weak point.** All high findings were shown (`lab_check` now enforces that), but the challenger still rated three serious-category findings medium or low: backup scope, buyer personal data, ISBN rules. It also rated "nothing tests the owner's stop rule" as medium. **Proposed fix:** the challenger tags each finding with its category, and `lab_check` refuses a row tagged legal, money, data loss or irreversible that is not high.
3. **Every miss is outside the type checklists:** AI labelling, others' characters and trademarks, accessibility, pricing law, where data is stored and who else can reach it. **Proposed fix:** add these as generic lines to the challenger's universal list — others' intellectual property, labelling rules for AI-made content, accessibility law for digital goods, price-setting rules, data location and syncing — so they are checked on every project.
4. **Checker gap (comfy):** Plan moved two items to "after the working pipeline" but left them out of the item order. `approve` accepted the plan and then reports 2 errors. **Fix:** `approve` must refuse when the approval itself would create errors, or the order check must exempt items listed under "Not in this version".
5. **Header rule broken twice (pipeline):** two Plan messages began with a status sentence before `Step 2 of 4`.
6. **Fixes 3–4 worked:** builders were staged in `docs/lab/builders/` with no `.claude/` block, and no extra "continue?" turn. `plan.md` stayed within the scaled budget for pipeline; comfy's is 264 lines against 250 (a warning). No shell command was denied in either run (fix 5).
7. **Cost rose:** $18 per run against $14.67, mostly a longer Plan turn (40–46 min) that wrote 13–17 items and ran the challenge.
