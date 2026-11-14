#!/usr/bin/env python3
"""Build tests/checker/valid/ from scratch with lab_check.py's own commands, so approval rows
and fingerprints are real. A small automation project, stage new, in step 3 (Build):
brief, plan, conventions approved; WI-001 accepted with evidence; WI-002 approved, blocked by
an unverified fact.

  python3 tests/checker/build_fixture.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent.parent / "plugins" / "ai-lab" / "scripts" / "lab_check.py"
OUT = HERE / "valid"
LAB = OUT / "docs" / "lab"
DATE = "2026-11-14"


def lab(*args):
    p = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=OUT, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"lab_check {' '.join(args)} failed:\n{p.stdout}\n{p.stderr}")
    return p.stdout


def write(rel, text):
    p = LAB / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.lstrip("\n"), encoding="utf-8")


def sub(rel, old, new):
    p = LAB / rel
    s = p.read_text(encoding="utf-8")
    assert old in s, (rel, old)
    p.write_text(s.replace(old, new, 1), encoding="utf-8")


BRIEF = """
---
id: brief
type: brief
status: draft
version: 0.1
depends_on: []
last_updated: {d}
---

# Brief — Order mailer

## Starting point
"Send each customer a confirmation email when their order is paid, so I stop doing it by hand." Type automation and stage new, assumed (A-001).

## Evidence
| Source | What it says | Where |
|---|---|---|
| Description | Confirmations are sent by hand today | Starting point |

## Problem and value
The owner sends every order confirmation by hand, about 30 minutes a day. Customers sometimes wait hours. An unattended job gives the time back and answers customers at once.

## Goals
| ID | Goal (an outcome, not a feature) | Measured how | Target |
|---|---|---|---|
| G-01 | The owner no longer sends confirmations | Minutes per day spent on confirmations | 0 |

## Who it is for
The shop owner — wants the time back. Customers — want a quick confirmation.

## First version
| ID | Requirement (what, not how) | Must / should | Goal |
|---|---|---|---|
| R-001 | Send a confirmation email when an order is paid | must | G-01 |
| R-002 | Never send the same confirmation twice | must | G-01 |
| R-003 | A daily summary of sent confirmations | should | G-01 |

## Not now
- Shipping notifications — a separate process.

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | No more than 5 hours of build time | Owner |

## Quality requirements
| ID | Requirement (measurable) | Goal or constraint | How it is checked |
|---|---|---|---|
| Q-01 | A confirmation goes out within 5 minutes of payment for 99% of orders, at about 40 orders a day (A-002) | G-01 | Run log over one week |

Not relevant — accounts and sign-in: there are none.

## Risks
| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| K-01 | The mail service changes its free tier (A-003) | low | medium | Checked before the sending item starts |

## Stop if
| ID | Stop if | Tests which assumption | Checked by (date) |
|---|---|---|---|
| S-01 | Confirmations still take the owner more than 10 minutes a day after two weeks | G-01 | 2026-12-01 |
"""

PLAN = """
---
id: plan
type: plan
status: draft
version: 0.1
depends_on: [brief]
last_updated: {d}
---

# Plan — Order mailer

## Solution
A scheduled job reads newly paid orders from the shop's order export, sends one confirmation per order, and records each sent order so a re-run sends nothing twice (R-001, R-002).

### Order reader
Reads the export file and returns paid orders not yet recorded.

### Sender
Sends one email per order through the mail service, then records the order number.

## Decisions
| ID | Decision | Chosen | Alternative considered | Why | Cost / licence | Source |
|---|---|---|---|---|---|---|
| D-01 | Where sent orders are recorded | A local file of order numbers | A database | Fewest moving parts for R-002 | free | — |

## How it is checked
| What | Checked by | Evidence |
|---|---|---|
| Q-01 | Run log over one week | evidence record |

## Done rules
| ID | Rule | Evidence expected |
|---|---|---|
| DONE-1 | Every acceptance criterion's Verify command ran and passed | evidence record |
| DONE-2 | No test or check weakened or removed | the diff |

