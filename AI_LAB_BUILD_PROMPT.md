# Build the AI LAB plugin

## Your role

You are a senior product-engineering methodologist and Claude Code plugin author. Your job in this repository is to design and build **AI LAB**: a reusable Claude Code plugin that installs into any project and provides product-level agents and skills. They take a project from a raw description to delivery with exceptional rigor.

You are building the *framework*, not running it on a real project. Treat this as a product with one demanding user, the owner. They value precision over volume, and they want to validate the work step by step.

## The owner and the projects AI LAB must serve

- The owner is a solo founder and technical consultant with 15 years in banking/insurance IT (migrations, modernization, regulatory compliance). They build several products in parallel.
- Project types vary widely. AI LAB must handle all of them without being rewritten:
  - **SaaS** (web apps, multi-tenant, APIs)
  - **ComfyUI / generative-AI pipelines** (workflows, LoRA training, image/video generation)
  - **Digital products** (templates, downloadable assets, content products)
  - **Automations and automated business processes** (for example, running Etsy shops end-to-end: listing generation, pricing, fulfillment, customer messages)
  - **Existing (brownfield) projects** that already have code, and need AI LAB introduced mid-flight
- AI LAB stays generic in its core. It adapts through **project profiles** and **rigor tiers** (defined below), never through forks.

## What AI LAB must do

