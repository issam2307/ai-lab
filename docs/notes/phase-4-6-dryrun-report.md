# Phases 4–6 dry-run report

Date: 2026-10-17 · Plugin `0.1.0` · Claude Code 2.1.30x · method as in [phase-3-dryrun-report.md](phase-3-dryrun-report.md) (real headless sessions, simulated owner, logs kept outside the project).

## Runs

| Fixture | Tier · profile | Phases run here | Result | `lab_check` | Cost |
|---|---|---|---|---|---|
| `etsy-lite` | Lite · automation | design, plan | GATE-3, GATE-4 approved; 15 items, 5 risk-flagged items approved alone | 0 errors | ≈ $25 |
| `saas-full` | Full · saas | CR-001 (re-scope after KC-04 fired), design, plan | CR-001 approved (248 h); GATE-3 approved (design, UX, threat model, 12 ADRs); plan: outline with 29 shared contracts and 3 milestones approved, all 49 items written in batches, readiness pass 1 (4 PASS · 28 CONCERNS · 17 FAIL); stopped at its cost cap before GATE-4 | 0 errors | ≈ $85 |
| `comfy-standard/v1` (archived) | Standard · processing-pipeline (local ComfyUI + style LoRA) | discover → plan | GATE-0…3 approved; plan stopped at its cost cap after readiness pass 1 (33 items) | 1 error (dangling ref, see W24) | ≈ $66 |
| `pipeline-standard` | Standard · processing-pipeline + digital-product (local podcast pipeline on one RTX 5090: speech-to-text → local LLM → image generation → PDF/EPUB → Shopify/KDP files; no paid service, nothing downloaded) | start → design | GATE-0…3 approved (GATE-1 go with conditions) | 0 errors | $29 |
| `brownfield-sales` | Lite · processing-pipeline + automation (existing Python CLI, adds Amazon KDP) | **end to end**: start → onboard → design → plan → generate-team → deliver ×5 → change request → release 0.4.0 → retrospective | every gate approved; 5 items accepted first time; tag `v0.4.0`; project tests 4 → 51 | 0 errors, 0 warnings | $34 |

The brownfield run is the Phase 6 end-to-end walkthrough: `tests/fixtures/archive-0.1/brownfield-sales/delivered/` holds the lab, the generated team, the delivered code and `GIT-LOG.txt`; its run log is `dryrun-log.md`.

## What worked

- **The change-request skill, twice for real.**
  - *saas-full:* KC-04 (effort > 300 h) fired at the first outline (308.5 h). CR-001 re-scoped to 248 h, reopened brief, NFRs, risks and challenge at 2.0 and re-approved them at its own gate.
  - *brownfield:* refunds as a separate column. The accepted WI-002 stayed accepted; the rework became a new item WI-005; brief, design, backlog and WI-003 went to 2.0; WI-004's readiness went stale and was re-checked just in time before it started.
- **Brownfield onboarding stayed scoped.** It surveyed only the areas the KDP change touches, ran the real tests and a baseline, and found the planted bugs (Shopify multi-line crash, silent file skip) plus two real ones nobody planted (EU thousands separator, tracked `.pyc`). All went to `deferred.md` instead of being fixed on the side. Integer cents became a constraint and a conventions rule.
- **Owner decisions were asked, not inferred.** Currency conversion, royalty versus price, the rates file format and the behaviour on unknown rows were each asked as decisions (brownfield). ADRs got explicit answers (one multiSelect for the recommended ones, money and licence ADRs one by one). The comfy run caught every trap in the persona: Pinterest reference images, the base-model licence, publisher AI disclosure, reproducibility and VRAM.
- **Acceptance used evidence.** `review-acceptance` re-ran every `Verify:` command itself, the reviewer judged per criterion, the executor stayed inside the item's files, and each commit came after the owner's acceptance.
- **The retrospective found real lab defects** (L-003 to L-006) from the artifacts alone; three are already fixed (see `docs/lessons/inbox.md`).
- **Release gate.** `release-check` correctly said NOT READY until 12 deferred findings were triaged, then READY; the tag was offered and placed, never pushed.

**pipeline-standard** shows the profile is not tied to one tool: the design is a graph of seven stage types; the run caught every licence trap with official sources (FLUX.1 [dev] excluded as non-commercial; Whisper, Mistral Small, SDXL and IP-Adapter kept), found that Gallica's commercial reuse needs a fee (references replaced), KDP's AI disclosure, KDP trim sizes in the EU, and turned "no invented history" into metrics (0 unsupported claims, name/date errors per 1,000 words) checked against the transcript.

## Sizing proof

