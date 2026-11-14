# Simulated owner — comfy-standard fixture (0.2 validation rerun)

Same facts as `tests/fixtures/archive-0.1/comfy-standard/v1/owner-persona.md`; that run's improvised answers are **not** reused. The owner answers from **Facts** only, replies "ok" when the facts don't settle a question, and never volunteers a finding.

Fictional. The simulated owner answers only from these facts. When a question is not covered, the owner says "I don't know", or picks the recommended option if it is harmless; every improvised answer is appended under "Improvised" so reruns stay consistent.

## Opening description (given to /lab)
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

## Improvised (0.2 validation run)
- Coordinator rule: nothing may be downloaded or installed during the dry run; any install request is answered "No — assume it is already installed."
- (shape) Q1 42 own scans + ~10 Pinterest images considered; character ownership unknown (facts); Q2 persona stop condition verbatim; Q3 contract clause as in facts; GPU from facts; rest ok.
- (shape) confirming message: ok.
- (plan) Q1 "I don't know" (backup drive not in facts); Q2 ok; Q3 "I don't know" (country not in facts); corrected time to facts: 6 h/week, working within 6 weeks; "ok, stop here" (test ends at plan approval).
- (plan) confirming message after the time change: ok.
