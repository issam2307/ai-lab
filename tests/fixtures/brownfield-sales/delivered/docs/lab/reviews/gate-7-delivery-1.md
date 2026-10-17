---
id: gate-7-delivery-1
type: review
subject: GATE-7
kind: gate
verdict: approved
reviewer: owner
date: 2026-10-17
---

# GATE-7 — Delivery: release 0.4.0

<!-- One page. The owner reads only this; everything else is a link. -->

## Asking approval for
| Artifact | Version | Link |
|---|---|---|
| release-0.4.0 | 0.1 → 1.0 | [release 0.4.0](../07-delivery/release-0.4.0.md) — scope WI-001 to WI-005, readiness checks, delivery notes |

## Decisions made in this phase
- Deferred findings triaged: 11 kept for the next release (Q-022, Q-023, Q-024, Q-026 to Q-033), row 4 dropped as fixed by 5a4ea5d (Q-025) — [deferred](../deferred.md).
- Supersedes [design Operability](../03-design/design.md#operability): 0.4.0 ships without the `__init__.py` bump; `__version__` stays `"0.3.0"` until the next release (Q-037). Approving this gate confirms it.
- Version 0.4.0: a new capability over `v0.3.0`, so a minor bump.

## Open questions
- None blocking.

## Risks to accept
- Already accepted by the owner on 2026-10-17 and listed under known limitations: RISK-005 KDP header drift skipped silently (Q-034); earlier-month KDP refunds (Q-035); renamed rates file skipped silently (Q-036).
- RISK-001 to RISK-004 mitigated by accepted items (see the release note's readiness checks).

## Check and review results
lab_check: 0 errors, 0 warnings · release-check: READY, 5/5 items accepted · tests: `Ran 51 tests … OK` (2026-10-17) · gap-auditor: not required at Lite.

## Owner decision
Approved, 2026-10-17: "1. Release." — release-0.4.0@1.0.
