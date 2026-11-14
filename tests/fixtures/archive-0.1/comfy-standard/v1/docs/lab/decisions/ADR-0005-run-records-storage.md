---
id: ADR-0005
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0005: File-based run records and data root, written by `wclab`

## Context
Every kept image needs a complete run record (R-006, NFR-005), a keep mark and a review date (R-003, NFR-019), a disclosure (R-013) and an archived master next to it (R-008). One design ID must link candidate → master → listing in ≤ 1 lookup (NFR-013). A workflow using an unregistered component must be refused (R-009). Rejected images are purged at 90 days while their records are kept forever (NFR-014). Everything is copied weekly to USB (NFR-015) without credentials (NFR-023). Code goes to a private git remote, images and weights do not (Q-035). The operator follows copy-paste steps (Q-032) and has ~6 h/week (C-09).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| **A. JSON run record per candidate + CSV logs under one data root; a stdlib + Pillow CLI (`wclab`) run with ComfyUI's embedded Python** | No new dependency in the pinned environment; records are readable in Notepad and survive any tool change; backup = folder copy; the design folder is the 1-lookup unit | Consistency is enforced by `wclab` checks, not by a database | €0; plain files, trivially migrated |
| B. SQLite database for records and logs | Queries and constraints | A binary file to back up and inspect; the owner cannot read or fix it by hand | €0; needs an export to undo |
| C. Metadata custom node inside ComfyUI | Records written at generation time | Custom node (RISK-002, NFR-017); cannot record env lock, register hashes, keep marks or masters | €0; adds a dependency |
| D. Owner-maintained spreadsheet | No code | Manual hashes and versions: error-prone; fails NFR-005 completeness at ~200 candidates/month | Owner time every design |

## Decision
**A.** `wclab` reads the API graph that ComfyUI embeds in each PNG, adds the env lock and the register hashes, and writes `<id>.run.json` next to the image. It refuses to write a record, and so blocks export, when any model file or node class has no register row. `queue`/`finalize` run the same preflight before posting (R-009). The deciding reason: it adds nothing to the pinned runtime and the owner can read every record.

## Consequences
- Data-root layout, IDs and record fields as in [design#data](../03-design/design.md#data), including `custom_nodes` (name, repo, commit, register ID; `[]` in Stage 1) for R-006 / NFR-005. The candidate ID goes into the Shopify SKU (NFR-013). `record` moves outputs from ComfyUI's `comfy-out/` into the design folder.
- R-009's "refuse to run": the ComfyUI UI can load any file in the model folders, so refusal is enforced by keeping unregistered files out. An unregistered model file or custom node makes `doctor` block the session, and `queue`, `finalize`, `record` and `export` repeat the check and stop ([design#operability](../03-design/design.md#operability)). The UI remains usable for exploration with registered files, but an image without a `wclab` record cannot pass `listing-check` (M-09).
- The license register is a CSV in git with licence text snapshots, so its history is versioned; the repo, register included, reaches the USB drive as a weekly `git bundle` (NFR-015).
- Records and masters are written by temp file + rename, and the `master` block is written last, so an interrupted run never leaves a recorded master (NFR-018).
- `wclab` is tested with stdlib `unittest` (no GPU) — [design#verification-strategy](../03-design/design.md#verification-strategy).
- The repo's `pre-push` hook and `scan-secrets` enforce the Q-035 / NFR-023 split.
