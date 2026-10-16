---
id: WI-001
type: work-item
status: draft
version: 0.1
depends_on: [brief]
last_updated: 2026-10-16
profile: automation
epic: none
traces: [R-001, NFR-001]
kind: new
execution: todo
risk_flags: []
files: [src/confirm.py, tests/test_confirm.py]
size: S
---

# WI-001: Send order confirmation

## Goal
Each new order gets exactly one confirmation message.

## Context
- [Brief requirements](../../02-definition/brief.md#requirements) — R-001 and NFR-001.

## Acceptance criteria
### AC-1: Message sent once
- Given a new order
- When the job runs twice
- Then exactly one message is sent
- Verify: pytest tests/test_confirm.py

## Files / components
- `src/confirm.py` — new job

## Run behavior
Cron every 5 min; idempotency key = order id; dry-run flag `--dry-run`.

## Out of scope
- Refund messages.

## Verification
pytest tests/test_confirm.py