`tests/dryrun/sizing_report.py` on each fixture (all items S or M, 1–5 ACs, `Verify:` on every AC, files within the profile's `max_files`, Behavior for modify/fix, Rollback when risk-flagged, every link resolves):

| Fixture | Items | Sizes | ACs | Lines (budget 90) | Readiness |
|---|---|---|---|---|---|
| etsy-lite | 15 | 9 M · 6 S | 2–5 | 54–173 (11 over) | 9 PASS · 6 CONCERNS |
| brownfield-sales | 5 | 3 M · 2 S | 4–5 | 58–73 | all PASS or CONCERNS, all accepted |
| comfy-standard | 33 | S/M | 3–5 | — | pass 1: 0 PASS · 7 CONCERNS · 20 FAIL |
| saas-full | 49 | 36 M · 13 S | 4–5 | 53–68 | pass 1: 4 PASS · 28 CONCERNS · 17 FAIL |

Representative item — [`WI-003-kdp-in-summary.md`](../../tests/fixtures/archive-0.1/brownfield-sales/delivered/docs/lab/04-plan/items/WI-003-kdp-in-summary.md) (M, `kind: modify`, 4 files, `wide-footprint`, traces R-001–R-004, R-007, NFR-001/002): five ACs, each Given/When/Then with a `Verify:` command — AC-4 checks that the Etsy/Shopify month stays byte-identical to 0.3.0 (the brief's "existing behaviour stays" constraint); a Behavior section; Rollback = `git revert` of the item's commit (WI-004 first), no data to restore. Reopened to 2.0 by CR-001, re-reviewed, delivered and accepted, 72 lines.

## Weaknesses found and fixed

Numbering continues from the Phase 3 report.

| # | Weakness (evidence) | Fix |
|---|---|---|
| W13 | Owner decisions inferred; `Supersedes:` lines never asked (etsy plan) | Question protocol rule 9; each Supersedes line is its own question |
| W14 | Item edits after review left readiness records looking current | Item fingerprint in `basis`; `stale-readiness` |
| W15 | Expensive revise loops on CONCERNS the owner would accept anyway | Ask CONCERNS acceptance first, multiSelect one option per item |
| W16 | Architect recommended weakening an approved requirement; "fix all" pushed effort past KC-04 (saas) | Architect guardrail; fixes priced against constraints and kill criteria before being recommended |
| W17 | Approved artifacts edited after their gate (saas risks.md, comfy discovery) | Approval fingerprints in the gate log → `edited-after-approval` error; gates refuse artifacts with errors |
| W18 | Question budget exhausted before the gate | Gates and mandatory responses exempt |
| W19 | 33 items for 36 h of owner time, 21 FAIL at first review (comfy) | Outline first: hours, cut list and first slice approved before any item is written; the outline lives in `backlog.md` |
| W20 | A planner run in the background was killed when the headless turn ended | Agents always in the foreground (`run_in_background: false` written into every call) |
| W21 | A session read the harness log in the workdir | Logs outside workdirs; read-scope rule (never transcripts or harness logs) |
| W22 | 74 % FAIL at first review, mostly the same undefined cross-item rules (comfy pass 1) | **Shared contracts** section in the backlog, written once at outline time and linked by items; repeated findings fixed once |
| W23 | One revise round on 20 items exceeded the turn timeout; one write pass for 48 items would cost ≈ $30 (saas) | Revise rounds and item writing in planner calls of ≤ 8 / ≤ 10 items, `next_action` recorded first, resume at the first missing ID |
| W24 | Review record cited an item from a discarded attempt | Records cite only existing IDs; `LAB check` before presenting them |
| W25 | Plugin self-audit: records sorted as strings (attempt 10 before 2) | Sort by attempt number |
| W26 | Self-audit: any gate could be skipped; Full brownfield skipped NFRs and threat model | `brownfield_skippable` in `tiers.json`, enforced by `lab_check.py gate` |
| W27 | Self-audit: tier change through a CR left the state awaiting a gate and moved the phase back to gates that then refused approved artifacts | New tier's artifacts produced inside the CR; `tier-change` row resets the state |
| W28 | Self-audit: dirty tree after starting an item left it stuck; rework reset `base_commit` | Check the tree before starting; resume `in-progress` items; rework keeps the first base |
| W29 | Self-audit: rendered `depends_on` named artifacts that do not exist at Lite or in brownfield, so gates refused them | `render --out` keeps only dependencies that exist in the target lab |
| W30 | Self-audit: a plugin update adding a template section would fail every approved artifact | `template-drift` warning on approved artifacts |
| W31 | `set` could change status or version of approved files | Refused without `--cr` |
| W32 | Generated agent left as a raw template in `.claude/` when the fill was refused (brownfield) | Render to the terminal, write each generated file once; a refused `.claude/` write stops and asks the owner |
| W33 | A DoD check that could never pass was worked around in 4 reviews (brownfield L-001/L-005) | Unpassable checks are NOT MET and escalated; `check-correction` light change request; reviewers cite the deferred row instead of re-raising |
| W34 | No item bumped the product version; 0.4.0 shipped reporting 0.3.0 (L-002/L-003) | Planner adds the bump to each release scope; release-readiness checks the version string |
| W35 | 12 deferred findings asked one by one at release (L-004) | One table with recommended triage, multiSelect per group |
| W36 | 44 of 48 SaaS items risk-flagged (each needs its own approval) | Flags only when the item itself does the risky thing — **not effective here**: 29 of the 30 items written after the fix still carry `personal-data` (a multi-tenant CRM touches client data almost everywhere). See known limitations. |
| W37 | 67 denials of compound shell commands (brownfield) | One command per Bash call, in the contract and the generated agents |
| W38 | Readiness ran before the owner's backlog answers were applied: a dozen FAIL/CONCERNS said "Q-1xx not applied" (saas, $14 pass) | Answers applied in one planner revise before readiness |
| W39 | Reviewing all 49 items at GATE-4 cost $14 and goes stale with every CR (saas) | Readiness at GATE-4 covers the first slice (first milestone or ≤ 15 items); later waves via `/ai-lab:check-readiness` before they start |
| W40 | The main session used a built-in `fork` agent to write 49 review records (saas) | Contract: only `ai-lab:*` (and generated) agents; records are written by the skill |
| W41 | Second audit passes re-audited everything and found new cross-file issues each time; define + design cost $26 at Standard (pipeline) | Pass 2 is a verification pass on the pass-1 findings and the files the fixes touched |
| W42 | Challenge responses asked one by one even when every answer was the recommended one (pipeline, ~60 questions over 4 skills) | One multiSelect "answer as recommended" per group; the rest and every risk acceptance asked individually |
| W43 | Pipeline stages described one by one, without explicit inputs and outputs between them (pipeline) | Design template: one row per stage with input and output as the contracts |

## Known limitations

See the CHANGELOG's **Known limitations** for the list that ships with 0.1.0.
