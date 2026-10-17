# Artifact contract

Single reference for the format of everything AI LAB writes in a target project. `scripts/lab_check.py` enforces it; skills and agents cite it instead of restating it.

## 1. Layout (target project)

```
docs/lab/
├── state.md                     type: state     — phase, tier, profiles, next action, gate log
├── risks.md                     type: risks     — RISK-nnn register (Standard/Full; Lite keeps risks in brief)
├── deferred.md                  type: log       — out-of-scope findings awaiting triage
├── lessons.md                   type: log       — retrospective lessons
├── 00-intake/intake.md          type: intake
├── 00-intake/onboarding.md      type: onboarding (brownfield)
├── 01-discovery/discovery.md    type: discovery
├── 01-discovery/challenge.md    type: challenge (Standard/Full)
├── 02-definition/brief.md       type: brief
├── 02-definition/nfr.md         type: nfr (Standard/Full)
├── 03-design/design.md          type: design
├── 03-design/ux.md              type: ux (profiles with ux: true)
├── 03-design/threat-model.md    type: threat-model (Full)
├── decisions/ADR-nnnn-<slug>.md type: adr
├── 04-plan/quality.md           type: quality   — DoR + DoD
├── 04-plan/backlog.md           type: backlog (Lite: order + coverage)
├── 04-plan/items/WI-nnn-<slug>.md type: work-item
├── 05-enablement/conventions.md type: conventions
├── changes/CR-nnn-<slug>.md     type: change-request
├── reviews/<subject>-<kind>-<n>.md  type: review   (record)
├── evidence/<WI>-<n>.md         type: evidence (record)
└── 07-delivery/release-<version>.md type: release · retro-<n>.md type: retro
```

Required files per phase and tier: `rules/tiers.json`.

## 2. Front-matter

Every file starts with a YAML front-matter block. Only this YAML subset is allowed: `key: value`, inline lists `[a, b]`, quoted strings. No nesting, no multi-line values.

**Lifecycle artifacts** (every type except `state`, `log`, `review`, `evidence`):

| Key | Rule |
|---|---|
| `id` | Stable, unique. File-level IDs: lowercase type name for singletons (`brief`, `nfr`, `design`…); numeric ID for repeated types (`WI-004`, `ADR-0002`, `CR-001`). Never reused, never renamed. |
| `type` | One of the types in §1. |
| `status` | `draft` → `in-review` → `approved` → `superseded`. See `rules/status-rules.md`. |
| `version` | `MAJOR.MINOR`. Starts `0.1`. Becomes `1.0` at first approval; any change to an approved artifact bumps MAJOR. |
| `depends_on` | List of file-level IDs (or `path#anchor`) this artifact was derived from. |
| `last_updated` | `YYYY-MM-DD`. |

**Work items** add: `profile` (one profile name), `epic` (`EP-nn` or `none`), `traces` (≥1 `R-nnn`/`NFR-nnn`), `kind` (`new` | `modify` | `fix`), `execution` (`todo` | `in-progress` | `delivered` | `accepted` | `rejected`), `risk_flags` (subset of `irreversible`, `intent-gap`, `wide-footprint`, `personal-data`, `money`, `external-party`), `files` (list of paths), `size` (`S` | `M`).

**Records** (`review`, `evidence`): `id`, `type`, `subject` (the ID reviewed), `kind` (`readiness` | `acceptance` | `gate` | `audit` | `challenge`), `verdict`, `date`. Readiness records add `basis` — the `id@version` list printed by `lab_check.py basis <WI>` at review time. Records are append-only and have no `status`.

## 3. Inline IDs

| Prefix | Defined in | Must reference (same row/section) |
|---|---|---|
| `G-nn` goal | brief | — |
| `M-nn` metric | brief | `G` |
| `R-nnn` requirement | brief | `G` |
| `C-nn` constraint | brief | — |
| `NFR-nnn` | nfr (or brief at Lite) | `G` or `C` |
| `A-nnn` assumption, `Q-nnn` question | discovery (any artifact may add) | — |
| `KC-nn` kill criterion | challenge / discovery | — |
| `RISK-nnn` | risks (brief at Lite) | — |
| `T-nnn` threat | threat-model | `NFR`, `ADR` or `RISK` |
| `EP-nn` epic, `MS-nn` milestone | backlog | `EP` → `R` or `NFR`; `MS` → `G` or `M` |

An inline ID is **defined** where it is the first cell of a table row (`| R-004 | … |`) or starts a heading (`### R-004 …`). It is **referenced** anywhere else. The row (or the section up to the next heading of same or higher level) is the definition's scope for the "must reference" rule.

