---
id: design-audit-2
type: review
subject: 3-design
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
date: 2026-10-17
---

# audit review — 3-design (re-audit, second and last pass for GATE-3)

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

Artifacts audited: design@0.1, ux@0.1, threat-model@0.1, ADR-0001 to ADR-0011 @0.1 (after the architect revise pass and owner decisions Q-068 to Q-074). lab_check: 0 errors, 2 warnings (design.md 465 lines > 220 budget; ux.md 142 lines > 140 budget).

## Verdict
FAIL — 1 blocker, 5 majors, 12 minors (+3 unlisted). design-audit-1: #1–#14 resolved, #15 partly (held per Q-072; omissions = #8, #9 below); minors 20 resolved, 1 partly (#7), 1 not (#6). Every in-scope R and every NFR has a design answer and a verification row; threat model covers TB-1 to TB-9 and every pre-tenant entry point.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | ADR-0002#consequences; threat-model T-010; design.md#operator-console, #audit, #resources | Operator paths need tenant tables without (or before) a grant and have no named mechanism, test or threat row: (a) `POST /operator/support-sessions` looks up `support_grant` (RLS) by grantId, and the tenant-list grant badge; (b) `POST /operator/tenants/{id}/admin-invitation` writes `invitation`, `app_user` from a path tenant ID; (c) sole-Admin MFA reset (Q-061) writes `app_user`, `recovery_code`, sessions; (d) Operator events inserted into tenant `audit_event` fail `WITH CHECK`; (e) pilot metrics (Q-064) count `policy`, `reminder_batch`, `reminder_item`, `renewal_outcome`; (f) `admin-contacts.csv` reads `app_user` across tenants. T-010 claims the opposite. Same class as design-audit-1 #1. | "Operator entry points" block in ADR-0002: allow-listed `grant_lookup(grant_id)`; tenant-admin actions confined to `app_user`, `invitation`, `recovery_code`, `audit_event`, client-table policies refusing scope `operator` without a grant; metrics and contacts by a system job into non-RLS count tables; one test and one T-row each. |
| 2 | major | ADR-0009 restore runbooks; NFR-014, NFR-016, NFR-027 | A restore (RPO 24 h / 7 days) rolls back objections and suppressions (objected clients emailable again), client deletions (erasure undone), sent items back to `QUEUED` (re-sent, breaking at-most-once) and `sending_state`. No post-restore step. | Restored app starts with the account-wide pause on and the worker off; reconcile items against provider logs; replay objections and deletions from an off-database journal — or record the residual as a risk; add to the restore-test record. |
| 3 | major | design.md#secrets-and-keys; ADR-0009 runbook 2 | Only `SUPPRESSION_KEY` and the `age` key are backed up offline; the rest of `.env` (`TOTP_ENCRYPTION_KEY`, `FILE_ENCRYPTION_KEY`, DB, webhook, Stripe secrets) lives only on the instance. Instance or region loss → TOTP secrets undecryptable → every user and Operator fails mandatory MFA (NFR-002), no re-enrolment path; runbook 2 cannot meet the NFR-025 RTO. | `age`-encrypted `.env` copy offline and in the second-region bucket, refreshed at each rotation; runbook step; exercised in the even-quarter restore. |
| 4 | major | design.md#notifications; NFR-030 | Outage notices to Admins (> 1 h) are sent from the operator console, which is down in exactly that case; verification does not test it. | Ops job keeps an encrypted Admin-contact copy outside the app; notices from the OVHcloud mailbox; add to the pre-launch alert test. |
| 5 | major | design.md#reminders; ADR-0004 (partial unique index excludes `PROPOSED`) | (a) 06:00 run or "Actualiser" re-adds a policy already `PROPOSED` in the open draft; at approval the second `QUEUED` violates the unique index — approval transaction fails or is undefined. (b) A user-removed item is re-proposed into the same open draft next morning, undoing the R-012 review and inflating M-04. | Exclude policies with a `PROPOSED` or `USER`-removed item for the cycle in the open draft; define when a removed item is eligible again; unit tests. |
| 6 | major | design.md#design-added-work-c-02; C-02 | Estimate still deferred to planning while design-added work grew (Q-068–Q-071, Q-073, ADR-0011, ADR-0002 mechanisms). If planning finds > 250 h, C-02 forces the single-tenant fallback, discarding the multi-tenant design GATE-3 would approve. Audit-1 minor, unresolved. | Re-estimate the design-added work before the GATE-3 decision. |
| 7 | minor | design.md#identity-and-access vs ux.md UX-02, Flow 1 step 4 | Trial start: first TOTP verification (design) vs recovery-codes tick (ux). | Pick one event. |
| 8 | minor | design.md#pending-changes-to-approved-artifacts | Unlisted readings: NFR-023 lift also requires no complained clients; M-04 "batch opened" = last review session start; late-trial path gives up to 2 extra days vs C-09's 14; 12-month support-email retention is a new NFR-036 category. | Add rows. |
| 9 | minor | threat-model T-024 vs pending RISK-011 row, ADR-0011 | T-024 provider list omits UptimeRobot and OVHcloud. | Align. |
| 10 | minor | ADR-0007 fallback key; M-05, M-09 | Without insurer/policy-type columns, a client's separate policies sharing a renewal date collapse into duplicates and are rejected. | Flag instead of reject when key fields are empty. |
| 11 | minor | design.md#entities vs ADR-0002 schema test | `recovery_code` has no `tenant_id`/RLS and is shared with Operators — needs the non-tenant allow-list or a per-actor split. | Decide. |
| 12 | minor | design.md#background-jobs vs NFR-029 | "> 5% failed batch" alert can lag ≈ 15 min (evaluator cadence) against the 5-min alert target. | Alert at the `FAILED` transition. |
| 13 | minor | ux.md Flow 1, reset page vs T-043, design.md#data-protection | Scrubber/route-template lists name API paths, not the SPA token routes; front-end error reports can carry the token URL. | Add SPA routes. |
| 14 | minor | design.md#resources `POST /client-errors`; threat model | Unauthenticated content forwarded to Sentry — quota exhaustion or injection; no threat row; rate-limit key unspecified. | Per-IP limit; forward only with a session. |
| 15 | minor | ADR-0010; NFR-041 | HMAC seed file has no end date if a pilot never onboards; concierge objection mechanism (link target, collection) not named. | Name both. |

