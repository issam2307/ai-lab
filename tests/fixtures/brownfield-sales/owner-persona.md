# Simulated owner — brownfield-sales fixture

Fictional. The simulated owner answers only from these facts. When a question is not covered, the owner says "I don't know", or picks the recommended option if it is harmless; every improvised answer is appended under "Improvised" so reruns stay consistent.

## Opening description (given to /ai-lab:start)
"This is salesbook, a small Python tool I wrote last year. It reads my Etsy and Shopify order exports and prints a monthly sales summary per product and per channel. I now also self-publish coloring books and planners on Amazon KDP, and I want those sales in the same monthly summary."

## Facts
- The owner wrote the code alone, uses it once a month on a laptop (Windows + WSL, Python 3.12), no server, no other users.
- Next change: import the Amazon KDP royalty report so KDP sales appear in the monthly summary as a third channel "kdp". A sample export is in `samples/kdp-royalties-2026-09.csv` (saved as CSV from the KDP Reports page; the owner can always save it as CSV).
- KDP sells in several marketplaces and currencies (USD, EUR, GBP). The shop's own channels are in EUR. The owner wants every amount in EUR in the summary. For conversion, the owner is happy to type one exchange rate per currency per month (e.g. in a small config file); no live rates, no paid API.
- For KDP, the owner considers the royalty (what Amazon pays) the useful figure, but realises Etsy/Shopify show the price before fees. The owner wants the summary to stay comparable: if asked, prefer a separate "kdp royalty" view or a clear column label over mixing definitions silently. If unsure, "I don't know — what do you recommend?"
- Refunded units: net units should count. Refunds on Etsy/Shopify are not handled today and that's fine for now.
- Known annoyance: a Shopify export with several products in one order sometimes crashes the tool; the owner hasn't looked into it.
- Unknown CSV files in the folder are skipped silently; the owner would like a warning but it's not urgent.
- Rigor: Lite. "It's my own small tool."
- Time: a couple of evenings.
- Does not want: a GUI, a database, fetching data from Amazon automatically.

## Improvised
