---
id: ADR-0006
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr, risks]
last_updated: 2026-10-17
---

# ADR-0006: Cloud training fallback on RunPod Secure Cloud, prepaid, no network volume

## Context
A cloud GPU may be used only after a local attempt fails NFR-010. It is capped at ≤ €30 per run (C-08, NFR-010) and must draw from a prepaid balance with no automatic card top-up, kept within €50/month (NFR-022, Q-029). The pod, volume and uploaded paintings must be deleted afterwards (NFR-021, Q-027). The approved NFRs priced RunPod; NFR-022 requires its billing behavior to be verified in design. The paintings are the owner's unpublished work (C-05).

Verified on [RunPod billing](https://docs.runpod.io/accounts-billing/billing), 2026-10-17:
- The account balance is prepaid credit. Auto-pay must be enabled by the user with a saved card.
- At $0, all running pods stop. Pods without a network volume are terminated and their data cannot be recovered.
- Deploying needs at least 1 h of credit.
- Compute and storage are billed per second.

When a pod is terminated, its container storage is deleted by default ([RunPod guide](https://runpod.io/articles/guides/keep-data-secure-cloud-gpus)).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| **A. RunPod Secure Cloud, RTX 4090** | Single-tenant host ([guide](https://runpod.io/articles/guides/keep-data-secure-cloud-gpus)); prepaid model fits NFR-022 | Higher hourly price | $0.89/h ([pricing](https://www.runpod.io/pricing)); ≈ $2.7 at the nfr's ~3 pod-hour estimate; no commitment |
| B. RunPod Community Cloud, RTX 4090 | Cheapest | Paintings sit on an independent host's shared machine, protected by terms of service rather than isolation (same guide); hosts can go offline mid-run | $0.34/h; ≈ $1.0 per run at the same estimate |
| C. No cloud: after a failed local attempt, retry locally with lower settings (smaller rank, lower resolution) | No upload, €0 | Each retry uses one of the three KC-02 attempts and an evening; may not fix memory or time | €0; burns attempts |

## Decision
**A, used only after a failed local attempt.** The price difference (~$1.7 per run at the estimate) is small next to the €30 cap, and single-tenant hosting is the better fit for unpublished paintings.

Run procedure:
1. Top up by hand only the euro amount left under NFR-022. Verified on [RunPod billing](https://docs.runpod.io/accounts-billing/billing), 2026-10-17: new users "can start with as little as $10"; prepaid cards "should deposit at least $100 per transaction" — so top up with an ordinary debit/credit card, never a prepaid card (a $100 deposit would break the NFR-022 cap).
2. Screenshot the billing settings showing auto-pay off.
3. Deploy a pod with **no network volume**.
4. Upload the manifest subset, captions and configs through the pod's web interface; no API key is created (NFR-023).
5. Run the same sd-scripts commit and config (ADR-0003). Download each checkpoint as it is written.
6. Download the LoRA and logs, terminate the pod, and screenshot the empty pod list.
7. Log the euro amount charged and the pod-up time in `training/TA-nn/`.

Owner decision Q-038, 2026-10-17: "Secure Cloud, RTX 4090 (Recommended)."

## Consequences
- If the balance runs out mid-run, the pod is terminated and its disk lost. The top-up therefore covers the estimate × 1.5 within the cap, and checkpoints are downloaded as they appear (NFR-018).
- The cost is billed in USD and the cap is in euros: `cost.csv` records the euro amount charged to the card.
- The register gets RunPod's terms snapshot as a third-party service entry (NFR-001 covers code and weights only; this is for traceability).
