---
id: plan
type: plan
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-11-14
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
