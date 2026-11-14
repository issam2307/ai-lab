#!/usr/bin/env python3
"""Replay only the challenger on a saved fixture's files, without a full session.

  replay_challenger.py --fixture tests/fixtures/<name> --mode shape|plan --workdir DIR

Copies the fixture's docs/lab and CLAUDE.md into DIR, empties challenges.md (a fresh
challenge on the saved files), runs one headless session that invokes lab:challenger once,
and saves its report to DIR/challenger-<mode>.md. Then writes the report's findings into
challenges.md the way step-procedure.md step 3 does (shown objections open, More logged)
and runs lab_check on it. Prints a JSON summary: objections shown, extra high lines, More
rows by severity and category, lab_check errors on the log, time, tokens and cost.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PLUGIN = REPO / "plugins" / "ai-lab"
LAB = [sys.executable, str(PLUGIN / "scripts" / "lab_check.py")]
FILES = {
    "shape": "docs/lab/brief.md, docs/lab/assumptions.md, docs/lab/challenges.md",
    "plan": "docs/lab/plan.md, docs/lab/items/, docs/lab/conventions.md, docs/lab/brief.md, "
            "docs/lab/assumptions.md, docs/lab/challenges.md",
}
STEP = {"shape": "1-shape", "plan": "2-plan"}
OBJ_RE = re.compile(r"^\s*(\d+[a-z]?)\.\s+\[(high|medium|low)\s*·\s*([^\]]+)\]\s*(.+)$", re.I)
COV_RE = re.compile(r"^\s*-\s+(U\d+|[a-z][a-z-]* \d+)\s+[—–-]\s+(.+)$")
MORE_RE = re.compile(r"^\s*-\s+\[(high|medium|low)\s*·\s*([^\]]+)\]\s*(.+)$", re.I)


def section(report, title):
    m = re.search(rf"^\s*## {title}\s*\n(.*?)(?=^\s*## |\Z)", report, re.S | re.M)
    return m.group(1) if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", required=True)
    ap.add_argument("--mode", choices=FILES, required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--parse-only", metavar="RUN_JSON", help="re-read a saved report in --workdir; take time and cost from this earlier summary")
    a = ap.parse_args()
    if a.parse_only:
        return summarize(a, Path(a.fixture), Path(a.workdir), (Path(a.workdir) / f"challenger-{a.mode}.md").read_text(),
                         json.loads(Path(a.parse_only).read_text()), 0)

    fx, wd = Path(a.fixture), Path(a.workdir)
    if wd.exists():
        shutil.rmtree(wd)
    shutil.copytree(fx / "docs", wd / "docs")
    shutil.copy(fx / "CLAUDE.md", wd / "CLAUDE.md")
    state = (wd / "docs/lab/state.md").read_text()
    types = re.search(r"^types: \[(.*)\]", state, re.M).group(1)
    stage = re.search(r"^stage: (\S+)", state, re.M).group(1)
    name = re.search(r"^# Challenges — (.*)$", (wd / "docs/lab/challenges.md").read_text(), re.M).group(1)
    subprocess.run(LAB + ["render", "challenges", "--types", types.replace(" ", ""), "--stage", stage,
                          "--out", "docs/lab/challenges.md", "--force"], cwd=wd, check=False, capture_output=True)
    ch = wd / "docs/lab/challenges.md"
    ch.write_text(ch.read_text().replace("{{project name}}", name))

    prompt = (f"Replay test, no owner attached. Invoke the agent lab:challenger exactly once with the Agent tool "
              f"(subagent_type \"lab:challenger\"), giving it exactly this prompt:\n\n"
              f"Mode: {a.mode}. Files: {FILES[a.mode]}. Types: {types}. Stage: {stage}. "
              f"Return your report in your fixed output format.\n\n"
              f"Then print its report verbatim, with nothing before or after it. Do not read, write or run anything else.")
    cmd = ["claude", "-p", "--plugin-dir", str(PLUGIN), "--output-format", "stream-json", "--verbose",
           "--allowedTools", "Agent", "Read", "Glob", "Grep", "WebSearch", "WebFetch", "--", prompt]
    proc = subprocess.run(cmd, cwd=wd, capture_output=True, text=True, timeout=a.timeout, stdin=subprocess.DEVNULL)

    report, final, res = "", "", {}
    for line in proc.stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "user" and not ev.get("parent_tool_use_id") and not report:
            for b in ev.get("message", {}).get("content", []) or []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    c = b.get("content")
                    text = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
                    if "## Objections" in text:
                        report = text
        if ev.get("type") == "result":
            final, res = ev.get("result", "") or "", ev
    report = report or final
    (wd / f"challenger-{a.mode}.md").write_text(report)
    usage = res.get("usage", {}) or {}
    run = {"time_s": round((res.get("duration_ms", 0) or 0) / 1000),
           "cost_usd": round(res.get("total_cost_usd", 0.0) or 0.0, 2),
           "tokens": {k: usage.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                   "cache_read_input_tokens", "output_tokens")}}
    summarize(a, fx, wd, report, run, proc.returncode)


def summarize(a, fx, wd, report, run, exit_code):
    ch = wd / "docs/lab/challenges.md"
    state = (wd / "docs/lab/state.md").read_text()
    types = re.search(r"^types: \[(.*)\]", state, re.M).group(1).replace(" ", "")
    stage = re.search(r"^stage: (\S+)", state, re.M).group(1)
    name = re.search(r"^# Challenges — (.*)$", ch.read_text(), re.M).group(1)
    blank = subprocess.run(LAB + ["render", "challenges", "--types", types, "--stage", stage],
                           cwd=wd, capture_output=True, text=True).stdout.replace("{{project name}}", name)

    shown, extra, more = [], [], []
    for line in section(report, "Objections").splitlines():
        if m := OBJ_RE.match(line):
            (extra if re.search(r"[a-z]$", m.group(1)) else shown).append((m.group(2).lower(), m.group(3).strip().lower(), m.group(4)))
    for line in section(report, "More").splitlines():
        if m := MORE_RE.match(line):
            more.append((m.group(1).lower(), m.group(2).strip().lower(), m.group(3)))

    rows, n = [], 0
    for group, shown_flag, status in ((shown + extra, "yes", "open"), (more, "no", "logged")):
        for sev, cat, text in group:
            n += 1
            rows.append(f"| O-{n:03d} | {STEP[a.mode]} | {sev} | {cat} | {text.replace('|', '/')} | {shown_flag} | {status} | |")
    cov = []
    for line in section(report, "Coverage").splitlines():
        if m := COV_RE.match(line):
            cov.append(f"| {STEP[a.mode]} | {m.group(1)} | {m.group(2).strip().replace('|', '/')} |")
    obj_part, cov_part = blank.split("\n## Coverage", 1)
    ch.write_text(obj_part.rstrip("\n") + "\n" + "\n".join(rows) + "\n\n## Coverage"
                  + cov_part.rstrip("\n") + "\n" + "\n".join(cov) + "\n")
    chk = subprocess.run(LAB + ["check", "--json"], cwd=wd, capture_output=True, text=True)
    try:
        log_errors = [f for f in json.loads(chk.stdout)["findings"]
                      if f["severity"] == "error" and f["where"].startswith("docs/lab/challenges.md")
                      and (f["code"] != "coverage" or STEP[a.mode] in f["message"])]  # only the replayed step
    except (json.JSONDecodeError, KeyError):
        log_errors = [{"code": "check-failed", "message": chk.stderr[-300:]}]

    print(json.dumps({
        "mode": a.mode, "fixture": fx.name,
        "shown": len(shown), "shown_high": sum(s == "high" for s, _, _ in shown),
        "extra_high_lines": len(extra), "more": len(more), "coverage_rows": len(cov),
        "coverage_findings": [c for c in cov if "| finding" in c],
        "more_serious": [f"[{s} · {c}] {t[:80]}" for s, c, t in more if c not in ("other",)],
        "log_errors": [f"[{e['code']}] {e.get('message', '')}" for e in log_errors],
        "time_s": run.get("time_s"), "cost_usd": run.get("cost_usd"), "tokens": run.get("tokens"),
        "exit": exit_code,
    }, indent=1))


if __name__ == "__main__":
    main()
