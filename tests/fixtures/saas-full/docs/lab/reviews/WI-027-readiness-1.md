---
id: WI-027-readiness-1
type: review
subject: WI-027
kind: readiness
verdict: CONCERNS
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0002@1.0, ADR-0010@1.0, backlog@0.1, brief@2.0, design@1.0, nfr@2.0, quality@0.1, threat-model@1.0, WI-027#060c2567]
date: 2026-10-17
---

# readiness review — WI-027

## Verdict
CONCERNS — Q-116 is recorded but not applied; seeded objections can be lost on restore, and the hash format must be fixed before the owner's irreversible step.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | major | S5 | Timing answered by Q-116 (owner writes and runs `hmac-file.sh` before 2026-12-30; item tests it unchanged and adds the loader) but not applied: files, planner decisions and AC-4 still have the executor write it; name the committed path of the owner's script as a fixed input. [Q-116 resolves once applied] | /ai-lab:plan (apply Q-116) |
| 2 | major | risk (T-050) | Under Q-116 the owner hashes and deletes plain addresses before `SuppressionHash` exists; a later `SeedHmacEqualityTest` mismatch cannot be fixed; publish fixed test vectors (whitespace, non-ASCII, bash vs Java lowercasing, `Locale.ROOT`) now in the Suppression hash contract; state the app follows the file if they differ. [Q-116 covers timing only] | /ai-lab:plan |
| 3 | major | S5 | `load.sh` writes no `objection` journal entries; ADR-0009 journals every objection for `replay-journal`, ADR-0010 deletes the HMAC file once seeded, so a restore from a pre-seed backup loses concierge objections (NFR-014); ADR-0009 not linked. [no Q] | /ai-lab:plan: `load.sh` writes `journal_outbox` rows in the same transaction; /ai-lab:change-request if judged a change to ADR-0010 |
| 4 | major | risk | `irreversible` flag missing: once seeded the DOWN block must never run and the source file is gone. [no Q] | /ai-lab:plan |
| 5 | minor | S5, AC-4 | AC-4 runs `load.sh` on local Compose but the ops image arrives with WI-043; source of `psql` and `openssl` and decryption of the bucket HMAC file unstated. [no Q] | /ai-lab:plan |

Invented decisions: whether seeded rows are journalled; scripts' runtime on local Compose; normalisation of non-ASCII addresses.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
