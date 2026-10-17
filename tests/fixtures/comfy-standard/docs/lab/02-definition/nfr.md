---
id: nfr
type: nfr
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-10-17
---

# Non-functional requirements — watercolor-lora-pipeline

<!-- Every row measurable and verifiable. Traces to a goal (G-nn) or constraint (C-nn). Use the profile checklists in ${CLAUDE_PLUGIN_ROOT}/profiles/ — each checklist line ends up as an NFR, a risk, or an explicit "not applicable" below. -->

## Requirements
| ID | Category | Requirement (measurable) | Traces | Verification |
|---|---|---|---|---|
| NFR-001 | compliance | 100 % of components in a commercial workflow have a register entry (name, source URL, SHA-256 or commit, license name, license-text snapshot) before first commercial use. **Model weights** (base model, LoRA, upscaler): the clause allowing commercial use of locally generated outputs is quoted. **Code** (ComfyUI core, ComfyUI-Manager, custom nodes, LoRA training tool): the license allows local commercial use, with no output restriction. 0 components without an entry. | C-04, G-04 | Register review before the first listing and at every work-item acceptance that adds a component |
| NFR-002 | compliance | Every training attempt's manifest lists only files drawn from the owner's 42 scans (file name, SHA-256, rights note "owner's own work — no publisher-set characters or commissioned art, Q-028", subset used) plus owner-written captions; 0 other images. | C-05, G-04 | Diff of manifest hashes against the hash list of the 42 scans before each attempt |
| NFR-003 | compliance | 100 % of AI-assisted shop listings show the C-11 label in the first lines of the listing description (visible at first exposure, not only in terms). | C-11, G-02 | Owner checklist before each listing goes live |
| NFR-004 | compliance | 0 AI-assisted images delivered to a publisher without KC-01 written confirmation on file; every Publisher A delivery carries the written AI-use disclosure and Publisher A's prior written approval. | C-01, G-03 | Delivery checklist; confirmations archived with the set |
| NFR-005 | reproducibility | Every run record contains: workflow JSON, SHA-256 of base model, LoRA and upscaler, ComfyUI and custom-node commit hashes, Python/PyTorch/CUDA/driver versions, prompt, seed, sampler, steps, CFG, resolution and upscale settings. | C-12, G-04 | Schema check on every run record; spot check of 3 records per month |
| NFR-006 | reproducibility | 100 % of re-generations from a run record are pixel-identical to the archived output, after a PC restart and after a ComfyUI update done under NFR-007 (KC-07). | C-12, G-04 | Pixel diff on ≥ 1 reference image per update; first proof by 2026-11-07 |
| NFR-007 | operations | ComfyUI, custom nodes and Python packages run at pinned versions/commits; GPU-driver and ComfyUI updates happen only through a recorded update procedure that ends with the NFR-006 check. | C-12 | Update log; NFR-006 result attached to each update |
| NFR-008 | performance | On the RTX 4070: ≤ 60 s per candidate at base resolution and ≤ 10 min per A3 upscale; batches may run unattended overnight (Q-025). | C-07, G-01 | Timed 20-candidate batch and 3 timed A3 upscales on the owner's PC |
| NFR-009 | performance | A 20-image candidate batch and an A3 upscale each complete within 12 GB VRAM and 64 GB RAM with 0 out-of-memory failures. Local training is attempted first; if it fails on memory or NFR-010 time, training moves to the cloud under NFR-021 (not a pipeline failure). | C-07 | One full batch, one A3 upscale and the first local training attempt run on the owner's PC |
| NFR-010 | cost | A LoRA training attempt either finishes locally in one overnight run (≤ 8 h) or costs ≤ €30 in the cloud, setup and failed attempts included. | C-08 | Timed or billed first attempt (A-010) |
| NFR-011 | cost | Total cash cost (cloud GPU, cloud storage, backup, proofs) ≤ €50/month; all-in cost per kept shop design ≤ €2 (≈ €50 / 22 designs). | C-08, G-01 | Monthly cost log during the shop test |
| NFR-012 | data | Every print master has 300 DPI metadata, an embedded sRGB ICC profile, and is PNG or TIFF; shop masters are 3508 × 4961 px (A3 portrait or the landscape equivalent), publisher masters the size the publisher specifies. | C-10 | Metadata check on every exported master |
| NFR-013 | data | Every candidate, master, run record and listing/delivery shares one unique design ID; from any master the run record, LoRA and manifest are found in ≤ 1 lookup. | G-04 | Spot check of 3 designs per month |
| NFR-014 | data | Print masters, run records, trained LoRAs, manifests and the license register are kept indefinitely; rejected candidates are deleted after 90 days while their run records are kept indefinitely (Q-026). | G-04 | Storage review monthly: 0 rejected candidates older than 90 days, 0 run records missing |
| NFR-015 | data | Masters, run records, trained LoRAs, manifests, the license register, the pinned environment description, the 42 training scans, all model weights in use (base model, upscaler) and the pinned custom-node source and Python wheels are copied weekly to an external USB drive kept away from the PC; data loss ≤ 7 days (Q-024). | G-04, C-12 | Backup log shows a copy ≤ 7 days old; one restore test of a master + run record before the first listing |
| NFR-016 | security | ComfyUI listens on 127.0.0.1 only (not reachable from the LAN or internet); ComfyUI-Manager ≥ v3.38 and ComfyUI core ≥ v0.3.76 (CVE-2025-67303, [CSA note](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-workload-exposure-cryptomining-20260408/)). | C-07 | Port check from another device; version check at each update |
| NFR-017 | security | Custom nodes installed only after review: source repo, maintainer, last-commit date, license and pinned commit recorded; no node whose requirements pull custom wheels or non-PyPI packages; nodes not updated for > 12 months need an explicit owner OK. | C-04, G-04 | Node register review per addition |
| NFR-018 | failure-modes | An interrupted or failed run never produces a master marked kept; training writes a checkpoint at least every 25 % of steps so an interruption loses ≤ 1 interval. | G-04 | Kill a run mid-way and inspect outputs |
| NFR-019 | operations | 100 % of images are reviewed by the owner before listing or delivery, including a check for resemblance to known characters or brands; nothing is published automatically (non-goal, Q-001). | G-01, G-04 | Every listing/delivery has a keep mark and review date in its run record |
| NFR-020 | operations | The pipeline can be rebuilt on a clean Windows 11 install from the pinned environment description and backups in ≤ 4 h, and reproduces a reference image (NFR-006). | C-12, G-04 | One rebuild drill before the publisher path starts |
| NFR-021 | data | Training runs locally first; a cloud run is used only after a local attempt fails NFR-010, costs ≤ €30, and ends with the pod, volume and uploaded paintings deleted (Q-027). | C-05, C-08 | Cost log and deletion confirmation per cloud run |
| NFR-022 | cost | Cloud GPU spend is drawn only from a prepaid balance topped up to at most (€50 − that month's other spend, proofs included); no card auto-top-up; when the balance cannot cover an attempt, it waits for the next month (Q-029). The provider's prepaid/auto-top-up behavior is verified against its billing documentation in design. | C-08 | Provider billing settings checked before the first cloud run; monthly cost log |
| NFR-023 | security | 0 credentials (Hugging Face token, cloud API keys) in workflow JSON, run records, manifests or backups; credentials live only in the Windows user's credential store or environment, outside project folders; every run record is scanned for token patterns before archiving. | G-04, C-07 | Token-pattern scan on all run records before each weekly backup |

<!-- Categories: performance · availability · security · privacy · compliance · platform-terms · cost · operations · failure-modes · data · third-party · accessibility · reproducibility -->

## Compliance and platform terms
<!-- optional -->
<!-- Laws, regulations and platform terms that apply, with the obligation and the NFR that covers it. -->
| Source (law / terms, with URL) | Obligation | Covered by |
|---|---|---|
| EU AI Act Art. 50(4) ([text](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-50)), "deep fake" Art. 3(60) and "deployer" Art. 3(4) ([text](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-3)), applies from 2026-08-02 (Art. 113, [text](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-113)) | A deployer (professional use) of AI generating a deep fake must disclose it; for evidently artistic works, disclosure of the existence of generated content in a way that does not hamper enjoyment. Whether watercolor animal illustrations are "deep fakes" (resembling existing objects and appearing authentic) is uncertain. Applies: the owner is established in an EU member state and sells mostly to EU buyers (Q-023), and uses the pipeline professionally. | NFR-003; RISK-006 |
| EU AI Act Art. 50(2) (same link) | Machine-readable marking of outputs — an obligation on **providers** of generative systems, not on the owner as deployer. | Not an owner obligation; noted for model choice in design |
| CreativeML Open RAIL++-M — SDXL base 1.0 ([license](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md)) — candidate base model only, chosen in design | Licensor claims no rights in outputs; lawful use only; Attachment A use restrictions (no content harming minors, no defamation, etc.); restrictions flow down to derivatives (the LoRA). | NFR-001 |
| FLUX.1 [dev] non-commercial license ([text](https://scancode-licensedb.aboutcode.org/flux-1-nc.html)) | Non-commercial; excluded by C-04 unless a commercial license is bought. | NFR-001; C-04 |
| Shopify Acceptable Use Policy ([AUP](https://www.shopify.com/legal/aup)) — checked 2026-10-17 | No clause on AI-generated content; takedowns can follow third-party IP-holder complaints; no fraud on buyers. | NFR-003, NFR-019 |
| Publisher A contract (owner's reading, A-004) | Written disclosure of any AI-generated content and approval before delivery. | NFR-004; C-01 |
| Copyright in AI outputs — USCO Part 2 ([report](https://copyright.gov/newsnet/2025/1060.html)); EU originality test needs human creative choices, no CJEU ruling on AI output yet ([Legalink, 2026](https://www.legalink.net/en/publications/newsletters/copyright-protection-for-ai-generated-creations-310/7437/)) | No obligation — a protection gap for un-retouched shop pieces. | RISK-001 |

## Operating cost
| Item | Unit cost (source) | Expected volume | Monthly cost | At 10× |
|---|---|---|---|---|
| Electricity, local GPU | RTX 4070 200 W TGP ([spec](https://m.gsmarena.com/nvidia_announces_geforce_rtx_4070_for_599-news-58229.php)); EU household average €0.29/kWh H2 2025, highest member state ~€0.40 ([Eurostat via businessnow.mt](https://businessnow.mt/malta-records-among-eus-lowest-electricity-prices/)) — an EU average, not the owner's tariff; at €0.40 the total stays ≤ €6 | ≤ 33 GPU-h/month (≤ 200 candidates × 1 min + ≤ 30 upscales × 10 min + ≤ 3 overnight trainings in test months), ≤ 0.4 kW whole PC (estimate, to be metered) ≈ ≤ 13 kWh | ≤ €4 | ≤ €13 (≈ 107 GPU-h; training does not scale) |
| Cloud LoRA training (only if a local attempt fails NFR-010; ≤ €30/run — Q-027) | RunPod RTX 4090 community cloud $0.34/h ([pricing](https://www.runpod.io/pricing)) — provider chosen in design | 0–3 attempts/month in the test, ~3 GPU-h each incl. setup (estimate, A-010) | ≤ ~$3 (USD, as billed) | ≤ ~$3 (attempts do not scale with output volume) |
| Cloud volume storage (optional) | RunPod volume disk $0.20/GB/month idle (same source) | 0 GB — pod, volume and data deleted after each attempt (NFR-021) | $0 | $0 |
| Backup (external USB drive, Q-024) | One-time drive purchase, not monthly (owner's choice of drive) | ≤ 1.6 GB/month of masters (30 × ~52 MB uncompressed A3 8-bit RGB) + models/LoRAs ≤ 30 GB once | €0 | €0 (≤ 16 GB/month still fits a common drive) |
| A3 proof prints (KC-06) | owner's print lab, not chosen yet — no unit cost quoted | 3 prints, one-time in the test month | counts against C-08 and the NFR-022 cap in that month | — |

Shopify plan costs are existing, outside this pipeline, and not counted.

## Third-party dependencies
| Dependency | Used for | Failure impact | Fallback | Terms/limits (source) |
|---|---|---|---|---|
| ComfyUI core | Workflow runtime | An update changes outputs → re-generation breaks (KC-07) | Pinned install (NFR-007); archived masters (C-12) | GPL-3.0, local use only ([repo](https://github.com/comfyanonymous/ComfyUI)) |
| ComfyUI-Manager | Installing custom nodes | Remote install of malicious nodes if exposed (CVE-2025-67303) | ≥ v3.38, localhost only (NFR-016) | [CSA note](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-workload-exposure-cryptomining-20260408/) |
| Custom nodes (chosen in design) | Character consistency, upscaling, metadata | Malicious or abandoned code; behavior drifts between versions | Review and pin (NFR-017); replace with a core node | Malicious packs on the Comfy Registry ([post-mortem](https://blog.comfy.org/p/upscaler-4k-malicious-node-pack-post)) |
| Base model (chosen in design) | Generation | License change or download removed | Local copy + hash + license snapshot (NFR-001) | Per model license (NFR-001) |
| LoRA training tool (chosen in design) | Training R-001 | Breaking change between versions | Pinned version; trained LoRA files archived | Per tool license (NFR-001) |
| Upscaler model (chosen in design) | A3 upscale R-004 | Many upscalers carry non-commercial licenses | Only license-checked models (NFR-001) | Per model license |
| NVIDIA driver / CUDA / PyTorch | GPU compute | Windows auto-update changes numerics → re-generation differs | Driver updates deferred; NFR-007 procedure | — |
| Cloud GPU host (only if a local attempt fails NFR-010 — Q-027) | Training, ≤ €30 per run | Community host goes offline mid-run; the 42 paintings leave the PC for the run | Checkpoints (NFR-018); pod, volume and uploaded data deleted after each attempt (NFR-021) | [RunPod pricing](https://www.runpod.io/pricing); terms checked in design |

## Not applicable
<!-- optional -->
<!-- Checklist lines judged not applicable, each with one-line reason. -->
- **Availability** — single-user tool on the owner's PC with no service to others; downtime only delays the owner's own work (rebuild covered by NFR-020).
- **Privacy** — no personal data in the pipeline: the training set is the owner's own paintings; buyer data stays in Shopify. The RISK-009 comment log records comment text without buyer names; publisher correspondence (NFR-004) is the owner's ordinary business records, outside the pipeline.
- **Accessibility** — no interface is built for anyone but the owner.
- **Likeness of real people** — subjects are animals; no faces or voices of real people are used or generated (resemblance to known characters and brands is covered by NFR-019 / RISK-007).
- **Automated safety filters / content moderation** — nothing is published automatically; every output is reviewed by the owner (NFR-019).
- **Queue / throughput SLA** — one operator, batch work; covered by NFR-008 and M-03.
