---
name: automation
label: Automation or processing pipeline
user_word: operator
item_word: process step
max_files: 6
size_guide: "one process step or pipeline stage, with its trigger, its inputs and outputs, its failure handling and a dry-run or sample run"
builder_roles: [automation-builder]
verification_types: [dry-run, sample-run, quality-metric, integration-test, unit-test, run-log]
---

# Profile: Automation or processing pipeline

Anything that runs work without a person doing each step:
- **business automations** — orders, listings, pricing, stock, customer messages, invoicing, reports, across the platforms a business sells on;
- **processing pipelines** — inputs turned into outputs through ordered stages: AI generation (text, images, audio), batch jobs, data cleaning and reporting, media and document conversion.

What they share: they act on their own, failures are silent unless designed otherwise, cost and time grow with volume, and inputs and outputs carry rights.

## Shape prompts
Sources of assumptions, answered from the description, the repository or a lookup. Never asked as a list: only the questions of `rules/interaction.md` §3 reach the owner.
- Which steps run today, by whom, how often, and how long each takes?
- What goes in and what comes out (type, format, volume per day or month)? Who judges whether an output is good, and how?
- Which steps must stay approved by a person (publishing, prices, refunds, messages to customers)?
- Which platforms, tools, models or services are involved? Local machine, rented compute, or paid API?
- Budget per output and per month? What does a wrong action cost?
- What happens when a run fails halfway?

## Checklist
Every line is covered in the brief (a quality requirement, a constraint, a risk) or marked "not relevant — <reason>". The challenger answers each line by its number, as `<type> <n>` (`rules/interaction.md` §5.5).
1. Terms of each platform touched: API limits, automation rules, AI-content rules and disclosure (cite each official policy page). Some platforms have no API, only manual upload.
2. Licences of every model, dataset, library, plugin and service for the intended use; who owns the outputs.
3. Rights to the inputs: personal data, likeness, copyrighted or scraped material.
4. Re-running is safe: no duplicate orders, listings, messages or half-written outputs.
5. Repeatable runs: pinned versions, recorded settings, configs under version control.
6. Quality of outputs: a measure, a threshold, and a reference set kept apart from tuning.
7. Failures are visible: alert, run report, an off switch.
8. Rate limits and quotas; retries that back off.
9. Secrets and access tokens: storage and refresh.
10. Running cost per output and per month, including retries; a spending cap where billing is by usage.
11. Storage and retention of inputs, intermediate files and outputs; which run produced which output.

## Plan sections
Process or pipeline flow (one row per step: trigger, input, output) · Accounts, models and services with their limits and licences · Safe re-runs and retries · Points approved by a person · Quality measure and reference set · Monitoring and off switch · Data stored and for how long.

## Builder roles
- `automation-builder` — every item: steps, connectors, configs, schedules, dry-run mode, alerts, evaluation scripts.

## Done additions
- Re-running the step causes no duplicate effect — shown by a test or a dry run.
- A dry run or sample run was executed; its log or samples are in the evidence.
- The failure path was tested: the alert fires and nothing half-done is left.
- Where outputs are judged: the quality measure is reported against its threshold on the reference set.
- No model, dataset, library or plugin added without a recorded licence and source.

## Known pitfalls
- Automations that publish or message customers without a person checking, in the first weeks.
- Retry loops that create duplicate listings, orders or refunds.
- Unpinned versions that change outputs between runs.
- Measuring quality on the same samples used for tuning.
- Cost estimated per output but billed per minute, per token or per retry.
- A batch that "succeeds" with missing or truncated outputs.
