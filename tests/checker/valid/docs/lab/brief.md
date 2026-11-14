---
id: brief
type: brief
status: approved
version: 1.0
depends_on: []
last_updated: 2026-11-14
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
