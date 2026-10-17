#!/usr/bin/env python3
"""Drive one turn of a headless Claude Code session with the AI LAB plugin loaded.

The simulated owner (a human or another session) reads the printed reply, writes the
answers, and calls this script again with --resume.

  drive.py --workdir DIR --message-file FILE [--resume SESSION_ID] --log LOG.md

Prints the assistant's final text and the session id. Appends a turn record to LOG.md:
the message sent, every tool call (skills, agents with subagent_type, Bash commands,
files written), permission denials, and the final text.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / "plugins" / "ai-lab"
ALLOWED = ["Skill", "Agent", "WebSearch", "WebFetch", "Read", "Glob", "Grep",
           "Bash(python3:*)", "Bash(git log:*)", "Bash(git rev-parse:*)", "Bash(ls:*)",
           "Bash(git status:*)", "Bash(git diff:*)", "Bash(git add:*)", "Bash(git commit:*)", "Bash(git tag:*)"]

PREAMBLE = """DRY RUN — headless test of the AI LAB plugin. No human is attached, so AskUserQuestion is unavailable.
Whenever a skill tells you to ask the owner something (including gate approvals), do NOT answer for the owner and do NOT assume an answer: print the questions exactly as you would ask them — numbered, each with its options (marking "(Recommended)" or "(Likely — …)" exactly as the question protocol says), the one-line "why it matters", and multiSelect noted where it applies — under a heading `## OWNER QUESTIONS`, then END YOUR TURN immediately. The owner's answers arrive in the next message. Everything else proceeds exactly as the skill says.

"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--message-file", required=True)
    ap.add_argument("--resume")
    ap.add_argument("--log", required=True)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--model", help="model for the headless session (default: the account default)")
    a = ap.parse_args()

    msg = Path(a.message_file).read_text()
    if not a.resume:
        msg = PREAMBLE + msg
    cmd = ["claude", "-p", "--plugin-dir", str(PLUGIN), "--output-format", "stream-json", "--verbose",
           "--permission-mode", "acceptEdits", "--allowedTools", *ALLOWED]
    if a.resume:
        cmd += ["--resume", a.resume]
    if a.model:
        cmd += ["--model", a.model]
    cmd += ["--", msg]
    proc = subprocess.run(cmd, cwd=a.workdir, capture_output=True, text=True, timeout=a.timeout,
                          stdin=subprocess.DEVNULL)

    calls, denials, final, session, cost = [], [], "", a.resume, 0.0
    for line in proc.stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        session = ev.get("session_id", session)
        if ev.get("type") == "assistant":
            for block in ev.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                name, inp = block["name"], block.get("input", {})
                sub = " (subagent)" if ev.get("parent_tool_use_id") else ""
                if name == "Agent":
                    detail = f"subagent_type={inp.get('subagent_type')}"
                elif name == "Skill":
                    detail = f"skill={inp.get('skill')}"
                elif name == "Bash":
                    detail = inp.get("command", "")[:200]
                elif name in ("Write", "Edit", "Read"):
                    detail = inp.get("file_path", "")
                elif name in ("WebSearch", "WebFetch"):
                    detail = inp.get("query") or inp.get("url", "")
                else:
                    detail = json.dumps(inp)[:120]
                calls.append(f"{name}{sub}: {detail}")
        if ev.get("type") == "result":
            final = ev.get("result", "") or ""
            denials = ev.get("permission_denials", []) or []
            cost = ev.get("total_cost_usd", 0.0) or 0.0

    # total_cost_usd is cumulative for a resumed session: report this turn's share too
    prev = 0.0
    if a.resume and Path(a.log).exists():
        hits = re.findall(rf"_session {re.escape(a.resume)} · (?:turn \$[0-9.]+ · )?cost \$([0-9.]+)", Path(a.log).read_text())
        prev = float(hits[-1]) if hits else 0.0
    turn = max(cost - prev, 0.0)

    with open(a.log, "a") as log:
        log.write(f"\n\n---\n## Turn ({'resume ' + a.resume if a.resume else 'new session'})\n\n")
        log.write("### Message\n\n" + Path(a.message_file).read_text().strip() + "\n\n")
        log.write("### Tool calls\n\n" + ("\n".join(f"- {c}" for c in calls) or "- none") + "\n\n")
        if denials:
            log.write("### Permission denials\n\n" + "\n".join(f"- {d.get('tool_name')}: {json.dumps(d.get('tool_input'))[:200]}" for d in denials) + "\n\n")
        log.write("### Reply\n\n" + final.strip() + "\n")
        log.write(f"\n_session {session} · turn ${turn:.2f} · cost ${cost:.2f} · exit {proc.returncode}_\n")

    print(final)
    print(f"\n[session={session} turn_cost=${turn:.2f} session_cost=${cost:.2f} exit={proc.returncode} calls={len(calls)} denials={len(denials)}]")
    if proc.returncode != 0:
        print(proc.stderr[-2000:], file=sys.stderr)


if __name__ == "__main__":
    main()
