#!/usr/bin/env python3
"""Sizing proof for a fixture: one row per item with each mechanical rule of rules/sizing.md.

  sizing_report.py <fixture>/docs/lab

S1/S2/S3/S6/S7/S8 and links come from lab_check. The judgment half (could a builder deliver it
without inventing a decision?) is the Plan challenge, logged in challenges.md. Prints a Markdown table.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "plugins" / "ai-lab" / "scripts"))
import lab_check as L  # noqa: E402

lab = L.Lab(Path(sys.argv[1])).run()
bad = {}
for f in lab.findings:
    if f.severity == "error":
        bad.setdefault(f.where.split(":")[0], []).append(f.code)
print("| Item | Type | Size | Hours | ACs (1–5) | Verify on every AC | Files ≤ max | Traces | Behaviour/Rollback | Links | Lines |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for d in sorted(lab.items(), key=lambda d: d.id):
    fm = d.fm
    acs = [s for s in d.sections if s.level == 3 and re.match(r"^AC-\d+\b", s.title)]
    verify = all(re.search(r"^\s*[-*]?\s*Verify:\s*\S", "\n".join(d.lines[s.start:s.end]), re.M) for s in acs)
    mx = int(lab.profiles.get(fm.get("type_profile"), {}).get("max_files", 0) or 0)
    codes = set(bad.get(d.rel, []))
    print(f"| {d.id} | {fm.get('type_profile')} | {fm.get('size')} | {fm.get('hours')} | {len(acs)} "
          f"| {'yes' if verify else 'NO'} | {len(fm.get('files') or [])}/{mx} | {', '.join(fm.get('traces') or [])} "
          f"| {'ok' if 'S8' not in codes else 'FAIL'} | {'ok' if not ({'broken-link', 'broken-anchor'} & codes) else 'FAIL'} "
          f"| {len(d.lines)} |")
print(f"\nlab_check errors on items: {sum(len(v) for v in bad.values())}")