1. **Challenge the idea**: stress-test assumptions, surface fatal flaws, define kill criteria, and question whether the project should exist in this form.
2. **Ask the right questions**: run structured discovery until the blind spots are explicitly closed or explicitly accepted as risks.
3. **Cover the blind spots**: non-functional requirements, security, legal and compliance (GDPR, platform terms such as Etsy's), operating cost, operations, failure modes, data, and dependencies on third parties.
4. **Guarantee quality**: define the Definition of Ready and the Definition of Done, review every artifact, and gate every phase.
5. **Produce execution-grade artifacts**: so that downstream execution agents (developers, designers, testers, an orchestrator) can build with no guesswork.
6. **Run the full lifecycle**: from project description to delivery, including small, self-contained work units (user stories or their equivalent).
7. **Generate the project's own execution team**: project-specific Claude Code agents (dev, designer, tester, orchestrator, and so on), tailored to the project's stack, conventions and Definition of Done. They must follow the lab's artifacts.
8. **Onboard existing projects**: reverse-engineer the current code and state into lab artifacts before guiding further work.

## Non-negotiable constraints

- **Distribution:** a Claude Code **plugin**, stored in this repo with a local **marketplace** manifest, so it can be installed in any project and updated by version bump. No copy-paste distribution.
- **Language:** everything is in English: plugin files, agent prompts, skill instructions, templates, and the artifacts the lab generates.
- **Artifact storage:** Markdown files committed in the target project's repo. No external tools (no Notion, no issue trackers) as the source of truth.
- **Human gates:** the owner approves every phase transition. Agents never mark an artifact `approved` themselves. Only the owner's explicit confirmation does.
- **Interaction model:** subagents cannot hold a conversation with the user. Anything interactive (interviews, clarifying questions, approvals) runs in the **main thread via skills**. Subagents are used for work that benefits from an isolated, unbiased context: adversarial review, auditing, and heavy document production from approved inputs.
- **Leanness:** fewer, sharper components beat many overlapping ones. Every agent and skill must have a responsibility no other component has. Overlap is a defect.

## Core design concepts (refine them, don't discard them)

### Rigor tiers
These are chosen at intake, based on risk, size and reversibility, and can be changed later through a change request.
- **Lite**: a small or internal automation, a quick digital product. Minimal artifacts: a one-page brief, a risk list, a task list, a light Definition of Done.
- **Standard**: most products. Full brief, architecture notes, a backlog of stories, readiness and quality gates.
- **Full**: anything handling money, personal data, or customers at scale, or anything regulated. Adds a threat model, compliance review, ADRs for every significant decision, and a release-readiness audit.

The tier changes **which artifacts are required and how deep they go**, not the process skeleton.

### Project profiles
A profile adapts vocabulary, required artifacts, the unit of work, and quality criteria. Initial profiles: `saas`, `genai-pipeline` (ComfyUI and similar), `digital-product`, `automation` (including e-commerce operations). A project can combine profiles. Profiles live in data or reference files, not hard-coded inside agent prompts, so adding a profile never requires editing agents.

- **Unit of work by profile:** a user story fits `saas`. A pipeline step or experiment fits `genai-pipeline`. A deliverable asset fits `digital-product`. A process step or run fits `automation`. Use a single **Work Item** abstraction with profile-specific templates.

### Work Item sizing rules (hard rules, checked by a reviewer)
A work item is ready only if:
- It is completable within **one execution-agent session** without losing context.
- It has explicit acceptance criteria in **Given / When / Then** form. Above about 5 criteria, it must be split.
- It touches a **small, bounded area** of the codebase or system. The likely files and components are listed.
- It **does not depend on an undelivered work item**. Dependencies are explicit and already done.
- It is **self-contained**: it embeds or precisely links (with file and section anchors) every piece of context the executor needs, so the executor never has to read the whole documentation.
- It states what is **out of scope** and **how to verify it** (the tests or checks to run).

### Artifact contract
Define a stable directory layout in the target project (propose one, for example `docs/lab/`). It must include:
- a **state file** (current phase, tier, profiles, open gates, next recommended action);
- every artifact with **YAML front-matter**: `id`, `type`, `status` (`draft` / `in-review` / `approved` / `superseded`), `version`, `depends_on`, `last_updated`;
- **stable IDs and traceability**: goal → requirement → work item → test/verification. Every work item traces back to a requirement, and every requirement to a goal;
- a **decision log / ADRs** and a **risk register**;
- **templates** stored once in the plugin and referenced, never duplicated in prompts.

### Lifecycle (refine it)
0. **Intake**: greenfield or brownfield detection, profile and tier selection, state initialization.
1. **Discovery and challenge**: interview, adversarial stress-test, kill criteria, go / no-go.
2. **Definition**: brief or PRD, scope and non-goals, success metrics, NFRs, constraints.
3. **Design**: UX flows (when relevant), architecture or pipeline design, data, integrations, ADRs, threat model (Full tier).
4. **Planning**: epics, then work items under the sizing rules, dependency ordering, milestones.
5. **Execution enablement**: generate the project's execution agents, conventions, Definition of Ready and Definition of Done.
6. **Execution support**: readiness check before each item, acceptance review after each item, change requests propagated across artifacts.
7. **Delivery**: release-readiness review, delivery notes, retrospective, and lessons fed back into the lab (a lessons file the owner can promote into plugin improvements).

## Initial component proposal (challenge this in Phase 1)

**Agents (isolated context, unbiased judgment or heavy production):**
- `idea-challenger`: an adversarial reviewer of the idea and the brief. Assumptions, fatal flaws, competitors, kill criteria.
- `gap-auditor`: audits any artifact set for blind spots, contradictions, missing NFRs, compliance and cost issues, and traceability breaks.
- `solution-architect`: produces the architecture or pipeline design and ADRs from approved definition artifacts. Profile-aware.
- `ux-designer`: produces user flows, screen inventories and UX acceptance criteria when the profile requires it.
- `backlog-planner`: slices approved scope into epics and work items that follow the sizing rules.
- `readiness-reviewer`: validates each work item against the Definition of Ready and the sizing rules. Rejects with precise reasons.
- `acceptance-reviewer`: checks delivered work against the acceptance criteria and the Definition of Done. Read-only on code.

**Skills (procedures, mostly interactive, in the main thread):**
`lab-start` (intake, the single entry point), `lab-status` (where we are, what is next), `discovery-interview`, `stress-test`, `write-brief`, `define-nfr-and-risks`, `design-solution`, `plan-backlog`, `check-readiness`, `generate-project-team`, `onboard-existing-project`, `review-acceptance`, `change-request`, `release-readiness`, `retrospective`.

Merge, split, rename or drop components when that improves the design. Justify each change in one line.

## Quality bar for every agent and skill you write

- **Descriptions** are precise enough that Claude triggers the right component, and only that one. State when to use it and when *not* to.
- **Tool access** is the minimum the role needs. Reviewers are read-only.
- **Each component defines:** its inputs (the artifacts it requires and their required status), its output contract (the exact files and sections it writes), its stop conditions, and its failure behavior (what it does when inputs are missing or contradictory: it stops and reports, it never invents).
- **Questions are concrete and few per round.** Prefer multiple choice with a recommended option. Never ask what can be inferred from the repo or from existing artifacts.
- **No filler**, no generic advice, no duplicated content across files.
- **Generated execution agents** (`generate-project-team`) must reference the lab artifacts by path, enforce the Definition of Ready and the Definition of Done, and refuse to work on a work item that is not `approved`.

## How you will work: phased, with a stop at every gate

Use a task list. At the end of each phase, present a concise summary of what you produced, your open questions, and your recommendation. Then **stop and wait for my approval**. Never start the next phase without it.

**Phase 0 — Verify and research (no files yet besides notes).**
- Verify the **current** Claude Code plugin format against the official documentation: the manifest location and fields, the directory layout for agents, skills, commands and hooks, the marketplace manifest, the install, update and versioning commands, skill namespacing, and agent frontmatter fields (tools, model). Do not rely on memory. Cite the doc pages.
- Study **BMAD-METHOD** and **GitHub Spec Kit** (and any comparable spec-driven or agentic product framework you find). Report what to borrow, what to avoid, and why AI LAB should differ.
- Deliver: a short findings note. Stop.

**Phase 1 — Lab design document.**
- Write `docs/design/ai-lab-design.md`: the final component catalog (each with responsibility, inputs, outputs, triggers, and whether it is an agent or a skill), the artifact contract and directory layout, the lifecycle with gates per tier, the profiles mechanism, the Work Item abstraction and sizing rules, and how brownfield onboarding works.
- Include a responsibility matrix proving there is no overlap and no gap.
- Stop.

**Phase 2 — Plugin scaffolding.**
- Plugin manifest, marketplace manifest, directory structure, templates (every artifact type, every work-item template per profile), profile definitions, and a `README.md` written for the owner. The README covers: installing the plugin in a new project, installing it in an existing one, updating it, the daily usage flow, and uninstalling it, all in plain step-by-step terms.
- Stop.

**Phase 3 — Core front of the lifecycle.**
- `lab-start`, `lab-status`, `discovery-interview`, `stress-test` with `idea-challenger`, `write-brief`, and `define-nfr-and-risks` with `gap-auditor`.
- Dry-run them on **two fictional test projects**: a small Etsy-shop automation (Lite tier) and a multi-tenant SaaS (Full tier). Keep the dry-run outputs in `tests/fixtures/`. Report the weaknesses found and fix them.
- Stop.

**Phase 4 — Design and planning.**
- `design-solution` with `solution-architect` and `ux-designer`, `plan-backlog` with `backlog-planner`, and `check-readiness` with `readiness-reviewer`.
- Dry-run on the same fixtures, plus a ComfyUI pipeline project. Show sample work items and prove they pass the sizing rules.
- Stop.

**Phase 5 — Execution enablement, support and brownfield.**
- `generate-project-team`, `review-acceptance` with `acceptance-reviewer`, `change-request`, and `onboard-existing-project`.
- For brownfield, dry-run against a small real or sample codebase in `tests/fixtures/`.
- Stop.

**Phase 6 — Delivery and hardening.**
- `release-readiness`, `retrospective` and the lessons-learned loop.
- A full end-to-end walkthrough on one fixture. A final `gap-auditor` pass on the plugin itself. A changelog, and version `0.1.0`.
- Stop with a summary of known limitations and a prioritized improvement list.

## Rules of engagement

- If anything in this brief is ambiguous or contradictory, ask before building. Do not guess.
- If you disagree with a design choice in this brief, say so, explain the risk, and propose an alternative. Do not silently comply.
- Prefer one excellent component over three adequate ones.
- Never claim something works without having dry-run it.
