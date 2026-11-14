---
id: WI-009-readiness-1
type: review
subject: WI-009
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0003@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-009#c17c3e92]
date: 2026-10-17
---

# readiness review — WI-009

## Verdict
CONCERNS — deliverable, but the sign-in API response contract and the `operator_user` columns later items depend on are not recorded.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | Five concerns (identity schema, filter chain and sessions, password policy, role-matrix harness, ops script), likely > ≈500 lines; candidate split: harness and principal context / password and session. [no Q] | /ai-lab:plan |
| 2 | major | S5 | `operator_user` columns not listed (design says only "totp fields"); WI-010's `AccountThrottle`, WI-010 AC-3 and WI-013 AC-3 need `failed_attempts`, `throttled_until`, `totp_last_step`, `mfa_enrolled_at`, `last_sign_in_at`; no later item migrates `operator_user`. [no Q] | /ai-lab:plan |
| 3 | major | S5 | Response bodies of `POST /session` and `GET /me` undefined; WI-010 and WI-012 SPA need principal type, MFA state, role, tenant. [no Q] | /ai-lab:plan |
| 4 | major | AC-5, S5 | `ops` image arrives in WI-043; where `ops/operator-account.sh` runs on local Compose, how it connects as `rd_owner`, which tool computes the Argon2id PHC hash are invented; its output format is a contract for WI-012's E2E setup. [no Q] | /ai-lab:plan |
| 5 | minor | S5 | Common-password list source, size and licence not named; maximum length ("≥ 64") open and must match WI-012's live rules. [no Q] | /ai-lab:plan |
| 6 | minor | AC-2 | Only identical bodies asserted; skipping Argon2 verify for unknown emails enables timing enumeration (T-005); add a dummy-hash rule or timing assertion. [no Q] | /ai-lab:plan |
| 7 | minor | AC-4 | Harness needs Admin, Member and Operator-with-grant principals before WI-012/WI-010/WI-040; state they are test-injected (with `grantId`). [no Q] | /ai-lab:plan |
| 8 | minor | S6 | Verification requires `EndpointInventoryTest` green but no AC adds cross-tenant entries for `/session` and `/me`. [no Q] | /ai-lab:plan |

Invented decisions: `POST /session` and `GET /me` response shapes; `operator_user` columns; ops script runtime, connection, hashing tool and password generator; common-password list; maximum password length; harness principal creation.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
