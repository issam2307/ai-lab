---
id: brief
type: brief
status: approved
version: 1.0
depends_on: [discovery]
last_updated: 2026-10-16
---

# Brief — Sample shop

## Problem and value
Manual confirmations take 30 min/day.

## Goals
| ID | Goal (outcome, not feature) | Horizon |
|---|---|---|
| G-01 | No manual confirmation messages | 1 month |

## Success metrics
| ID | Metric | Target | Measured how | Goal |
|---|---|---|---|---|
| M-01 | Manual messages per day | 0 | run log | G-01 |

## Users and actors
Shop owner — wants time back.

## Requirements
| ID | Requirement | Priority (must/should/could) | Goal |
|---|---|---|---|
| R-001 | Send a confirmation message for each new order | must | G-01 |

## Scope
- R-001

## Non-goals
- Refunds.

## Constraints
| ID | Constraint | Source |
|---|---|---|
| C-01 | Use the platform API only | owner |

## Quality bar
| ID | Requirement (measurable) | Traces | Verification |
|---|---|---|---|
| NFR-001 | No duplicate message per order | C-01 | idempotency test |

## Risks
| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| RISK-001 | Rate limit hit | L | M | backoff |

## Assumptions carried
<!-- optional -->

## Open questions
<!-- optional -->
