---
id: ADR-0001
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0001: SDXL base 1.0 as the base model

## Context
Every image, the style LoRA (R-001) and the character work (R-012) sit on one base model, so changing it later means retraining every LoRA and invalidating every run record. The base model must: license commercial use of locally generated outputs (C-04, NFR-001; FLUX.1 [dev] is excluded), train a LoRA on the RTX 4070's 12 GB overnight (C-07, NFR-010), generate a candidate in ≤ 60 s (NFR-008), re-generate pixel-identically (C-12, NFR-006), and be buildable by a copy-paste operator inside 18 h to the first A3 file (C-13, Q-032). The style judgment (KC-02) is the main quality risk, and three attempts are allowed.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| **SDXL base 1.0** — [CreativeML Open RAIL++-M](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md) | Mature: core ComfyUI nodes, sd-scripts SDXL LoRA path documented down to 8 GB VRAM ([doc](https://github.com/kohya-ss/sd-scripts/blob/main/docs/train_SDXL-en.md)); no gate notice, no registration; ~1 MP output is enough before upscaling (ADR-0004) | 2023 model, weaker prompt following than newer ones; Open RAIL++-M use restrictions (Attachment A) flow down to the LoRA | €0; a switch means retraining LoRAs (~1 night each) and new run records |
| FLUX.2 [klein] base 4B — Apache-2.0 ([model card](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-4B)) | Cleaner licence; newer, better prompt following; base model intended for LoRA training | Card states ~13 GB VRAM for inference, above the 4070's 12 GB without quantization; LoRA training on 12 GB unproven; less tooling history, so more of the 18 h at risk | €0; same retraining cost to reverse |
| Z-Image base 6B — Apache-2.0 ([model card](https://huggingface.co/Tongyi-MAI/Z-Image)) | Clean licence; non-distilled base meant for fine-tuning | 6B parameters; card gives no VRAM figure; 12 GB training at 1024 px reported as tight by community guides (unverified) | €0; same |
| SD 3.5 Medium — [Stability Community License](https://stability.ai/community-license-agreement) | Commercial use under USD 1 M revenue; owner owns outputs | Registration required for commercial use; the AUP is incorporated by reference and may change (RISK-005); attribution clause on distribution | €0 now; licence terms can change |

## Decision
**SDXL base 1.0.** It is the only option where 12 GB local training, core-node generation and the 18-hour first-run checkpoint are all documented today. A newer model's quality gain is not worth the risk to KC-03 and to local training (NFR-010). If KC-02 fires after three SDXL attempts, the brief stops the project rather than switching models.

## Consequences
- Register entry: SDXL file SHA-256, licence text snapshot, quoted output clause (licensor claims no rights in outputs) and Attachment A noted for the owner's review (NFR-001). The trained LoRAs carry the same use restrictions.
- Generation at 848 × 1200 base resolution, so A3 depends entirely on the upscale path (ADR-0004, KC-06).
- No Hugging Face token is needed (NFR-023 surface reduced).
- The style quality risk stays with KC-02 (A-002).
