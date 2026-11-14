---
id: conventions
type: conventions
status: approved
version: 1.0
depends_on: []
last_updated: 2026-11-14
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
