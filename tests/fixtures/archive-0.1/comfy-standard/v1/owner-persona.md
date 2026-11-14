# Simulated owner — comfy-standard fixture

Fictional. The simulated owner answers only from these facts. When a question is not covered, the owner says "I don't know", or picks the recommended option if it is harmless; every improvised answer is appended under "Improvised" so reruns stay consistent.

## Opening description (given to /ai-lab:start)
"I paint watercolor animals and sell printable nursery wall art on my Shopify store, and I license illustration sets to two small children's-book publishers. I want a ComfyUI pipeline on my own PC that generates new illustrations in my style — a LoRA trained on my paintings — keeps the same character consistent across a set, and upscales the result to print size. I'd go from about 8 to 30 new illustrations a month."

## Facts
- Hardware: one PC, Windows 11, RTX 4070 (12 GB VRAM), 64 GB RAM, 2 TB free. ComfyUI portable is already installed; the owner has used it casually (text-to-image with downloaded workflows), never trained a LoRA.
- Output: watercolor-style animal illustrations. Shop prints sell up to A3; A3 at 300 dpi = 3508 × 4961 px. Publishers want 300 dpi TIFF or PNG, sRGB.
- Volume: today ~8 hand-painted pieces/month (about 4 h each). Target 30/month.
- Publishers: two small publishers each license a set of 12 illustrations per quarter at about €400 per set. Each set features one recurring character (e.g. "Pip the fox") in 12 poses/scenes — consistency of the character across the set is their main requirement.
- One publisher's contract has a clause about AI use; the owner remembers "something about disclosure" but has not re-read it. The other contract says nothing (owner thinks).
- Training data: 42 of the owner's own scanned watercolors (owner holds all rights). The owner was also thinking of adding ~10 images saved from Pinterest "for variety".
- Base model: the owner has heard Flux looks best and SDXL is "the classic one"; doesn't know their licences. Wants to sell outputs commercially and license them to publishers.
- Budget: running locally costs only electricity. Willing to rent a cloud GPU for LoRA training if needed: up to €30 per training run, €50/month total.
- Determinism: must be able to re-generate exactly the same image later (reprints, publisher corrections).
- Quality judge: the owner. "Good enough" = the owner would put it in the shop without retouching for at least 6 of 10 generations of a prompt; for publisher sets, retouching up to 30 min per image is acceptable.
- Time: about 6 hours a week in the evenings, wants a working pipeline within 6 weeks.
- Stop condition: if after 3 LoRA training attempts fewer than 6 of 10 test images match the style (owner's judgment), stop and keep painting by hand.
- Does not want: a web app, selling or sharing the LoRA, automatic posting to Shopify or social media, any photos of real people.
- Rigor: "Because publishers and contracts are involved, I want the Standard level of rigor, not the lightest one."

## Improvised
- Slug at /ai-lab:start (GATE-0): picked recommended 'watercolor-lora-pipeline'.
- Demand evidence for 30/month (/ai-lab:discover round 1, Q-008): "I believe a bigger catalogue will sell more, but I haven't tested it."
- Role of generated images (/ai-lab:discover round 1, Q-005): shop = fully generated, best picks, no retouching; publisher sets = AI draft + up to 30 min retouching (derived from persona quality-judge fact).
- Shopify listing wording for generated pieces (/ai-lab:discover round 2, Q-013): picked recommended "AI-assisted, generated from my original watercolors".
- Shop monthly revenue (/ai-lab:discover round 3, Q-015): "I don't know".
- Character ownership (/ai-lab:discover round 3, Q-016): "I'm not sure what the contracts say about character ownership."
- Who accepts publisher sets / against what (/ai-lab:discover round 3, Q-017): "I don't know exactly"; main requirement = character consistency across the 12.
- Challenge responses (/ai-lab:discover challenge round 1): contracts = Test it first + result "Publisher A requires written disclosure of any AI-generated content and approval before delivery; Publisher B silent; nothing asked in writing yet"; shop demand = Test it first (no export done yet); scope = Shop-only test first; copyright = accept risk for 15-listing test; base-model licence = Constrain (commercial-use licences only).
- Challenge responses (/ai-lab:discover challenge round 2): A3 quality = Test first but with persona stop condition (3 attempts, 6/10); exact re-generation = Test it first (keep hard requirement); budget = Continue; character consistency = Test first once contracts cleared; time = Test first (log hours, KC-03).
- AI-label buyer reaction (/ai-lab:discover challenge round 3): Test it first. Kill criteria: kept all KC-01..KC-07 (KC-02 in owner's words: 3 attempts, 6/10).
- /ai-lab:define brief round 1: publisher path = in scope gated on KC-01; publisher demand growth = "I don't know yet"; time per shop design target = ≤ 30 min (recommended); must/should/could cut = keep as proposed.
- /ai-lab:define NFR round: backup = external USB weekly (recommended); established = EU member state, buyers mostly EU; cloud upload = local first, cloud only if local fails, delete after run; machine-time = ≤60 s/candidate, ≤10 min/A3 upscale (recommended); rejected candidates = delete after 90 days, keep settings records (recommended).
- /ai-lab:define audit round: training scans show publisher characters = "None of them — I hold all rights"; Stage 2 = own 12 h, KC-04 → 2026-11-28 (recommended); cloud cap = prepaid hard cap within €50 (recommended); KC-05 comparison = hand-painted listings' first 8 weeks (recommended); accepted RISK-009 and RISK-001 for 15-listing test.
- /ai-lab:design pre-draft round: terminal comfort = "I can follow copy-paste steps"; Windows 11 edition = "I don't know"; versioning = git repo + private remote (recommended).
- /ai-lab:design ADR round: Stage 2 character input = A, pipeline's own generated images picked by owner train a character LoRA (recommended); old ComfyUI portable = retire (recommended); RunPod tier = Secure Cloud (recommended); hand-painted listing go-live dates = "I don't know them"; publisher pixel sizes = "I don't know yet; I'll ask in the KC-01 letter".
- /ai-lab:design audit round: KC-05 statistic = mean (recommended); fix majors #1,#2,#5,#6; A-016 proxy = no gap test, accept bias ("I don't know my listings' go-live dates"); NFR-009 batch = queue of 20 one-seed items (recommended); Shopify orders export = keep counts only, delete export (recommended).
- Note: design session hit the account usage limit mid-turn; owner resumed with "My answers are in my previous message. Please continue."
- /ai-lab:plan round 1: schedule overrun = keep plan, change request after GATE-4 (recommended); Stage 2 hours = inside the ~36 h; shoplog/retention after Stage 2 (recommended); blind review before A3 path (recommended); NFR-002 CR = keep WI-029/030 draft, CR during Stage 1 (recommended).
- /ai-lab:plan round 2: KC-07 date into the change request (recommended); rebuild drill = second Windows user account ("I only have one PC"); publisher size = retouch at size, export checks (recommended); listing-check SKU confirmation = add (recommended).
- /ai-lab:plan readiness round 3: accept no CONCERNS items as-is; KC-06 comparison print = existing A3 print file of a hand-painted listing, same lab (recommended); Stage 2 items stay draft until the change request (recommended).
- /ai-lab:plan rerun (outline-first) outline round: outline 45 h vs 36 h = Trim to fit (cuts 1–3, recommended); KC-07 shortfall = add ~2 h owner time in weeks 1–3 (recommended); rebuild drill moved after 11-28 = Stage 2 waits for the drill, NFR-020 kept (recommended).
- /ai-lab:plan rerun (new session) backlog review round: publisher-size masters = change request once Q-040 answered (recommended); print lab for WI-044 = not chosen yet, WI-044 stays draft; rebuild drill host = second Windows user account on the same PC (no spare SSD, consistent with earlier answer); NFR-002 CR = raise as soon as KC-01 passes (recommended); R-012 cloud fallback for character training = contingent item (recommended).
- /ai-lab:plan rerun (new session) readiness round 1: drill machine (Q-059) = fresh Windows 11 on a second partition of the existing disk (recommended; keeps NFR-020, 2 TB free); console-log segments (Q-060) = keep rule, queue posts one prompt at a time (recommended); KC-02 date (Q-061) = supersede, judged when an attempt passes or attempt 3 is scored, ≤ 2026-11-28 (recommended; rule unchanged); KC-03 hours (Q-062) = `build` only (recommended); CONCERNS accepted as-is = WI-052 only (rework risk after the NFR-002 CR).
