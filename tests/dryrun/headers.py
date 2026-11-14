#!/usr/bin/env python3
"""The step header rule (rules/interaction.md §1): the first line of every message to the owner is

  Step <n> of 4 · <Shape|Plan|Build|Ship>[ · <item or change>] · Deciding: <what>

with nothing before it. Used by drive.py on every reply, by the checker tests, and from the
command line on a saved dry-run log:

  headers.py tests/fixtures/<fixture>/dryrun-log.md     # exit 1 if a reply breaks the rule
"""
import re
import sys
from pathlib import Path

STEP_NAMES = {1: "Shape", 2: "Plan", 3: "Build", 4: "Ship"}
HEADER_RE = re.compile(r"^Step ([1-4]) of 4 · (Shape|Plan|Build|Ship)( · [^\n]+?)? · Deciding: \S")


def header_problem(message: str):
    """None when the message starts with a valid header, else what is wrong."""
    lines = [l for l in message.strip().splitlines() if l.strip()]
    if not lines:
        return "empty message"
    first = lines[0].strip()
    m = HEADER_RE.match(first)
    if m:
        if STEP_NAMES[int(m.group(1))] != m.group(2):
            return f"step {m.group(1)} is {STEP_NAMES[int(m.group(1))]}, not {m.group(2)}: {first[:80]}"
        return None
    if any(HEADER_RE.match(l.strip()) for l in lines[1:]):
        return f"text before the header: {first[:80]}"
    if first.startswith("Step "):
        return f"malformed header (needs '· Deciding: …'): {first[:80]}"
    return f"no header: {first[:80]}"


def log_replies(text: str):
    """The '### Reply' sections of a drive.py log, in order."""
    out = []
    for part in text.split("\n### Reply\n")[1:]:
        body = re.split(r"\n_session |\n---\n## Turn", part)[0]
        out.append(body.strip())
    return out


def check_log(path):
    """[(reply number, problem)] for every reply in a drive.py log that breaks the rule."""
    return [(n, p) for n, r in enumerate(log_replies(Path(path).read_text(encoding="utf-8")), 1)
            if (p := header_problem(r))]


if __name__ == "__main__":
    bad = [(f, n, p) for f in sys.argv[1:] for n, p in check_log(f)]
    for f, n, p in bad:
        print(f"{f}: reply {n}: {p}")
    sys.exit(1 if bad else 0)
