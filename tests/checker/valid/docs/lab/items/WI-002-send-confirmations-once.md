---
id: WI-002
type: item
status: approved
version: 1.0
depends_on: [plan, WI-001]
last_updated: 2026-11-14
type_profile: automation
traces: [R-001, R-002, Q-01]
kind: new
execution: todo
risk_flags: [external-party]
files: [mailer/send.py, tests/test_send.py]
size: M
hours: 3
---

# WI-002: Send confirmations once

## Goal
Each paid order gets exactly one confirmation.

## Context
- [plan § shared rules](../plan.md#shared-rules) — the sent-orders file

## Acceptance criteria
### AC-1: One email per order
- Given two unsent paid orders
- When the job runs
- Then two emails are sent in dry-run mode and both order numbers are recorded
- Verify: `python3 -m unittest tests.test_send -v`

## Files
- `mailer/send.py` — new

## Run behaviour
Trigger: a schedule every 5 minutes. Dry-run flag: `--dry-run`.

## Out of scope
- Shipping notifications.

## Verification
`python3 -m unittest -v` — all tests pass.

## Rollback
Stop the schedule; delete nothing. Re-running is safe because sent orders are recorded.
