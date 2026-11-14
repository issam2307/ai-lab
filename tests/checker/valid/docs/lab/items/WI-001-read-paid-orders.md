---
id: WI-001
type: item
status: approved
version: 1.0
depends_on: [plan]
last_updated: 2026-11-14
type_profile: automation
traces: [R-002]
kind: new
execution: accepted
risk_flags: []
files: [mailer/orders.py, tests/test_orders.py]
size: S
hours: 1.5
base_commit: 0000000
---

# WI-001: Read paid orders

## Goal
The job knows which paid orders still need a confirmation.

## Context
- [plan § shared rules](../plan.md#shared-rules) — the sent-orders file

## Acceptance criteria
### AC-1: Only unsent paid orders
- Given an export with paid, unpaid and already-sent orders
- When the job runs
- Then only the paid orders missing from the sent-orders file are returned
- Verify: `python3 -m unittest tests.test_orders -v`

## Files
- `mailer/orders.py` — new

## Run behaviour
Trigger: a schedule every 5 minutes. Dry-run flag: `--dry-run`.

## Out of scope
- Shipping notifications.

## Verification
`python3 -m unittest -v` — all tests pass.