Acceptance criteria (`AC-n`) are local to a work item and not indexed globally.

## 4. Links

- Cross-artifact references use IDs (`R-004`, `ADR-0002`) or relative Markdown links with anchors: `[data model](../03-design/design.md#data-model)`.
- Anchors follow GitHub slug rules: lowercase, punctuation removed except `-`, spaces → `-`.
- Every link to a `.md` file inside `docs/lab/` must resolve, anchor included.

## 5. Templates

Templates live in `${CLAUDE_PLUGIN_ROOT}/templates/` and are instantiated **only** with:

```
python3 "<plugin root>/scripts/lab_check.py" render <template> --tier <tier> --profiles <p1,p2>
```

Markers inside templates:

| Marker | Meaning |
|---|---|
| `<!-- tier: standard full -->` … `<!-- /tier -->` | Kept only for the listed tiers. |
| `<!-- profile: saas automation -->` … `<!-- /profile -->` | Kept only if one of the listed profiles is active. |
| `<!-- budget: 80 -->` | Line budget of the instantiated artifact (warning above it). Removed at render. |
| `<!-- optional -->` on the line after a `##` heading | Section may stay empty. Every other `##` section is required non-empty. |
| `{{…}}` | Placeholder. Must be gone before `in-review`. |
| `<!-- … -->` (other) | Writing guidance. May stay; ignored by checks. |

## 6. Clarification markers

Write `[NEEDS CLARIFICATION: <question>]` wherever information is missing. Never guess. An artifact containing a marker cannot move to `in-review`.

## 7. State file

```yaml
---
type: state
schema_version: 1
lab_version: 0.1.0
project: <slug>
mode: greenfield | brownfield
tier: lite | standard | full
profiles: [<profile>, …]
phase: 0-intake | 1-discovery | 2-definition | 3-design | 4-planning | 5-enablement | 6-execution | 7-delivery
phase_status: in-progress | awaiting-gate | done
open_gates: [GATE-n, …]
next_action: "<one command + one reason>"
last_updated: YYYY-MM-DD
---
```

Body: `## Gate log` table, append-only:

`| Gate | Date | Decision | Artifacts (id@version) | Owner's words |`

Decision is one of `approved`, `approved-with-changes`, `go-with-conditions`, `rejected`, `skipped`, `no-go`, `tier-change`, and for execution and change control `accepted` (label `ACCEPT`) and `reopened` (label `CR-nnn`). Rows are appended only by `lab_check.py gate`, `approve-items` (work items approved outside a phase gate; label `READY`), `accept-item` and `reopen`. Every `approved` artifact's `id@version` must appear in an `approved`, `approved-with-changes` or `go-with-conditions` row.

## 8. Working with artifacts

- **Read** with Read / Glob / Grep. **Write and edit** with Write / Edit. Never use shell commands (`cat`, `ls`, `find`, `sed`) on artifacts — they trigger permission prompts and bypass the checks.
- **Bash** is used only for `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lab_check.py …` (typed unquoted) and read-only `git log` / `git diff` / `git status`. Exceptions, each with the owner approving the command: `onboard` runs the project's build and test commands once; `review-acceptance` runs the verification commands an approved item names; executor agents run their item's commands; the generated deliver skill runs `git add` / `git commit` after an accepted item; `release-readiness` runs `git tag -a`; `start` may run `git init`; `retrospective` reads and appends to `<lab_repo_path>/docs/lessons/inbox.md` (the plugin option) — outside the project, on the owner's yes.
- **One command per Bash call.** No `;`, `&&`, `|`, `cd …`, heredocs, shell variables or `git -C`: permission rules match single commands, and compound ones prompt the owner (or are refused headless). Run from the project root.
- **Read scope.** Read only the project (its `docs/lab/` and its code) and the plugin's files. Never read session transcripts, tool-result caches or logs under `~/.claude/`, nor any test-harness log: the artifacts are the only memory of the project. What they do not record is unknown — ask, or mark it.
- **Only AI LAB agents.** Skills invoke only `ai-lab:<name>` agents (and, in a project, its generated `<slug>-<role>` agents). Never `fork`, `general-purpose` or a global agent — not even to write records: records and drafts a skill owns are written by the skill itself.
- **Agents run in the foreground.** Invoke every AI LAB agent with the Agent tool and wait for its final report before you continue or end your turn — never `run_in_background`, never "it will finish in the background". A follow-up to the same agent is a new invocation (or SendMessage) that you also wait for. Work left running when a turn ends is lost.
- **Front-matter** changes go through `lab_check.py set <file> key=value`; status transitions to `in-review` and `approved` go through `open-gate` and `gate` only (see `gate-procedure.md`).
