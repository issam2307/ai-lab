---
id: quality
type: quality
status: approved
version: 1.0
depends_on: [brief, design]
last_updated: 2026-10-17
---

# Definition of Ready and Definition of Done — PaperNest Listing Drafter

## Definition of Ready
<!-- The base is fixed: the sizing rules. Add only project-specific conditions. -->
A work item is ready when it passes every rule in `${CLAUDE_PLUGIN_ROOT}/rules/sizing.md` and the readiness review returns PASS. Project additions:

| # | Condition | Why |
|---|---|---|
| R1 | Before the first build item starts: the C-10 Etsy Writing Assistant trial is done and its result recorded in the backlog's Planning decisions (review > 9 min, or feature unavailable). A result ≤ 9 min stops the build for a change request | C-10 (brief) makes the trial a precondition of the build |
| R2 | Before the item that writes the Etsy limits into `etsy_rules.py` (WI-008) starts: the owner has re-read the two cited Etsy Help pages (tags; create a listing) and the limits are recorded with the reading date — 13 tags, tag ≤ 20 chars, allowed characters (incl. non-ASCII letters), title ≤ 140 and any extra title rule, how the form treats a bad tag, 12 tags or a comma paste | C-09: the rules are hard-coded and must be re-verified; direct fetch of help.etsy.com returns 403 (2026-10-17), so only the owner can read them |
| R3 | Before any item with a live run (real API call) starts: `ANTHROPIC_API_KEY` set in the owner's shell, `eur_per_usd` entered in config, the Console spend limit set to `20 / eur_per_usd` USD, and the style file carries the `=== TEMPLATE ===` markers and `# ` headings | Design [Operability](../03-design/design.md#operability) one-time owner steps; NFR-003 hard limit; Q-023 |
| R4 | Before WI-001 starts: the owner names the paths of the 3 tag-pilot product folders (KC-01 products) under `/mnt/c/`, recorded in the backlog's Planning decisions | Q-029: the pilot folders are the tag-pilot products; their paths are not known yet. WI-001, WI-002 and WI-013 measure on them |
| R5 | Before WI-005 (the first item that writes to `data_dir`) starts: the owner confirms that a backup covers the product folders and `data_dir`, recorded in the backlog's Planning decisions. No backup → NFR-007 goes to `/ai-lab:change-request` | NFR-007; Q-031: no backup existed at plan. The owner sets up OneDrive sync of the shop folder before the build and confirms it here (Supersedes line in the backlog) |

## Definition of Done
<!-- Base lines first, then profile DoD additions, then lines derived from NFRs (cite NFR IDs). Every line must be checkable with evidence. -->
| # | Criterion | Evidence expected | Source |
|---|---|---|---|
| D1 | Every acceptance criterion is MET with evidence | evidence file per AC | base |
| D2 | All verification commands pass | command output in evidence | base |
| D3 | No change outside the item's listed files without a recorded reason | diff | base |
| D4 | Out-of-scope findings logged in deferred.md | deferred.md rows | base |
| D5 | The step is idempotent: a re-run creates a new draft file and one new log row, never overwrites or duplicates anything else | pytest output of the re-run test | automation profile |
| D6 | `--dry-run` exists for the step's path and was executed; the `runs.csv` rows of that run are attached | dry-run command output + run-log excerpt | automation profile |
| D7 | Failure path tested: the error message is printed with the right exit code and no partial side effect is left (no draft file, no `.part` file). There is no alerting: nothing is scheduled (design [Kill switch and alerting](../03-design/design.md#kill-switch-and-alerting)) | pytest output of the failure tests | automation profile, adapted |
| D8 | Every platform-terms rule the item touches is cited by its NFR ID in the item's evidence (NFR-001, NFR-002) | evidence note | automation profile |
| D9 | NFR-001: no outbound host other than the Anthropic API; no Etsy call, no other HTTP library imported | The two [D9 searches](#d9-searches) print nothing, plus an import review note. The SDK's own HTTP client (`httpx2`) is used only through `anthropic` | NFR-001 |
| D10 | NFR-002: checker unit tests cover 12 and 14 tags, a 21-char tag, a leading hyphen, a comma inside a tag, a duplicate tag and a 141-char title, and all pass | pytest report | NFR-002 |
| D11 | NFR-003: per-draft tokens and cost recorded for the 3 pilot folders; cost per draft × 20 ≤ €20 and the €15 guard tested at €14.99 / €15.00 | pilot table + pytest report | NFR-003 |
| D12 | NFR-004: the API key never appears in the repo, drafts or logs | `git grep -n "sk-ant-"` empty; `.gitignore` lists `.env`, `*.csv`, `draft-*.txt`, `config.toml`; `runs.csv` and a draft inspected | NFR-004 |
| D13 | NFR-005: provider error, timeout, refusal, `max_tokens`, bad JSON and missing notes.txt each exit cleanly with no new draft and an existing draft byte-identical | pytest report | NFR-005 |
| D14 | NFR-006: one draft ≤ 2 min wall-clock on the largest pilot folder | timing in the pilot table | NFR-006 |
| D15 | NFR-007: `data_dir` and the product folders sit in a location the owner confirms is backed up | owner confirmation recorded under Q-031 in the backlog before WI-005 starts (DoR R5) | NFR-007 |

### D9 searches
Run from the repo root, over `drafter/` only, because the tests may build SDK error objects with `httpx2`. Copy these lines exactly; both must print nothing.

```
git grep -nE "^[[:space:]]*(import|from)[[:space:]]+(requests|httpx2?|urllib3?|aiohttp)([[:space:].]|$)" -- drafter/
git grep -ni "etsy\.com" -- drafter/
```
