---
id: quality
type: quality
status: approved
version: 1.0
depends_on: [brief, design]
last_updated: 2026-10-17
---

# Definition of Ready and Definition of Done — salesbook

## Definition of Ready
<!-- The base is fixed: the sizing rules. Add only project-specific conditions. -->
A work item is ready when it passes every rule in `${CLAUDE_PLUGIN_ROOT}/rules/sizing.md` and the readiness review returns PASS. Project additions:

| # | Condition | Why |
|---|---|---|
| R1 | An item that groups or keys KDP sales (`channel_of`, `product_key`) starts only once Q-006 is answered in the backlog's Planning decisions | The design leaves both seams open for the owner ([design](../03-design/design.md#kdp-importer)); an executor must not pick a grouping |
| R2 | An item that applies the unknown-row policy in the CLI starts only once Q-007 is answered in the backlog's Planning decisions | ADR-0003 allows fail or report; the choice is the owner's ([ADR-0003](../decisions/ADR-0003-unknown-kdp-rows.md#consequences)) |

## Definition of Done
<!-- Base lines first, then profile DoD additions, then lines derived from NFRs (cite NFR IDs). Every line must be checkable with evidence. -->
| # | Criterion | Evidence expected | Source |
|---|---|---|---|
| D1 | Every acceptance criterion is MET with evidence | evidence file per AC | base |
| D2 | All verification commands pass | command output in evidence | base |
| D3 | No change outside the item's listed files without a recorded reason | diff | base |
| D4 | Out-of-scope findings logged in deferred.md | deferred.md rows | base |
| D5 | Run is reproducible: the test command and the Python version (`python3 --version`) are recorded; fixtures and test `rates.csv` are committed. There is no model, seed or workflow file ([design](../03-design/design.md#models-and-assets)) | evidence file: command, interpreter version, fixture paths | processing-pipeline |
| D6 | Output checked against the reference set: for items that change the summary, the expected TSV or totals (M-01: 13 units, 7647 revenue cents, 3116 royalty cents for the test rates) are asserted by a test | test output naming the assertion | processing-pipeline, M-01 |
| D7 | A sample output is attached: `python3 -m salesbook summary --month 2026-09 <fixture folder>` stdout for items that change the CLI output | stdout pasted in the evidence file | processing-pipeline |
| D8 | No library, dataset or package added without a recorded source and licence; stdlib only | diff: no manifest, no non-stdlib import | processing-pipeline, NFR-003 |
| D9 | Idempotent: the run is read-only, so a second run over the same folder prints identical stdout ([design](../03-design/design.md#idempotency-and-retries)) | two runs' stdout identical, for items that change the CLI output | automation |
| D10 | Dry-run: every run is a dry run (read-only, no side effect); no separate mode is added ([design](../03-design/design.md#idempotency-and-retries)) | diff: no file written by the code | automation |
| D11 | Failure path tested: a failing run (missing rate, unknown row under Q-007 = fail, malformed rates file) exits 1, writes one message to stderr and nothing to stdout; there is no alerting ([design](../03-design/design.md#kill-switch-and-alerting)) | test output, for items that add a failure path | automation, R-006, R-007 |
| D12 | Platform terms: n/a — the KDP report is the owner's own file read locally, no API ([design](../03-design/design.md#integrations)) | — (no evidence needed unless an item adds a network call, which D8 forbids) | automation |
| D13 | Converted KDP amounts equal hand-computed EUR cents exactly, with one `ROUND_HALF_UP` per sale per measure | unit test with the half-up case (970 / 0.80 → 1213) | NFR-001 |
| D14 | `python3 -m unittest discover -s tests` passes and the 4 existing tests in `tests/test_salesbook.py` are unchanged | test output + `git diff --stat v0.3.0 -- tests/test_salesbook.py` showing no change to the existing test methods | NFR-002, C-05 |
| D15 | Months with only Etsy and Shopify sales print byte-identical output to 0.3.0 | golden test over `tests/data` | C-01, C-02, RISK-004 |
| D16 | No `__pycache__/*.pyc` file committed with the item | `git diff --name-only v0.3.0 HEAD -- '*.pyc'` prints nothing | conventions |
