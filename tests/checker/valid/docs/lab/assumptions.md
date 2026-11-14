---
type: log
---

# Assumptions — Order mailer

<!-- Append-only. What the lab assumed instead of asking (interaction.md §4). "Harm if wrong" is high when a wrong guess means data loss, irreversible harm, legal or licence exposure or loss of money (interaction.md §5.2); messages show the 3 most harmful. An owner answer replaces an assumption: set its status to "answered" and write the answer. -->

## Assumptions

| ID | Step | Assumption | Why it is reasonable | How to check | Harm if wrong (high / medium / low) | Status (open / answered / confirmed / wrong) |
|---|---|---|---|---|---|---|
| A-001 | 1-shape | Type automation, stage new | The description is an unattended job; no code exists | Shape's first message | medium | confirmed |
| A-002 | 1-shape | About 40 orders a day | The description says "a few dozen a day" | Count last month's orders | low | open |

## Unverified outside facts

<!-- Prices, fees, laws, licence or platform terms, API limits that could not be verified at the source. Nothing that depends on one is built before it is checked. -->

| ID | Step | Fact assumed | Source tried | Check before | Harm if wrong (high / medium / low) | Status (unverified / verified / wrong) |
|---|---|---|---|---|---|---|
| A-003 | 1-shape | The mail service's free tier allows 100 messages a day | Its pricing page (timed out) | WI-002 | high | unverified |
