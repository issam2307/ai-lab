---
name: processing-pipeline
unit_of_work: pipeline step or experiment
max_files: 4
size_guide: "one pipeline step (one stage, graph or config change) or one experiment testing one hypothesis with one evaluation"
ux: false
executor_roles: [pipeline-engineer]
verifier_role: evaluator
verification_types: [reproducible-run, eval-metric, sample-review, unit-test, data-check]
---

# Profile: processing-pipeline

Any system whose core is turning inputs into outputs through ordered processing steps, run in batches or on demand:
- **generative AI** — image, video and audio generation (ComfyUI, Diffusers, hosted APIs), LLM batch jobs (extraction, classification, drafting), fine-tuning and LoRA training;
- **data** — ETL/ELT, enrichment, scraping and cleaning, reporting jobs;
- **media and documents** — transcoding, resizing and print preparation, OCR, PDF generation, conversion between formats.

What they share: quality is judged on the outputs, runs must be repeatable, cost and time scale with volume, and inputs carry rights and licences.

## Discovery prompts
- What goes in and what comes out (type, format, size, volume per day or month)? Who judges output quality, and how?
- Which engines, models, libraries or services do the processing? Local hardware, rented compute, or paid API?
- Budget per output unit and per month (compute, API calls, tokens, storage)?
- Input data: where it comes from, who owns it, licence or consent (especially personal data, faces, voices, copyrighted works)?
- What does "good enough" mean as a measurable metric, a threshold, or a reviewed sample set?
- How repeatable must a run be — byte-identical re-runs, statistically similar results, or "same style"?
- What happens to a failed or partial run: re-run from scratch, resume, or skip the item?

## NFR & compliance checklist
- Licences of every model, dataset, library, plugin/custom node and external service allow the intended (commercial) use; output ownership and usage terms of each provider.
- Input rights and consent: personal data (GDPR), likeness, copyrighted or scraped material, trademarks; content policies of where outputs are published or sold.
- Reproducibility: pinned versions (models with hashes, libraries, nodes, container image), seeds and parameters, configs or workflow files under version control.
- Throughput and latency per unit; queueing and hardware limits (VRAM, RAM, disk, API rate limits).
- Compute and API cost per unit and per month, including cold starts, retries and failed runs; a hard spending cap where billing is usage-based.
- Idempotent re-runs and partial-failure handling (no duplicates, no half-written outputs).
- Storage and retention of inputs, intermediates and outputs; naming and lineage (which run produced which output).
- Quality evaluation: metric, threshold, reference set kept separate from tuning data; human review where the metric is a proxy.
- Safety and moderation of generated content where outputs are published.
- Dependency risk: unmaintained plugins or custom nodes, provider deprecations, model removals.

## Design sections
Pipeline graph (steps, inputs, outputs, config or workflow files) · Models and assets (engines, models, libraries, datasets — source, version/hash, licence) · Compute budget · Evaluation (metric, threshold, reference set, reviewer) · Storage, naming and lineage of artifacts.

## Executor roles
- `pipeline-engineer` — every item: pipeline steps, configs or workflow files, model and dependency pinning, scripts.
- `evaluator` (verifier, Standard/Full) — after the implementer: runs the evaluation on the reference set, records metric vs threshold and samples, checks reproducibility by a second run; never changes the pipeline.

## DoD additions
- Run is reproducible: config or workflow file, pinned versions (hashes), seed and parameters recorded in the evidence file.
- Evaluation metric reported against the threshold on the reference set (or the reviewed sample set attached).
- Sample outputs attached or linked in the evidence file.
- No model, dataset, library or plugin added without a recorded licence and source.

## Known pitfalls
- Unpinned dependencies (custom nodes, model versions, library updates) changing outputs between runs.
- Evaluating on the same samples used for tuning or prompt iteration.
- Cost estimated per output but billed per compute-minute, per token or per retry.
- Silent partial failures: a batch "succeeds" with missing or truncated outputs.
