---
id: WI-045-readiness-1
type: review
subject: WI-045
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0009@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-045#846e0b4b]
date: 2026-10-17
---

# readiness review — WI-045

## Verdict
FAIL — the executor would decide replay side effects (audit rows, new journal entry, Admin-change email) and how `verify.sh`'s smoke start works; the item is also more than one session.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S1 | Java CLI with four effect kinds, a restore-steps IT spanning WI-037, an ops-image script with test, `verify.sh`, three runbooks and a timed staging rehearsal with a Scaleway snapshot restore; split (a) `replay-journal` + `RestoreStepsIT`; (b) `backup-env`, `verify.sh`, runbooks, rehearsal. [no Q] | /ai-lab:plan |
| 2 | major | S5 | Replay side effects unspecified: `user_removed`/`client_deleted` through WI-014/WI-020 services (audit row, new `journal_outbox` entry, Admin-change email to `SUPPORT_ADDRESS` during restore) or applied directly. [no Q] | /ai-lab:plan |
| 3 | major | S5 | `verify.sh` "smoke start (read-only state, sending paused)": no app-wide read-only start exists (`READ_ONLY` is per-tenant and would write to the restored database); an `ops` container cannot start the app container; checksum "fixed ID-ordered sample" undefined (same phrase in ADR-0009). [no Q] | /ai-lab:plan (or /ai-lab:design if the ADR wording is the gap) |
| 4 | major | S4, AC-4 | AC-4 needs "staging up with the seeded dataset" from WI-047's `deploy/staging/seed/`; WI-047 not in `depends_on`; add the edge (wave 23 → 24, no wave change) or name another seed. [no Q] | /ai-lab:plan |
| 5 | minor | S5 | ADR-0009's offline `.env` copy: `backup-env.sh` only uploads; AC-3 does not cover producing the offline copy. [no Q] | /ai-lab:plan |
| 6 | minor | S5 | `post-restore.md` step (c) needs the exact `reconcile-sends` command; cite Q-118 and use the chosen source (known before start via WI-037's C-12 DoR line). [Q-118 resolves once applied] | /ai-lab:plan |

Invented decisions: replay side effects; smoke start and checksum sample; offline `.env` copy; staging seed source.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