## Shared rules
| Rule | Definition | Used by |
|---|---|---|
| Sent-orders file | One order number per line, in `data/sent.txt` | WI-001, WI-002 |

## Item order
| # | Item | Size | Hours | Depends on | Risky because |
|---|---|---|---|---|---|
| 1 | WI-001 Read paid orders | S | 1.5 | — | — |
| 2 | WI-002 Send confirmations once | M | 3 | WI-001 | sends to customers |

**Total:** 4.5 h against 5 h (C-01).

## Coverage
| Requirement | Items |
|---|---|
| R-001 | WI-002 |
| R-002 | WI-001, WI-002 |
| R-003 | not now — the owner reads the run log instead |
"""

CONVENTIONS = """
---
id: conventions
type: conventions
status: draft
version: 0.1
depends_on: []
last_updated: {d}
---

# Conventions — Order mailer

## Commands
| Action | Command | Verified |
|---|---|---|
| Test | `python3 -m unittest -v` | available after WI-001 |

## Rules
| Trigger | Rule | Why / evidence |
|---|---|---|
| Any change to sending | Use the dry-run flag in tests | D-01 |
"""

ITEM = """
---
id: {id}
type: item
status: draft
version: 0.1
depends_on: [{deps}]
last_updated: {d}
type_profile: automation
traces: [{traces}]
kind: new
execution: todo
risk_flags: [{flags}]
files: [{files}]
size: {size}
hours: {hours}
---

# {id}: {title}

## Goal
{goal}

