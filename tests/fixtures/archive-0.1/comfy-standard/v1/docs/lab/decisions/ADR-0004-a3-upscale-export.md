---
id: ADR-0004
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0004: A3 upscale and master export path

## Context
SDXL generates ≈ 1 MP (ADR-0001). A3 at 300 DPI is 3508 × 4961 px (R-004, C-10), a ~4× linear upscale that must keep watercolor texture (KC-06, A-011). It must stay ≤ 10 min within 12 GB (NFR-008, NFR-009) and re-generate pixel-identically (NFR-006). Masters need 300 DPI metadata, an embedded sRGB profile and PNG/TIFF (R-005, NFR-012). ComfyUI's core `SaveImage` writes neither DPI nor an ICC profile. Upscaler weights are often non-commercial ([nfr#third-party-dependencies](../02-definition/nfr.md#third-party-dependencies)), and every added custom node is a RISK-002 surface.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| **A. Core nodes: 1.5× img2img pass → Real-ESRGAN x4plus → Lanczos to 3508 × 4961; `wclab export` writes DPI + sRGB** | No custom node; Real-ESRGAN repo is BSD-3-Clause ([repo](https://github.com/xinntao/Real-ESRGAN)); the diffusion pass adds detail at 1272 × 1800 before the GAN upscale; export uses Pillow from the ComfyUI environment (already pinned) | Real-ESRGAN may smooth paper texture; quality unproven until KC-06 | €0; a workflow change, easy to reverse |
| B. Tiled diffusion upscale at final size (Ultimate SD Upscale custom node) | Diffusion detail at full A3 resolution, often better texture | Custom node → NFR-017 review, pinning, RISK-002; slower; tile seams are another determinism variable | €0; adds a dependency |
| C. Community "4x" upscalers tuned for illustration | Possibly better texture | Licences frequently non-commercial; each needs a C-04 check; provenance often a forum post | €0; licence risk (RISK-005) |
| D. Paid desktop upscaler outside ComfyUI | Strong texture models | Licence cost; outside the run record, so exact re-generation (C-12) breaks | Recurring cost; breaks R-006/R-007 |

## Decision
**A.** It meets every constraint with zero custom nodes and keeps the whole master inside recorded, re-runnable core-node graphs: W2a (hires pass, saved as a PNG) and W2b (model upscale from that PNG) — [design#w2-final-a3](../03-design/design.md#w2-final-a3). The denoise value, the 1.5× factor and the VAE tile values are fixed by one experiment work item against the KC-06 proofs. **B** is the fallback if the proofs fail on texture, adopted only through an NFR-017 review and a new register entry.

## Consequences
- `wclab export` changes no pixels: it embeds an sRGB ICC profile, sets 300 × 300 DPI, writes PNG or LZW TIFF. It writes a temp file, verifies it, renames it, and only then records the master SHA-256 in the run record, so an interrupted export never leaves a recorded master (R-008, NFR-018 — [design#master-export](../03-design/design.md#master-export)). Publisher sizes come in through `--size` (Stage 2). It has no default: each publisher's pixel size is open Q-040 and blocks only the first Stage 2 export.
- Re-generation is compared on decoded pixels of the W2a/W2b outputs and of the master, never on file bytes (embedded metadata differs).
- Register: Real-ESRGAN weights SHA-256 + BSD-3-Clause snapshot. The repo has no separate weights statement, so the repo licence is quoted (NFR-001).
- Memory and determinism (NFR-006, NFR-009): on ComfyUI master (checked 2026-10-17) plain `VAEDecode`/`VAEEncode` fall back to tiling on OOM, and `ImageUpscaleWithModel` silently halves its 512 tile on OOM. W2 therefore uses `VAEEncodeTiled`/`VAEDecodeTiled` with fixed tile values (no fallback path), and W2b runs from a saved PNG after ComfyUI's `/free` and is run twice; `record` accepts its output only if both runs are pixel-identical ([design#determinism-rules](../03-design/design.md#determinism-rules)). The repeat counts inside the ≤ 10 min A3 budget; NFR-008/NFR-009 are verified by 3 timed A3 runs.
