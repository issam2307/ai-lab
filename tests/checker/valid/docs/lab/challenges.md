---
type: log
---

# Challenges — Order mailer

<!-- Append-only. Every objection the challenger or the acceptance check raised, shown or not (interaction.md §5). The challenger reads this file and never repeats a point that is "noted" or "fixed". A "high" point is always shown (never "logged"). A "logged" point was not shown; it may be raised again only if it ranks among the 3 most severe in a later step. -->

| ID | Step | Severity | Objection (problem · what it puts at risk · fix) | Shown | Status (open / fixed / noted / logged) | Owner's words |
|---|---|---|---|---|---|---|
| O-001 | 1-shape | high | A confirmation for an unpaid order reaches the customer. Puts trust at risk. Fix: send only after the order is marked paid. | yes | fixed | |
| O-002 | 1-shape | medium | No plan for a mail outage. Puts confirmations at risk. Fix: retry for one hour, then alert. | yes | noted | "noted, continue" |
| O-003 | 1-shape | low | The email wording is not decided. | no | logged | |
