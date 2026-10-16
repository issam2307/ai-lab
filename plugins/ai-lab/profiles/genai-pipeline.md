---
name: genai-pipeline
unit_of_work: pipeline step or experiment
max_files: 4
size_guide: "one pipeline step (one workflow/graph change) or one experiment testing one hypothesis with one evaluation"
ux: false
executor_roles: [pipeline-engineer, evaluator]
verification_types: [reproducible-run, eval-metric, visual-review, unit-test]
---

# Profile: genai-pipeline

ComfyUI workflows, LoRA/fine-tune training, image/video/audio generation pipelines and similar.

## Discovery prompts
- What is the output (asset type, resolution, duration, volume per day)? Who judges quality, and how?
- Which base models and licenses? Are outputs used commercially?
- Local GPU, rented GPU, or API? Budget per generated asset and per month?
- Training data: source, rights, consent (especially faces/voices of real people), size?
- What does "good enough" mean as a measurable metric or a reviewed sample set?
- How deterministic must results be (exact re-generation vs. similar style)?

## NFR & compliance checklist
- Model and LoRA licenses allow the intended (commercial) use; output ownership terms.
- Training-data rights and consent; likeness and trademark risk; platform content policies.
- Reproducibility: pinned model hashes, seeds, workflow JSON, node versions, sampler settings.
- Compute cost per asset and per training run; queue/throughput target.
- Storage and retention of inputs, intermediates and outputs.
- Safety filters / content moderation where outputs are published.
- Dependency risk: custom nodes from unmaintained repos.

## Design sections
Pipeline graph (nodes/steps, inputs, outputs) · Models and assets (name, source, hash, license) · Compute budget · Evaluation method (metric, threshold, reference set) · Storage and naming of artifacts.

## DoD additions
- Run is reproducible: workflow file, model hashes, seed and parameters recorded in the evidence file.
- Evaluation metric reported against the threshold on the reference set.
- Generated samples attached or linked in the evidence file.
- No model or custom node added without a recorded license and source.

## Known pitfalls
- Unpinned custom nodes changing behavior between runs.
- Evaluating on the same prompts used for tuning.
- Cost estimated per image but billed per GPU-minute including cold starts.