## Context
- [plan § shared rules](../plan.md#shared-rules) — the sent-orders file

## Acceptance criteria
### AC-1: {ac}
- Given {given}
- When the job runs
- Then {then}
- Verify: `python3 -m unittest tests.test_{slug} -v`

## Files
- `{file}` — new

## Run behaviour
Trigger: a schedule every 5 minutes. Dry-run flag: `--dry-run`.

## Out of scope
- Shipping notifications.

## Verification
`python3 -m unittest -v` — all tests pass.
{rollback}"""

EVIDENCE = """
---
id: WI-001-1
type: evidence
subject: WI-001
verdict: accepted
date: {d}
---

# Evidence — WI-001, attempt 1

## Change
`mailer/orders.py`, `tests/test_orders.py` added.

## Checks run
| Check | Command | Exit | Output excerpt |
|---|---|---|---|
| AC-1 | `python3 -m unittest tests.test_orders -v` | 0 | 3 tests OK |

## Acceptance
| Criterion or done rule | Result (met / not met / no evidence / n-a) | Evidence |
|---|---|---|
| AC-1 | met | test_reads_only_unsent_paid_orders |
| DONE-1 | met | checks run |
| DONE-2 | met | no test removed |
"""


def coverage(step):
    """One coverage row per universal-list line and per automation checklist line."""
    sys.path.insert(0, str(SCRIPT.parent))
    import lab_check
    rows = []
    for k in lab_check.coverage_keys(["automation"]):
        res = {"U9": "covered by C-01", "automation 4": "covered by R-002",
               "U8": "finding — O-001"}.get(k, "not relevant — a small order mailer with no such concern")
        rows.append(f"| {step} | {k} | {res} |")
    p = LAB / "challenges.md"
    p.write_text(p.read_text(encoding="utf-8").rstrip("\n") + "\n" + "\n".join(rows) + "\n", encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for t in ("state", "assumptions", "challenges", "deferred", "lessons", "brief"):
        lab("render", t, "--types", "automation", "--stage", "new", "--out", f"docs/lab/{t}.md")
    sub("state.md", "{{project-slug}}", "order-mailer")
    sub("state.md", '"{{command — reason}}"', '"/lab:shape — write the brief"')
    for f in ("state", "assumptions", "challenges", "deferred", "lessons"):
        sub(f"{f}.md", "{{project name}}", "Order mailer")
    sub("assumptions.md", "|---|---|---|---|---|---|---|\n",
        "|---|---|---|---|---|---|---|\n"
        "| A-001 | 1-shape | Type automation, stage new | The description is an unattended job; no code exists | Shape's first message | medium | confirmed |\n"
        "| A-002 | 1-shape | About 40 orders a day | The description says \"a few dozen a day\" | Count last month's orders | low | open |\n")
    p = LAB / "assumptions.md"
    s = p.read_text(encoding="utf-8")
    p.write_text(s.rstrip("\n") + "\n| A-003 | 1-shape | The mail service's free tier allows 100 messages a day "
                 "| Its pricing page (timed out) | WI-002 | high | unverified |\n", encoding="utf-8")
    p = LAB / "challenges.md"
    p.write_text(p.read_text(encoding="utf-8").replace("\n\n## Coverage", "\n"
                 "| O-001 | 1-shape | high | other | A confirmation for an unpaid order reaches the customer. Puts trust at risk. "
                 "Fix: send only after the order is marked paid. | yes | fixed | |\n"
                 "| O-002 | 1-shape | medium | other | No plan for a mail outage. Puts confirmations at risk. "
                 "Fix: retry for one hour, then alert. | yes | noted | \"noted, continue\" |\n"
                 "| O-003 | 1-shape | low | other | The email wording is not decided. | no | logged | |\n\n## Coverage", 1),
                 encoding="utf-8")
    coverage("1-shape")
    write("brief.md", BRIEF.format(d=DATE))
    lab("approve", "shape", "--files", "brief", "--words", "ok", "--next", "/lab:plan — design and split the work")

    lab("render", "plan", "--types", "automation", "--stage", "new", "--out", "docs/lab/plan.md")
    write("plan.md", PLAN.format(d=DATE))
    write("conventions.md", CONVENTIONS.format(d=DATE))
    write("items/WI-001-read-paid-orders.md", ITEM.format(
        d=DATE, id="WI-001", deps="plan", traces="R-002", flags="", files="mailer/orders.py, tests/test_orders.py",
        size="S", hours="1.5", title="Read paid orders", goal="The job knows which paid orders still need a confirmation.",
        ac="Only unsent paid orders", given="an export with paid, unpaid and already-sent orders",
        then="only the paid orders missing from the sent-orders file are returned", slug="orders",
        file="mailer/orders.py", rollback=""))
    write("items/WI-002-send-confirmations-once.md", ITEM.format(
        d=DATE, id="WI-002", deps="plan, WI-001", traces="R-001, R-002, Q-01", flags="external-party",
        files="mailer/send.py, tests/test_send.py", size="M", hours="3", title="Send confirmations once",
        goal="Each paid order gets exactly one confirmation.", ac="One email per order",
        given="two unsent paid orders", then="two emails are sent in dry-run mode and both order numbers are recorded",
        slug="send", file="mailer/send.py",
        rollback="\n## Rollback\nStop the schedule; delete nothing. Re-running is safe because sent orders are recorded.\n"))
    coverage("2-plan")
    lab("approve", "plan", "--files", "plan,conventions,WI-001,WI-002", "--words", "ok",
        "--next", "/lab:build — build Read paid orders")

    lab("start-item")
    lab("set", "docs/lab/items/WI-001-read-paid-orders.md", "execution=delivered")
    write("evidence/WI-001-1.md", EVIDENCE.format(d=DATE))
    lab("accept-item", "WI-001", "--decision", "accepted", "--words", "ok")
    # Freeze dates and the base commit so the fixture is stable.
    for path in LAB.rglob("*.md"):
        s = path.read_text(encoding="utf-8")
        import re
        s = re.sub(r"\d{4}-\d{2}-\d{2}", lambda m: DATE if m.group(0) not in ("2026-12-01",) else m.group(0), s)
        s = re.sub(r"(?m)^base_commit: .*$", "base_commit: 0000000", s)
        path.write_text(s, encoding="utf-8")
    print(lab("check"))


if __name__ == "__main__":
    main()