Unlisted minors: stale "if ADR-0011 is accepted" / "Q-073 if answered (a)" wording; setting a policy with an `UNKNOWN` item back to "to do" loses the "envoi incertain" tag and blocks reminding for that cycle; the 12-month support-mailbox purge is not in the owner-workload total.

## Coverage
All universal and saas checklist lines covered; gaps noted at findings 1 (tenant isolation, security), 2 and 3 (failure modes, privacy), 4 and 12 (operations), 14 (abuse), 6 (owner workload / hours).

## Questions for the owner
1. Operator access without a grant (#1): (a) mechanism per path in ADR-0002 as above (Recommended); (b) drop the pilot metrics page and contact export from the MVP, name mechanisms only for invitation, MFA reset, audit, grant lookup.
2. Restore (#2): (a) paused start, journal replay, provider-log reconciliation (Recommended); (b) pause plus manual reconciliation, loss of objections within RPO accepted as a risk; (c) keep as designed.
3. Hours (#6): (a) rough estimate of design-added work before GATE-3, C-02 applied now if > 250 h (Recommended); (b) estimate at planning, accept that a breach discards the multi-tenant design.
4. Outage notices (#4): (a) weekly encrypted Admin-contact export outside the app, notices from the OVHcloud mailbox (Recommended); (b) Stripe billing emails as contact list; (c) accept delayed notices.
5. Removed reminders (#5): (a) out of the open draft, eligible again only in the next draft after approval (Recommended); (b) re-added next morning with a "retiré précédemment" badge; (c) never re-proposed for that renewal.

## Owner responses
2026-10-17 — one decision for all remaining findings (gate procedure step 7).

| # | Response | Owner's words |
|---|---|---|
| 1–15 + 3 unlisted | fix now (Q-075) with the auditor's recommended fixes — #1 Operator entry points per path in ADR-0002; #2 paused restore, off-database journal replay, provider-log reconciliation; #3 encrypted `.env` copy offline and in the second region; #4 Admin-contact copy outside the app, notices from the OVHcloud mailbox; #5 exclusion rules for PROPOSED and user-removed items; all minors — in one architect revise pass; GATE-3 opens without a third audit. | "A — fix them all in one revision pass." |
| 6 | open (Q-076): the owner cannot estimate the design-added hours without an item-level breakdown; the revise pass produces that breakdown (no hours) for the owner's estimate before the GATE-3 decision. Not accepted as a risk. | "I don't know. I can't estimate those hours without an item-level breakdown." |
