---
id: ADR-0006
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0006: Covers with ComfyUI, SDXL base 1.0, and an IP-Adapter style reference from Rijksmuseum engravings

## Context
- **What is needed:** R-010 needs one engraving-style cover per episode, from the episode's subject, and R-011 needs 4 candidates per run plus "4 more" on request. KC-03 and M-05 allow at most 1 of 6 covers rejected with one fixed setup. NFR-014 sets the format: 3000 × 3000, RGB, no alpha. NFR-001 counts the cover candidates inside the unattended hour. If KC-03 fires, the NFR third-party table's fallback is a fixed series cover.
- **What feeds the scene:** the show notes can be dropped (KC-01, KC-02) while covers stay, so the scene cannot depend on them (design-audit-1 #2, Q-050).
- **Licences and references:** NFR-016 and RISK-013 require commercial licences, so FLUX.1 [dev] is out. NFR-017, C-05 and C-13 require free-commercial references with no BnF images.
- **Reproducibility and offline use:** NFR-006 means the same seed gives a cover judged identical. NFR-011 rules out network calls, and NFR-013 rules out updates.
- **Approval and preflight:** NFR-019 requires the owner's approval for every published cover. NFR-002 and NFR-013 put every GPU run behind the S0 checks, which `approve` does not run (design-audit-2 #1, #6).
- **Licences checked:**
  - SDXL base 1.0: CreativeML Open RAIL++-M (https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0).
  - h94 IP-Adapter: Apache-2.0; the `_vit-h` SDXL variants use OpenCLIP ViT-H-14 (https://huggingface.co/h94/IP-Adapter).
  - CLIP-ViT-H-14-laion2B: MIT (https://huggingface.co/laion/CLIP-ViT-H-14-laion2B-s32B-b79K).
  - ComfyUI_IPAdapter_plus: GPL-3.0, "maintenance only" since 2025-04-14 (https://github.com/cubiq/ComfyUI_IPAdapter_plus).
- **Paid nodes:** ComfyUI Partner/API nodes are paid and online. The documentation names a `--disable-partner-nodes` flag and an `--offline` flag (https://docs.comfy.org/tutorials/partner-nodes/overview).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. SDXL base, fixed prompt template, IP-Adapter (`ip-adapter-plus_sdxl_vit-h`) fed by 3–5 fixed Rijksmuseum reference engravings, fixed seeds per candidate slot | The references anchor the style without training. All licences are commercial. Fixed seeds keep runs reproducible | The custom node is maintenance-only, so it is pinned by commit (RISK-014) | Low: the workflow is one JSON file |
| B. SDXL base, prompt-only ("gravure sur bois XIXe", cross-hatching), fixed seeds | No custom node, no reference images | Style drift across subjects is likely. This is the KC-03 risk (A-006) | Low |
| C. SDXL plus a style LoRA trained on the references | Strongest style lock | Needs a training tool and hours that are not budgeted (C-03, C-08) | Medium |
| D. FLUX.1 [dev] or Redux [dev] | High quality | Non-commercial model licence | Excluded by NFR-016 |

## Decision
**Option A**, because the style references are the cheapest strong anchor against KC-03 that stays within licences and installed tools. Option B is kept as the first fallback if `pod doctor` does not find the IP-Adapter node. The workflow is frozen once tuning ends: the cover held-out 6 run only on the frozen workflow (NFR-003).

Owner decision Q-042, 2026-10-17: Option A, with style references from Rijksmuseum public-domain / CC0 images only. Owner decision Q-052, 2026-10-17: the unattended run builds the first candidates from the validated proposed chapter titles; only a candidate built from the approved titles can be approved.

Owner decision Q-050, 2026-10-17: the scene comes from the episode title plus the approved chapter titles, never from the show notes.

Owner decision Q-053, 2026-10-17 (design-audit-2): stale candidates are rebuilt by the next `pod run` through S0, never by `approve`; the cover prompt file is owner-tunable, versioned, backed up and never overwritten; series-cover mode needs `pod approve <ep> cover series` per episode.

Pipeline details:
1. **Scene line.** The LLM writes an English scene line from the episode title (from `episodes.csv`; with no row, the chapter titles alone and a flag) and the chapter titles (ADR-0003); it never reads the show notes, so covers survive a notes drop. In the unattended `pod run`, S5 uses the chapter titles proposed by S3 after validation and the grounding check, so the candidates arrive inside the NFR-001 hour (Q-052). Once chapters are approved, S5 uses the approved titles.
   - **Prompt file.** The scene goes into `config/cover-prompts/<ep>.txt` in the repository, stamped with the SHA-256 of the chapter titles it was built from. It is owner-tunable: under version control (auto-commit before each run, ADR-0001) and in every backup (NFR-006, NFR-010). Each candidate records that chapters hash and the prompt's hash.
   - **Owner edits are never overwritten.** S5 knows the file was edited when its hash differs from the one S5 wrote. If the titles then change, S5 writes its new proposal to `config/cover-prompts/<ep>.proposed.txt`, and S6 waits, with a message, until the owner merges what they want into the edited file and deletes the proposal; S5 then re-stamps the file with the current chapters hash. The run record keeps a copy of the prompt used, its hash and an `edited` mark.
   - **Rebuild through S0.** `approve chapters` never runs S5–S6. If the approved titles differ from the candidates' recorded chapters hash, it marks the candidates stale and prints `pod run <ep>`. That run passes S0 — disk and VRAM checks, the update gate, the pending-backup block (NFR-002, NFR-013, NFR-010) — and the S5 manifest, keyed on the chapters hash, rebuilds 4 candidates with the slot 1–4 seeds in place of the stale ones. An S6 failure there is an ordinary step failure that prints its resume command (NFR-012). `approve cover` accepts only a candidate built from the approved titles (ADR-0005), so the published cover always follows Q-050.
2. The fixed style prompt, the negative prompt and the reference list live in `config/cover.yaml`. The reference files are committed in the repository under `assets/references/`, so they are hashed in each run record and copied by every backup (NFR-010); `pod` copies them into ComfyUI's input folder and checks their SHA-256 before each run.
3. Generation is at SDXL's native square size, then upscaled to 3000 × 3000 with ComfyUI built-in nodes only. Any upscaler model needs a licence-register row first, because many community upscalers are non-commercial.
4. Seeds are `base_seed + slot`, with slots 1–4, then 5–8 for `--more`. All seeds are recorded.
5. **Export.** With Pillow: JPG, RGB, `<ep>-cover.jpg`. Without Pillow (Q-051): the ComfyUI PNG is delivered as `<ep>-cover.png` after a standard-library check of its header (3000 × 3000, 8-bit, colour type 2 = RGB, no `tRNS` chunk), with its text chunks (the embedded workflow) dropped.
6. **Timing cuts happen only before the freeze.** The per-step time of the cover is measured on a 60-min tuning episode during cover tuning. If the whole run is over 1 h (NFR-001), sampler steps or upscale passes are cut then, before the workflow is frozen and before the KC-03 judgement. After the freeze, an overrun is reported to the owner; it is not fixed by changing the frozen workflow.

## Consequences
- ComfyUI is launched bound to 127.0.0.1, with partner nodes disabled and offline mode on. The exact flag names are checked against the installed version's `--help` at first run. `pod` refuses any workflow JSON whose node types are not on the allow-list in `config/cover.yaml`.
- `pod` calls ComfyUI's `/free` after each cover generation, so the next GPU step starts with empty VRAM (NFR-002).
- Reference sources (Q-042): Rijksmuseum public-domain images only, marked "Public Domain or CC0", which may be used "including for commercial purposes, without needing to request permission" (https://data.rijksmuseum.nl/policy). No other source is used. Each file goes into `registers/references.md` with source, terms URL and date before cover work starts (NFR-017, C-05).
- **KC-03 fallback.** If KC-03 fires (or while ComfyUI is broken), `config/run.yaml` switches to `cover: series`: S5–S6 are skipped and the fixed series cover the owner names in `series_cover` is copied into `approved/` only by `pod approve <ep> cover series`, run once per episode, so the owner's approval is recorded for every published cover (NFR-019). That file must pass the NFR-014 check, have a row in `registers/licences.md`, and not derive from BnF images (C-13); its notice line is delivered only if it is AI-generated (NFR-018).
- KC-03 is judged on the candidates of the unattended run; approving chapters is not needed for the judgement.
