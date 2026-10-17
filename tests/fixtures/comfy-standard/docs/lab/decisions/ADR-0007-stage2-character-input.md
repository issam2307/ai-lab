---
id: ADR-0007
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr, risks]
last_updated: 2026-10-17
---

# ADR-0007: Stage 2 character consistency — what may condition or train the character

## Context
R-012 needs 12 images of one recurring character passing the owner's checklist (M-05). KC-04 allows 2 iterations by 2026-11-28, within Stage 2's own 12 h, which start only after KC-03 and KC-01 pass (C-01, Q-031). Each set brings a new character with no existing images (challenge finding (4)). The style LoRA learns style, not this character. C-05 allows any training input other than the 42 scans only by an explicit owner decision in design. NFR-002 currently says every training manifest lists only files from the 42 scans. Whether the publisher owns the character and allows model use is part of KC-01 / Q-016 (A-014). Nothing here starts before KC-03 and KC-01 have both passed (brief Scope, Q-031).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| **A. Bootstrap:** generate character candidates with the style LoRA + a fixed description (W1); the owner picks 10–20 consistent ones; train a character LoRA on them (ADR-0003) | No owner painting time; every training image has a run record, so the manifest stays traceable (G-04); no new tool | New training input (C-05 decision); needs an NFR-002 change; generator artifacts can be learned, so curation matters | ~1 evening of curation + 1 overnight training; LoRA discarded if KC-04 fires |
| B. Owner-painted reference sheet: 6–10 small watercolors of the character → character LoRA | Human-made input, strongest authorship story for publishers | New input (C-05 decision, NFR-002 change); owner painting hours on top of the 12 h build budget | Several owner hours per set |
| C. Prompt-only: style LoRA + fixed character description + fixed seeds, no new input | No C-05 decision; no NFR change; €0 | Weakest consistency; likely spends one of the two KC-04 iterations | 1 evening; fully reversible |
| D. Reference-image conditioning (IP-Adapter node) with one owner or generated reference | No training | Node in "maintenance only" mode since 2025-04-14, GPL-3.0 ([repo](https://github.com/cubiq/ComfyUI_IPAdapter_plus)), so NFR-017 needs the owner's OK; adapter-weights licence to verify (C-04); the reference image is still a new input | Node review + licence check |

Publisher-supplied character art is excluded under every option unless KC-01 and Q-016 confirm model use in writing.

## Decision
**A — bootstrap a character LoRA from pipeline-generated images curated by the owner.** It is the only option that fits two KC-04 iterations into 12 build hours without owner painting time or an unmaintained node, and its inputs remain fully traceable through run records.

Owner decision Q-036, 2026-10-17: "A. Your pipeline's own generated images, picked by me, train a character LoRA (Recommended)."

## Consequences
- C-05's explicit owner decision is given by Q-036. NFR-002 is approved and still allows only the 42 scans, so a change request amending it (through `/ai-lab:change-request`) must be approved **before the first character training**. Its new wording would allow character manifests that list only owner-kept pipeline images, each with its run-record ID, image SHA-256 and owner caption. Until then, `wclab manifest` applies NFR-002 unchanged, and the character mode is not built ([design#training-run](../03-design/design.md#training-run)).
- Generating bootstrap candidates trains nothing, so it needs no NFR-002 change, but it is Stage 2 work: it starts only after KC-03 and KC-01 have both passed and counts against Stage 2's 12 h (brief Scope, Q-031; RISK-011). `wclab queue` refuses the `character-bootstrap` and `publisher-set` purposes until the owner has written `publishers/stage2-open.txt` ([design#w3-character-set](../03-design/design.md#w3-character-set)). Bootstrap images are ordinary W1 outputs with run records (`purpose: character-bootstrap`). Training on them is what needs the change request.
- Generator artifacts can be learned, so the owner's curation (10–20 consistent images without visible artifacts) is part of each KC-04 iteration ([design#w3-character-set](../03-design/design.md#w3-character-set)).
- The character manifest and the run records of W3 images name the input set, and their hashes go to the USB backup (NFR-015).
- If KC-04 fires, the character LoRA is not used. Options B, C and D are not built.
- The retouched publisher master is archived with the pre-retouch run record (C-12 fallback), and NFR-004's delivery check applies.
