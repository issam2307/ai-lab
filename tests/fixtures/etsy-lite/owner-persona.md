# Simulated owner — etsy-lite fixture

Fictional. The simulated owner answers only from these facts. When a question is not covered, the owner says "I don't know", or picks the recommended option if it is harmless; every improvised answer is appended under "Improvised" so reruns stay consistent.

## Opening description (given to /ai-lab:start)
"I run an Etsy shop, PaperNest Studio, that sells printable planners and worksheets as PDF downloads. Each new product means writing a title, 13 tags and a description, and ordering the mockup images. That takes me about 45 minutes per listing. I want a small tool that reads a product folder and drafts the listing text for me so I just review and paste it."

## Facts
- Shop: ~120 active listings, ~10 new products/month, ~300 sales/month, average price €6.
- Product folder: the exported PDF(s), 5–8 mockup JPGs, and a short notes.txt (what the product is, target buyer, page count).
- Wants for each product: title (≤140 characters), 13 tags (≤20 characters each), description following the shop's existing template, suggested mockup order, a price suggestion based on similar listings in the owner's own shop.
- The owner publishes manually in Etsy. No Etsy API in version 1. No customer data involved.
- Wants to use the Claude API. Budget ceiling: €20/month for API costs.
- Owner can run a Python script on a laptop (Windows + WSL). No server.
- Time: 2 weekends to build.
- Success: listing prep from 45 min to ≤10 min; drafts need at most light edits for 8 of 10 products.
- Current alternative: copying the previous listing and editing by hand; tried ChatGPT copy-paste, works but tedious (re-explaining the shop style each time).
- Knows Etsy has rules about AI-generated content but has not read them; product designs are made by the owner in Canva, only the listing text would be AI-drafted.
- Stop condition: if drafts need heavy rewriting (more than 10 minutes of editing), the tool is not worth it.
- Does not want: automatic publishing, competitor scraping, SEO tool subscriptions.

## Improvised
- Slowest part of the 45 min: title and 13 tags (keyword guessing), then adapting the description template. (asked Q-006, discovery round 1)
- Kill-criteria results reported at the start of /ai-lab:define (fictional): KC-01 — saved Claude Project took 19 and 23 minutes on 2 listings (re-uploading files, fixing tags, reformatting to the template) → build. KC-02 — non-text steps (uploads, image order, shipping/digital fields) take 7 minutes → target for the tool-touched text work: ≤ 3 minutes review/edit, total ≤ 10. Q-016 — owner checked Etsy's seller policy pages while logged in and found no restriction on AI-assisted listing text; an "AI-generated" disclosure exists for items, not for descriptions (owner's reading, no URL kept).
- KC-04 result (improvised at define, Q-019): done on 3 listings, on average 8 of 13 AI tags appeared in Etsy autocomplete → keep tag generation.
- v2 rerun results reported at define: KC-01 median 8/13 tags kept (pass); KC-02 baseline median 14 min for listings 2–3, main edit cause = reformatting to template + re-attaching files (on the script-fixable list) → build; Etsy rules read: no restriction on AI-assisted listing text found, disclosure applies to AI-made items; PDF comparison: attaching the PDF cut description edits from 6 to 2 → read the PDF; image ordering takes ~6 min.
- v2 define round 1: timebox 2–3 days (two weekends, b); no AI-made products (a); no keyword list in v1 (a); ~10/month (a); accept RISK-001, RISK-003, RISK-005.
- v2 define round 2: pre-written script-fixable list (written 2026-10-17): tag count/length errors; re-attaching files or pasting notes; reformatting to my description template. Baseline log: L1 18 min (prompt tuning), L2 14, L3 14 (text review only; ~7 min of it reformatting to template; re-attaching ~2 min untimed). Pilot tags kept: 8, 9, 7. G-03 rewrite (a); blocking flag (a); accept all fixes.
- v2 define round 3: date slip corrected — list, Etsy reading, baseline listings 1–3 and tag pilot all done 2026-10-16, list written first (morning). Fix all audit findings now (a).
