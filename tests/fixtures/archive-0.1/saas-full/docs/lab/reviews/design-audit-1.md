---
id: design-audit-1
type: review
subject: 3-design
kind: audit
verdict: FAIL
reviewer: ai-lab:gap-auditor
date: 2026-10-17
---

# audit review — 3-design

<!-- Record of an agent report, saved verbatim-in-substance by the calling skill. Append-only. -->

Artifacts audited: design@0.1, ux@0.1, threat-model@0.1, ADR-0001 to ADR-0010 @0.1, risks (new reply-to risk added, RISK-011 extended — both reverted afterwards, see Owner responses). lab_check: 0 errors, 2 warnings (design.md 552 lines > 220 budget; ux.md 181 lines > 140 budget).

## Verdict
FAIL — 1 blocker, 14 majors, 22 minors. Coverage otherwise complete: every in-scope R and every NFR has a design answer and a verification row.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | ADR-0002#consequences; design.md#tenant-context, #public-endpoints, #entities | RLS returns zero rows with no tenant set, but pre-tenant paths must read RLS tables: sign-in (`app_user` by email, R-003), `/invitations/{token}`, `/o/{token}` (`reminder_item` by objection hash, R-014), Brevo/TEM webhooks (`reminder_item` by `X-RD-Item`, R-015, NFR-027). An implementer would invent an undocumented bypass — the likeliest cross-tenant leak point; no T-nnn, no test. | Named mechanism per pre-tenant entry point in ADR-0002 (non-RLS email→tenant directory, tenant ID signed into tokens/headers, or narrow SECURITY DEFINER lookups); threat row and cross-tenant test each. |
| 2 | major | ADR-0002 vs design.md#entities | ADR requires `tenant_id not null` with one `WITH CHECK` policy per table; design has nullable `email_event.tenant_id` and null-tenant `audit_event` rows visible to Operators — inserts fail `WITH CHECK`; second policy undocumented. | Separate operator-global table or documented second policy with test. |
| 3 | major | design.md#audit, #background-jobs; ADR-0002 | `rd_app` has only INSERT/SELECT on `audit_event` (T-028) but the in-app retention job deletes audit events > 12 months (NFR-007, NFR-036). | Purge as `rd_owner` (ops container) or SECURITY DEFINER limited to rows > 12 months; test `rd_app` still cannot delete. |
| 4 | major | design.md#reminders; ADR-0004 | Approval and pre-send checks ignore policy status and renewal date: items for policies marked renewed (date rolled, R-024) or lost are still sent; items queued before a long pause are sent after it lifts, possibly past the renewal date. | On renewed/lost remove PROPOSED/QUEUED items; at approval and send check status = to do, `renewal_date = cycle_renewal_date`, not past. |
| 5 | major | ADR-0004 vs R-011 | `UNKNOWN` item (possibly delivered) → `FAILED` after 24 h → policy back to "to do" → re-proposed: a second email for the same renewal (R-011, NFR-027). | Owner question 1. |
| 6 | major | design.md#sending-and-deliverability | Per-tenant pause (NFR-023, Q-050): (a) lift when no client is bounced/complained, but the 30-day rate stays > 2% → re-pause every 15 min, flapping or stuck up to 30 days; (b) re-saving the same address clears `email_status`, an easy bypass. Whether a complaint must be honoured as an objection: verify with C-03 legal review. | Owner question 5. |
| 7 | major | design.md#reminders (`opened_at`) vs M-04 | Rolling DRAFT batch: `opened_at` set at first opening, possibly days before approval; M-04 (≤ 10 min) measures calendar time. | Measure from the last opening / review session start before approval. |
| 8 | major | design.md#book; R-013, NFR-019, NFR-013, RISK-004 | Insurer and policy type are unconstrained strings printed in every reminder — a broker can put offer text into a client email; NFR-019 allows only structured fields, no free text. | Owner question 3; confirm with C-03 legal review. |
| 9 | major | ux.md#flow-3--import-a-spreadsheet; ADR-0007 | Policy number required in the import mapping and used for duplicate detection; R-005 does not require it and R-007 doesn't list it — books without policy numbers can't be imported (M-05, M-09, RISK-010). | Owner question 4. |
| 10 | major | ADR-0010 vs NFR-014 | Concierge objections are handed to pilots to remove manually before MVP import; honouring the objection depends on a third party. | Operator seeds `suppression` HMACs at tenant creation (one-off script), recorded under NFR-041. |
| 11 | major | ADR-0009; design.md#data-protection | Encryption at rest covers snapshots, not logical backups; not shown that DB-DEV-S is Block-Storage-backed (snapshots). If autobackups are logical, NFR-008 fails. A-018 covers only retention. | Add assumption with check at DB creation (DB-DEV-S storage type). |
| 12 | major | ADR-0006#consequences | Checkout `subscription_data.trial_end` = in-app trial end; Stripe may require a minimum lead time — subscribing in the trial's last days (usual for M-06) would error; path not designed. | Verify in Stripe Checkout Sessions API reference; design the late-trial path. |
| 13 | major | design.md (none); NFR-030, NFR-037, NFR-012 | Support channel undesigned: no mailbox provider, cost, DPA or EU check, though brokers will email client details and UX Flow 1 points to support. Undeclared sub-processor. | Name the provider; add to integrations, cost additions, NFR-037 register. |
| 14 | major | threat-model.md#trust-boundaries | Concierge flow (first real client-data processing, from 2026-11-02, ADR-0010, NFR-041) has no trust boundary or threats: spreadsheets, EU bucket, Brevo contacts, owner workstation. | Add a TB with STRIDE rows. |
| 15 | major | risks.md front-matter | A new reply-to risk added and RISK-011 extended while `status: approved`, `version: 1.0` — basis `risks@1.0` no longer matches (artifact contract §2). RISK-011 provider list omits TEM and UptimeRobot. | `lab_check.py set` version 2.0 / draft / date; include `risks` in GATE-3; align list. |

