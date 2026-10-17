---
id: risks
type: risks
status: approved
version: 1.0
depends_on: [discovery]
last_updated: 2026-10-17
---

# Risk register — watercolor-lora-pipeline

<!-- Response: mitigate (link the NFR/WI/ADR) · accept (owner accepted at gate) · avoid · transfer. Status: open · closed. -->

## Risks
| ID | Risk | Likelihood (L/M/H) | Impact (L/M/H) | Response | Mitigation / link | Trigger to watch | Status |
|---|---|---|---|---|---|---|---|
| RISK-001 | Fully generated, un-retouched shop pieces may not be protected by copyright (USCO: prompts alone do not create authorship; the owner is EU-based (Q-023), where originality requires human creative choices and no CJEU ruling on AI output exists yet — [nfr](02-definition/nfr.md#compliance-and-platform-terms)), so copies could be resold freely. | M | M | accept — owner accepted for the 15-listing shop test only (challenge finding (6), 2026-10-17); reconfirmed on the EU-updated text at definition (2026-10-17: "I accept both RISK-009 and RISK-001, for the 15-listing test only."); re-decide at the end of the test | [challenge](01-discovery/challenge.md#fatal-flaw-candidates) finding (6); scope limited to 15 test listings; re-decision at KC-05 check | A copy of a shop design found for sale; the shop test ends (KC-05 check) | open |
| RISK-002 | A malicious or abandoned custom node runs with ComfyUI's privileges on the owner's PC (credential theft, cryptomining) — documented incidents on the Comfy Registry and via ComfyUI-Manager. | L | H | mitigate | NFR-016, NFR-017; [nfr](02-definition/nfr.md#third-party-dependencies) | A node update from an unknown maintainer; unexpected GPU load or outbound traffic | open |
| RISK-003 | A ComfyUI, PyTorch or GPU-driver update makes re-generation differ from the archived image, breaking the exact re-generation requirement. | M | M | mitigate | NFR-005, NFR-006, NFR-007; fallback C-12 (archived masters); KC-07 | Windows or driver update pending; any NFR-006 diff ≠ 0 | open |
| RISK-004 | Disk failure or loss of the PC destroys print masters, run records and trained LoRAs — the reprint and publisher-correction fallback disappears with them. | L | H | mitigate — weekly copy to an external USB drive kept away from the PC (Q-024); residual loss ≤ 7 days of work | NFR-015, NFR-020 | Disk SMART warnings; no successful backup in 7 days | open |
| RISK-005 | A base model, LoRA or upscaler license is misread or changes, so commercial outputs turn out not to be licensed. | L | H | mitigate | NFR-001 (license register with text snapshot); C-04 | A model page changes its license; a component is added without a register entry | open |
| RISK-006 | EU AI Act Art. 50(4) is read to cover illustrations, and a disclosure only in the description is judged insufficient. | L | L | mitigate | NFR-003 (label visible at first exposure); [nfr](02-definition/nfr.md#compliance-and-platform-terms) | Final Commission guidance on Art. 50; a complaint or platform notice | open |
| RISK-007 | A generated animal character resembles a protected character or brand (e.g. a well-known children's-book animal), leading to an IP takedown on Shopify or a publisher dispute. | L | M | mitigate | NFR-019 (owner review includes a resemblance check) | Takedown notice; buyer or publisher remark | open |
| RISK-008 | AI-assisted publisher work breaches a contract (originality warranty, character ownership, Publisher A's disclosure clause), putting ~€3,200/year at risk. | L | H | avoid | C-01, NFR-004, KC-01 | Delivery planned before written confirmations are on file | open |
| RISK-009 | Nursery-art buyers react badly to the "AI-assisted" label (lower conversion, negative reviews). | M | M | accept — owner accepted for the 15-listing test only (2026-10-17: "I accept both RISK-009 and RISK-001, for the 15-listing test only."); re-decide at the KC-05 check | Measured by KC-05; comments and complaints logged during the shop test | Negative reviews or comments mentioning AI; KC-05 result | open |
| RISK-010 | Running at ~30/month does not fit ~6 h/week next to retouching and manual listing. | M | M | mitigate | M-03 (≤ 30 min/design), M-10 (≤ 60 min/design incl. listing), KC-03, R-014 (unattended batches) | Logged minutes per design above 30 (M-03) or above 60 incl. listing (M-10) during the shop test | open |
| RISK-011 | Stage 2 (character consistency, publisher path) and the reproducibility, restore and rebuild checks do not fit the hours left after the 18-h shop checkpoint within the 6-week build. | M | M | mitigate — Stage 2 gets its own 12 h after KC-03 and KC-01 pass; KC-04 moved to 2026-11-28 (Q-031, brief Supersedes line) | C-09, C-13, KC-03, KC-04, NFR-006, NFR-015, NFR-020 | Logged build hours > 18 before the first end-to-end shop run; KC-04 date at risk | open |
