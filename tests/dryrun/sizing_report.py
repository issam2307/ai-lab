#!/usr/bin/env python3
"""Sizing proof for a fixture: one row per work item with each rule of rules/sizing.md.

  sizing_report.py <fixture>/docs/lab

S1/S2/S3/S6/S7/S8 and links come from lab_check (mechanical); "Ready" is the latest
readiness-reviewer verdict (the judgment half). Prints a Markdown table.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "plugins" / "ai-lab" / "scripts"))
import lab_check as L  # noqa: E402

root = Path(sys.argv[1])
lab = L.Lab(root)
lab.run()
bad = {}
for f in lab.findings:
    if f.severity == "error":
        bad.setdefault(f.where.split(":")[0], []).append(f.code)
print("| Item | Profile | Size | ACs (1–5) | Verify on every AC | Files ≤ max | Traces | Behavior/Rollback | Links resolve | Readiness | Lines |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for d in sorted(lab.work_items(), key=lambda d: d.fm.get("id")):
    fm = d.fm
    acs = [s for s in d.sections if s.level == 3 and re.match(r"^AC-\d+\b", s.title)]
    verify = all(re.search(r"^\s*[-*]?\s*Verify:\s*\S", "\n".join(d.lines[s.start:s.end]), re.M) for s in acs)
    mx = int(lab.profiles.get(fm.get("profile"), {}).get("max_files", 0) or 0)
    nfiles = len(fm.get("files") or [])
    codes = set(bad.get(d.rel, []))
    s8 = "ok" if not ({"S8"} & codes) else "FAIL"
    links = "ok" if not ({"broken-link", "broken-anchor"} & codes) else "FAIL"
    rr = lab.records(fm.get("id"), "readiness")
    ready = rr[-1].fm.get("verdict") if rr else "-"
    if rr and lab.stale_basis(d, rr[-1]):
        ready += " (stale)"
    print(f"| {fm.get('id')} | {fm.get('profile')} | {fm.get('size')} | {len(acs)} | {'yes' if verify else 'NO'} "
          f"| {nfiles}/{mx} | {', '.join(fm.get('traces') or [])} | {s8} | {links} | {ready} | {len(d.lines)} |")
errs = sum(len(v) for v in bad.values())
print(f"\nlab_check errors on items: {errs}")
