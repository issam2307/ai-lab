# Lessons inbox

Lab-scoped lessons promoted from projects by `/ai-lab:retrospective`. Triage each into a plugin change (issue, ADR or direct fix), then move it to the "Processed" section.

## Pending

- 2026-10-17 · salesbook · L-006 Answers given in a later phase (Q-006/Q-007 at planning) and ADR approvals do not reach approved artifacts that still show them open or "draft" · evidence: tests/fixtures/archive-0.1/brownfield-sales/delivered/docs/lab/02-definition/brief.md (Open questions), tests/fixtures/archive-0.1/brownfield-sales/delivered/docs/lab/03-design/design.md (Decisions) · proposed: lab_check warns when an approved artifact lists a Q-id as open that another artifact records as answered; gate recording refreshes ADR status labels in design.md.

## Processed

- 2026-10-17 · salesbook · L-003 No item for release chores the design names (version bump), surfaced only at GATE-7 · evidence: tests/fixtures/archive-0.1/brownfield-sales/delivered/docs/lab/07-delivery/release-0.4.0.md · **done** (4b18603): backlog-planner adds a version-bump item per release scope; release-readiness checks the product's version string.
- 2026-10-17 · salesbook · L-004 Release triage asked 12 deferred findings one by one (11 × "later") · evidence: tests/fixtures/archive-0.1/brownfield-sales/delivered/docs/lab/07-delivery/release-0.4.0.md Q-022–Q-033 · **done** (4b18603): one table with recommended triage, multiSelect per group; risk acceptances asked individually.
- 2026-10-17 · salesbook · L-005 A mechanically wrong DoD check had no light fix path, so it was tolerated and re-raised in 4 reviews · evidence: tests/fixtures/archive-0.1/brownfield-sales/delivered/docs/lab/deferred.md, reviews/WI-00*-readiness-*.md · **done**: change-request `check-correction` light path; reviewers cite an existing deferred row instead of re-raising; review-acceptance never works around an unpassable check.
