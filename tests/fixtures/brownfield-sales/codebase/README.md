# salesbook

Monthly sales summary for a small online shop that sells on several channels.

    python3 -m salesbook summary --month 2026-09 exports/

reads every order export in `exports/` (Etsy "Sold Orders" CSV, Shopify "Orders" CSV), and prints revenue and units per product and per channel for the month.

Run the tests with `python3 -m unittest discover -s tests`.
