---
id: WI-008-readiness-1
type: review
subject: WI-008
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0004@1.0, ADR-0009@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, WI-008#1b513a00]
date: 2026-10-17
---

# readiness review — WI-008

## Verdict
CONCERNS — deliverable, but three independent capabilities are bundled and the journal object format WI-045 will read is not recorded.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | Three capabilities (tenant job runner with ShedLock, privacy journal writer and shipper, S3 adapter with KeyRing), two integrations, ≈500+ lines; split KeyRing and ObjectStorage first, then jobs and journal. [no Q] | /ai-lab:plan |
| 2 | major | S5 | Journal object key naming under `journal/` and plaintext layout not defined; WI-045 `replay-journal --since` and the Object listing contract consume them; add to the Privacy journal contract. [no Q] | /ai-lab:plan |
| 3 | minor | S5 | KeyRing ciphertext envelope (key ID position, nonce length) left to the executor; shared by import files, journal objects and WI-010's `totp_secret_enc`. [no Q] | /ai-lab:plan |
| 4 | minor | S5 | No S3 client library named; presign lifetime not stated (WI-041 needs 7 days, SigV4 max); make TTL a caller parameter. [no Q] | /ai-lab:plan |
| 5 | minor | AC-1, AC-3 | No AC checks the `journal-shipper` every-minute schedule or Europe/Paris in `JobsConfig`; ShedLock `lockAtMostFor` unspecified; per-tenant failure reporting in `TenantJobRunner` not stated. [no Q] | /ai-lab:plan |
| 6 | minor | risk | Rollback says journal objects "expire after 30 days", but the lifecycle rule is out of scope (WI-002/WI-046); name the rule or add "delete `journal/` by hand". [no Q] | /ai-lab:plan |
| 7 | minor | S5 | Link targets `backlog.md#shared-contracts` and `quality.md` still draft; approved at GATE-4. [no Q] | /ai-lab:plan |

Invented decisions: journal object key and plaintext format; ciphertext envelope layout; S3 client library; presign TTL; ShedLock lock durations; per-tenant job failure reporting.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
