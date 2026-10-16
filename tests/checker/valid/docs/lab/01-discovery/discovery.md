---
id: discovery
type: discovery
status: approved
version: 1.0
depends_on: [intake]
last_updated: 2026-10-16
---

# Discovery — Sample shop

## Problem
Owner writes each confirmation by hand.

## Interview log
| Q | Round | Question | Answer | Date |
|---|---|---|---|---|
| Q-001 | 1 | Volume? | 20/day | 2026-10-16 |

## Assumptions
| ID | Assumption | Confidence | How to test | Source |
|---|---|---|---|---|
| A-001 | API allows messaging | M | read terms | Q-001 |

## Open questions
<!-- optional -->

## Challenge
Alternatives: platform auto-reply. Verdict: go.

## Kill criteria
| ID | Kill criterion (measurable) | Tests assumption | Check by |
|---|---|---|---|
| KC-01 | API forbids automated messages | A-001 | WI-001 |

## Go / no-go
Go, 2026-10-16.
