---
id: brief
type: brief
status: approved
version: 2.0
depends_on: []
last_updated: 2026-11-14
---

# Brief — Watercolor ComfyUI pipeline

## Starting point
> I paint watercolor animals and sell printable nursery wall art on my Shopify store, and I license illustration sets to two small children's-book publishers. I want a ComfyUI pipeline on my own PC that generates new illustrations in my style — a LoRA trained on my paintings — keeps the same character consistent across a set, and upscales the result to print size. I'd go from about 8 to 30 new illustrations a month.

Setup assumed: types **automation** (primary — an image-generation pipeline with ordered stages) and **digital-product** (its outputs are sold as printables and licensed as illustration sets) (A-002); stage **new** — the repository holds one empty commit (A-001).

## Evidence
| Source | What it says | Where |
|---|---|---|
| Owner's description | Watercolor animal painter; sells printable nursery art on Shopify; licenses illustration sets to two small children's-book publishers; wants a local ComfyUI pipeline with a style model trained on own paintings, one consistent character per set, upscaling to print size; 8 → 30 illustrations a month. | Starting point |
| Repository | Empty: one commit "empty project", no files. No existing workflows, models or scripts. | `git log` |
| Owner answer — existing material | "42 scans of my own watercolors, I hold all the rights." Also proposed: "about 10 images I saved from Pinterest, for variety" (third-party, K-09). "I don't know who owns the characters in the publisher sets (each set has one recurring character, like "Pip the fox")." | Shape reply, 2026-11-14 |
| Owner answer — contracts | "one publisher's contract has a clause about AI use — I remember "something about disclosure" but haven't re-read it; the other contract says nothing about it, I think." | Shape reply, 2026-11-14 |
| Owner answer — hardware | "My PC has an RTX 4070 with 12 GB." | Shape reply, 2026-11-14 |
| Pinterest Terms of Service | Whoever posts content keeps all rights in it and must have the rights to post it; posting grants Pinterest and its users a licence to use it on the service. Saved images therefore belong to their creators, who may not be the person who pinned them. | [policy.pinterest.com/terms-of-service](https://policy.pinterest.com/en/terms-of-service) — scope outside Pinterest unverified (A-025) |
| US Copyright Office, *Copyright and AI, Part 2: Copyrightability* (29 Jan 2025), via law-firm summaries | Human authorship is required; prompts alone are not enough; human-made inputs that stay perceptible in the output, and human selection/arrangement or modification, can be protected, case by case. | [Jones Day summary](https://www.jonesday.com/en/insights/2025/02/copyrightability-of-ai-outputs-us-copyright-office-analyzes-human-authorship-requirement) |
| SDXL 1.0 model card | Released under CreativeML Open RAIL++-M: use and redistribution allowed, commercial use included, subject to use-based restrictions. | [Hugging Face](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) |
| FLUX.1 [dev] licence | Non-commercial licence for the model: revenue-generating use of the model needs a separate paid self-hosted commercial licence from Black Forest Labs; the licence claims no ownership of outputs. | [Licence copy](https://open.windriver.com/info/uni-license-list/licenses/flux-1-nc.html), [BFL commercial licence](https://help.bfl.ai/articles/9272590838-self-serve-dev-license-overview-pricing) |
| ComfyUI licence file | GPL-3.0; community add-on nodes carry their own licences. | [LICENSE](https://github.com/Comfy-Org/ComfyUI/blob/master/LICENSE) |
| Shopify Help Center — Digital Downloads | Files per variant up to 5 GB combined; up to 500 MB per file added from the product page. | [help.shopify.com](https://help.shopify.com/en/manual/products/digital-service-product/digital-downloads) |
| Shopify Acceptable Use Policy | No rule on AI content or disclosure; forbids defrauding buyers and anything illegal where the merchant does business. | [shopify.com/legal/aup](https://www.shopify.com/legal/aup) |
| Security reports on ComfyUI | The ComfyUI_LLMVISION add-on node stole browser passwords and card details (June 2024); ComfyUI instances reachable from the network were hijacked in 2026. | [Gigazine](https://gigazine.net/gsc_news/en/20240611-comfyui-llmvision-malware), [CSA research note](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-workload-exposure-cryptomining-20260408/) |
| Hosted alternatives | Adobe Firefly custom models (trains on 10–30 own images, paid plan credits), Scenario (custom models from $45/month), Krea (style training from $9/month) — all require uploading the paintings. | [Firefly](https://www.adobe.com/products/firefly/features/custom-models), [Scenario](https://scenario.com/pricing), [Krea](https://www.krea.ai/pricing) |

## Problem and value
The owner paints every illustration by hand, which caps output at about 8 a month across the Shopify store and two publisher licences. Demand for more designs and fuller sets exceeds what hand painting allows. A pipeline on the owner's own PC that produces new pieces in the owner's watercolor style, keeps one animal character consistent across a set and delivers print-size files could raise output to about 30 a month while the owner keeps final say on every piece.

## Goals
| ID | Goal (an outcome, not a feature) | Measured how | Target |
|---|---|---|---|
| G-01 | The owner releases far more finished illustrations each month without working more hours. | Count of finals the owner approves per month in the run log, and the owner's logged minutes of touch-up per final. | ≥ 30 approved finals in one month by 2027-03-31 (A-008), with ≤ 90 minutes of owner work per final (A-009). |
| G-02 | New pieces read as the owner's own watercolor paintings. | Owner's mixed check on the reference set: 10 generated pieces mixed with 10 held-out own paintings; the owner marks each "would sell as mine without repainting". | ≥ 7 of 10 generated pieces pass (A-010). |
| G-03 | One character stays recognisably the same across a set. | For a set of 6 scenes of one character, the owner counts the pieces where markings, proportions and colours match the character sheet. | ≥ 5 of 6 (A-010). |
| G-04 | Every final is ready for print at the sizes sold and licensed. | Pixel size checked against the size list at 300 pixels per inch; owner inspects at 100 % zoom for invented textures or smeared edges. | 100 % meet size; ≥ 9 of 10 have no visible flaw (A-010). |

## Who it is for
- The owner (the only operator) — needs to turn ideas into finished, print-size watercolor pieces faster, with full control over what leaves the PC.
- Shopify buyers of printable nursery art — need files that print sharply at the sizes they buy and look like the shop's hand-painted style.
- The two children's-book publishers — need consistent characters across a set, at their page size, under the rights their contracts expect (K-01).

## First version
| ID | Requirement (what, not how) | Must / should | Goal |
|---|---|---|---|
| R-001 | Train a style model on the owner's own paintings, keeping the list of paintings used and the training settings. | must | G-02 |
| R-002 | Generate a new illustration in the owner's style from a written scene description. | must | G-01, G-02 |
| R-003 | Keep one named character consistent across all illustrations of a set, from a character reference the owner made and owns (publisher-set characters wait for K-01 and K-10). | must | G-03 |
| R-004 | Enlarge a chosen illustration to each print size on the size list, meeting the print goal's flaw threshold. | must | G-04 |
| R-005 | Run a whole set (for example 6 scenes of one character) from one scene list, without the owner present. | should | G-01 |
| R-006 | Save with every output the settings that made it (description, seed, models and versions) so it can be made again. | must | G-01 |
| R-007 | Nothing leaves the PC on its own: the owner reviews, picks and touches up; publishing to Shopify and sending to publishers stay manual. | must | G-01 |
| R-008 | End each run with a report of what was asked for, what was produced, and what failed or is missing. | should | G-01 |

## Not now
- Automatic Shopify listing, upload or mockup images — publishing stays manual (R-007); revisit once quality is proven.
- Automatic delivery to publishers — contracts first (K-01).
- More than one style model — one watercolor style proves the idea.
- Generating on rented or cloud machines — the owner asked for their own PC (C-01).
- Animation, video, colouring pages or other products — outside the stated need.
- Selling or sharing the style model — rights and licence questions not needed for the first version.
- The ~10 images saved from Pinterest in the training set — their rights belong to their creators; the owner accepted leaving them out (K-09, O-018).
- Training and checking character models (R-003), and remaking and cleaning up finished sets — after the working pipeline, to fit the owner's 6 hours a week (CR-001). The pipeline still refuses characters that are not owner-made.
- Pipeline work on publisher-set characters such as "Pip the fox" — ownership unknown (K-10) and one contract has an AI clause not yet re-read (K-01).

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Everything runs on the owner's own PC; no images or paintings are uploaded to outside services. | Description |
| C-02 | Built on ComfyUI (a free, open-source app that runs image models as connected steps). | Description |
| C-03 | The style model is trained only on the owner's own paintings: the 42 scans the owner holds all rights to. | Description; owner answer; Q-02 |
| C-04 | No paid services or subscriptions in the first version; any spending needs the owner's explicit yes. | A-011 |
| C-05 | Owner time for this project: about 6 hours a week, in the evenings. | Owner answer, Plan (CR-001) |
| C-06 | The PC has an NVIDIA RTX 4070 graphics card with 12 GB of video memory. | Owner answer (A-004) |
| C-07 | The owner wants a working pipeline within 6 weeks (by 2026-12-26, about 36 hours of owner time including the owner's own tasks, A-061). The plan needs about 60 hours, so the owner accepted: by 2026-12-26 a checked PC and a trained, backed-up style model; the full working pipeline about 2027-01-26 (O-034, O-035). | Owner answer, Plan (CR-001) |

## Quality requirements
| ID | Requirement (measurable) | Goal or constraint | How it is checked |
|---|---|---|---|
| Q-01 | Every model, add-on node and enlarging model used has a recorded source and licence that allows selling the outputs and licensing them to publishers; zero "non-commercial" components. | G-01 | Licence table in the plan, one row per component, each with a link. |
| Q-02 | Only paintings the owner made and holds the rights to go into training (from the 42 scans), and only owner-made characters are used as character references; nothing saved from Pinterest or other sites; the list is kept with the style model. | C-03 | Training list and character references checked against the owner's answer on existing material. |
| Q-03 | Re-running never overwrites an approved final; a re-run writes a new numbered version. | G-01 | Run the same set twice; the first run's files are unchanged. |
| Q-04 | Runs are repeatable: ComfyUI, add-on node and model versions pinned; workflow files under version control; same settings on the same PC give a visually identical image. | G-01 | Re-make 3 saved outputs from their settings and compare. |
| Q-05 | A reference set — 10 own paintings never used in training plus 10 fixed test scene descriptions — is kept apart and used only to measure style and character goals. | G-02, G-03 | Reference list stored separately; training list contains none of it. |
| Q-06 | Failures are visible: the run report flags any missing, blank or cut-off file; the owner can stop a batch at any point without leaving half-written finals. | G-01 | Force one failure in a sample run; the report flags it. |
| Q-07 | Each final can be traced to its run, settings and style-model version; paintings, training list and style models are backed up off the PC. | G-01 | Pick 3 finals and trace each back. |
| Q-08 | Size list: nursery prints at 8×10, 11×14, 16×20, 18×24 and 24×36 inches at 300 pixels per inch, in both orientations; publisher pages to each publisher's spec sheet. | G-04 | Size check on every final (A-005, A-006). |
| Q-09 | Every final for the Shopify shop fits the digital-download file limit. | G-04 | File size check against the verified limit (A-017). |
| Q-10 | Each output carries an "AI-assisted" flag in the run log, and it is disclosed wherever Shopify's rules or a publisher contract require it. | G-01 | Flag present on every output; disclosure rule checked (A-016, K-01). |
| Q-11 | Any account token used to download models is stored outside the project files. | C-01 | Search the project for tokens. |
| Q-12 | Before the first AI-assisted piece is listed, its listing wording and buyer licence are checked: neither claims hand-painting nor rights the owner may not hold, and the law that applies to the owner and the buyers is recorded (A-020). | G-01 | A listing check, signed off per listing before it goes live. |
| Q-13 | The PC stays safe: ComfyUI add-ons only from a recorded list, each fixed to a version checked before install; model files only in the `.safetensors` format (holds data, cannot run code); ComfyUI reachable from this PC only, never from the network. | C-01 | List installed add-ons and model files against the recorded list; confirm ComfyUI listens on this PC only. |
| Q-14 | Every final keeps the untouched generated image, the owner's touched-up layered file and the minutes the owner spent on it. | G-01 | Trace 3 finals and find all three records. |

Not relevant:
- Rate limits, quotas and retries of paid services — everything runs locally (C-01, C-04).
- Running cost per output — no usage-billed services (C-04); electricity only.
- Refund policy, sales tax, channel fees — the shop's existing setup is unchanged by this pipeline; buyer licence text and consumer law are covered by Q-12.
- Book identifiers and cover calculators — the publishers handle book production; only page specs apply (Q-08).

## Risks
| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| K-01 | One publisher contract has a clause on AI use ("something about disclosure", not re-read); the other is believed silent (A-026). Using the pipeline for those sets could breach a contract and cost licensing income. | high | high | Owner re-reads both contracts before any publisher set; until then, pipeline output goes only to the Shopify shop (A-015). |
| K-02 | Purely machine-made parts of an image may not be protected by copyright (US Copyright Office, Jan 2025), which weakens what the owner can license and protect against copying. | high | high | Keep a real hand-finishing step recorded per final (Q-14); get legal advice before licensing AI-assisted sets. |
| K-03 | A popular base model (for example FLUX.1 [dev]) needs a paid licence for commercial use — picking it by default would breach its licence. | medium | high | Plan chooses only components whose licence allows commercial use, cited (Q-01). |
| K-04 | The PC cannot train the style model or enlarge to 24×36 inches, leading to a graphics-card purchase or rented machines. | medium | medium | First item checks the PC; any spending needs an explicit yes (C-04). |
| K-05 | Watercolor texture, granulation and soft edges are hard to reproduce from a small set of paintings; pieces look generic. | medium | high | Measured early on the reference set (G-02); stop-if S-01. |
| K-06 | The character drifts (markings, colours, proportions) across a set. | medium | medium | Character reference approach measured with G-03 before batch work. |
| K-07 | Buyers or publishers react badly to AI-assisted art in the nursery niche. | medium | medium | Disclosure decided per channel (Q-10); start with a small batch. |
| K-08 | Enlarging invents textures that do not look like real watercolor at print size. | medium | medium | 100 % zoom check (G-04). |
| K-09 | Images saved from Pinterest belong to their creators; training a style model for sold and licensed work on them could infringe their copyright and taint every output of that model. | high | high | Leave them out; train only on the 42 own scans (Q-02, O-018). |
| K-10 | Publisher-set characters such as "Pip the fox" may belong to the publisher or the author, not the owner. | medium | high | Not used in the pipeline until ownership is confirmed from the contracts (A-023). |
| K-11 | Community ComfyUI add-ons or model files run harmful code on the PC holding the Shopify login and the only scans (2024 add-on stole passwords and card details). | medium | high | Q-13. |

## Stop if
| ID | Stop if | Tests which assumption | Checked by (date) |
|---|---|---|---|
| S-01 | Owner's words: "if after 3 training attempts fewer than 6 of 10 test images match my style (my judgment), I stop and keep painting by hand." | The owner's style can be learned from their paintings (K-05) | 2027-01-31 (A-022) |
| S-02 | Touch-up time averages more than half the time it takes the owner to paint a piece by hand, over the first 10 finals. | The pipeline saves time (G-01) | 2027-02-28 |
