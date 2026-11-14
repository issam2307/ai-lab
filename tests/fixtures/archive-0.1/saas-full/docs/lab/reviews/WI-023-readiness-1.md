---
id: WI-023-readiness-1
type: review
subject: WI-023
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0007@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, ux@1.0, WI-023#bf0d7341]
date: 2026-10-17
---

# readiness review — WI-023

## Verdict
CONCERNS — deliverable, but near or over the size guide, and its fixtures have no recorded owner or date before the concierge data deletion deadline.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | Two parsers (encoding fallback, separator detection), five upload refusals incl. POI hardening, header suggestion, mapping validation, cancel/expiry lifecycle, a migration, two UI steps and the example file; likely > ≈500 lines; consider splitting upload and mapping. [no Q] | /ai-lab:plan |
| 2 | major | DoR R4 | Pilots' spreadsheets must be anonymised and committed before the 2026-12-30 deletion deadline (ADR-0010, NFR-041); item is in wave 12 (≈ mid-January 2027 at 15 h/week); nobody, method or date recorded; real data committed by mistake cannot be undone; WI-024 shares this. [no Q] | /ai-lab:plan: ask the owner, record task, date, anonymisation method |
| 3 | minor | S5, S3 | No CSV library named; quoted fields handling and whether a library may be added unstated; `pom.xml` not in files. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | Client has address line 1 and 2; Flow 3 has one "address"; whether line 2 is mappable and the `PUT /imports/{id}/mapping` body keys (consumed by WI-024) unstated. [no Q] | /ai-lab:plan |
| 5 | minor | AC-5 | Unclear whether the mapping step detects unreadable sample dates or always shows the `jj/mm/aaaa` hint; test passes either way. [no Q] | /ai-lab:plan |

Invented decisions: CSV quoting and library; address line 2 as a target; mapping body shape; unreadable-date detection at mapping.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