Minors (22, summarised): design-added scope vs C-02's 3 h margin; ux vs design on trial start (DPA screen vs first sign-in); overseas check only on postcodes `97*` and not on the Checkout address; no latency target for the at-risk list; no 10× column for cost additions; `SUPPRESSION_KEY` not rotatable as HMAC key; URL-path tokens may be logged by Caddy; `EMAIL_ALREADY_USED` reveals cross-tenant registration; in-memory Bucket4j limits per instance; no scheduled CVE scan of the deployed image (NFR-009); client creation blocked before DPA acceptance not designed or tested (NFR-010); Stripe warnings go to one billing address, not the Admins (NFR-028); account lockout DoS absent from threat model; Brevo `blocked` event unmapped; cross-region dump never restored from production; recurring owner operations not totalled against C-05; unmatched events in the account-wide rate unclear; no named personal DB account for NFR-039; failed-dump alert path unspecified; UX-11 vs design on read-only permissions; invalid email on edit refused in ux but stored `invalid` in design; deletion may precede end of paid period.

## Coverage
All universal and saas checklist lines covered (performance, availability, security, privacy, legal, platform terms, operating cost, operations, failure modes, data, third parties, owner workload; tenant isolation, authN/authZ, GDPR, backups, latency, rate limiting, cost per tenant, accessibility, payments) — with design gaps noted at findings 1–3, 11, 12, 13.

## Questions for the owner
1. Unknown send outcome (#5): (a) after 24 h keep it counted as reminded, show "envoi incertain" in at-risk (Recommended); (b) free it, re-propose only on explicit resend with warning; (c) keep current design.
2. Q-062/Q-065 readings: (a) confirm at GATE-3 and fold text changes to R-010 and NFR-023 into the next change request with Q-066 (Recommended); (b) confirm at GATE-3 only.
3. Insurer/policy-type text (#8): (a) fixed policy-type list + insurer limits; (b) length and character limits on both (≤ 60 chars, no URLs, no "%" or "€") + template test, confirmed by legal review (Recommended); (c) leave free text.
4. Policy number (#9): (a) optional; duplicates on (insurer, policy number) when present, else (client, insurer, policy type, renewal date) (Recommended); (b) keep required, accept the risk.
5. Per-tenant pause (#6): (a) "corrected" = changed address value; lift when none bounced/complained; rate re-arms only on events after the lift; ask legal review whether complaint = objection (Recommended); (b) complaints as objections now via change request to R-015; (c) keep current design.

## Owner responses
2026-10-17. Finding #12 verified by the skill: Stripe API reference, Checkout Sessions, `subscription_data.trial_end` — "Has to be at least 48 hours in the future."

| # | Response | Owner's words |
|---|---|---|
| 1–4, 7, 10–15 | fix as proposed, one architect revise pass; minors that add no scope fixed in the same pass, the rest listed in the gate summary. #12 fix: when < 48 h of trial remain, `trial_end = now + 48 h`. #13: architect proposes and prices an EU support mailbox. | "A — fix all of them as proposed in one revision pass." |
| 5 | fix (Q-068): after 24 h an UNKNOWN item stays counted as reminded and shows in the at-risk list as "envoi incertain" for manual follow-up. | "A — stays counted as reminded, shown as \"envoi incertain\" for manual follow-up." |
| 8 | fix (Q-069): insurer and policy type ≤ 60 characters, no URLs, no "%" or "€", checked at entry and import and by a template test; confirmed in the first legal engagement. | "A — length and character limits on both fields, confirmed in the legal engagement." |
| 9 | fix (Q-070): policy number optional; duplicates on (insurer, policy number) when present, else (client, insurer, policy type, renewal date). | "A — policy number optional, with the fallback duplicate key." |
| 15 (applied differently) | The proposed fix (risks.md → 2.0 draft) is refused by lab_check (`[phase]`: approved artifacts of a completed phase must stay approved). risks.md restored to its approved 1.0 content; the reply-to risk and the RISK-011 extension are held in design.md#pending-changes-to-approved-artifacts (Q-072) for a change request; RISK-011 provider list there includes TEM and UptimeRobot. | — (skill action, to be confirmed by the owner) |
| 6 | fix (Q-071): "corrected" = the address value changed; pause lifts when no client is bounced/complained; the rate counts only events after the lift; the legal review is asked whether a complaint must be treated as an objection. | "A — \"corrected\" means the address changed; add the complaint question to the legal review." |
