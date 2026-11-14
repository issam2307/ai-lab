---
id: ADR-0010
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0010: Concierge test mailer

## Context
The 4-week concierge test starts 2026-11-02, before any code (C-01). The owner sends broker-approved reminder batches by hand from each pilot's spreadsheet (challenge.md, Alternatives). NFR-032 requires the concierge mailer to be chosen and priced in design. NFR-041 and NFR-037 require EU storage, a recorded DPA and deletion within 30 days of the test's end. C-12 requires Brevo to be verified before the first client email through Brevo on any plan, the concierge test included. Volume is about 2 brokerages × ≈ 100 reminders per month (Q-031). The wording is the legally reviewed template with the objection link (C-03, NFR-019).

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. Brevo free plan, contacts imported from the pilot spreadsheet, one personalised campaign or transactional template per batch | €0. Also tests A-011 deliverability on the provider the MVP will use (RISK-002). C-12 already plans this check. | Depends on the C-12 verification finishing before 2026-11-02. Client data sits in Brevo contacts, so the contacts must be deleted after the test. | Free plan assumed 300 emails/day (nfr.md Third-party dependencies, unverified). €0. Reversible. |
| B. Scaleway TEM with a small owner script reading the spreadsheet | €0 within 300/month free, then €0.25 per 1,000 ([Scaleway pricing](https://www.scaleway.com/en/pricing/managed-services/)). Scaleway is already a sub-processor. | About 3–5 h of owner scripting before 2026-11-02, outside the backlog. No campaign UI. Same third-party-sending check (A-023). | ≈ €0. Reversible. |
| C. Mailjet free plan | 6,000/month, 200/day | New sub-processor and DPA. EU data location not shown on the pricing page ([Mailjet pricing](https://www.mailjet.com/pricing/)). | €0. Reversible. |

## Decision
**Option A**, with B as the fallback if the C-12 check of Brevo fails or slips past 2026-10-30. Owner decision Q-060, 2026-10-17. The deciding reason: it costs nothing, needs no code, and measures deliverability on the MVP's own provider.

**After CR-001** the TEM fallback stays, as a concierge-only fallback:
- CR-001 cut the MVP's TEM *standby* (ADR-0005, Q-083), not Q-060, which no CR-001 answer supersedes.
- The fallback is owner scripting before coding, outside the 248 h backlog, so keeping it costs no C-02 hours.
- It still protects the concierge start date (2026-11-02), which C-01 and KC-05 hang on, if the Brevo check slips.
- It no longer rehearses an MVP standby.

If the fallback is used, the A-023 check (Scaleway's DPA covers TEM, sending for third parties allowed) is done before its first email. If Brevo's C-12 check fails outright, the MVP itself needs a change request (C-08), whatever mailer the concierge used.

## Consequences
- Before 2026-11-02: C-12 check done, the Brevo DPA recorded with date and data location (NFR-037, NFR-041), the sending domain authenticated (SPF, DKIM, DMARC, NFR-023), the template carrying the objection link, and the processor record covering the concierge (NFR-011).
- The pilot spreadsheets are stored only in EU storage (a private Scaleway bucket, client-side encrypted). They are deleted, and Brevo contacts purged, within 30 days of 2026-11-30 unless imported into the MVP. The deletion is recorded (NFR-041).
- Handling rules (threat-model TB-9): a pilot sends its spreadsheet only as an AES-256 encrypted archive with the password given by phone; the owner moves it to the bucket and deletes the email copy the same day. The owner's workstation has full-disk encryption and a screen lock; working copies are deleted after each batch. Each pilot has its own Brevo contact list holding only name, email, renewal date, insurer and policy type. The pilot approves each batch in writing (email kept with the batch record). Brevo, Scaleway and the bucket keys follow the provider-account rule of Q-067a (MFA, unique password).
- Bounce and complaint rates per batch are recorded as the first evidence for NFR-023 thresholds and M-08.
- Objection mechanism during the concierge (design-audit-2 #15): the objection link in the reviewed template is Brevo's own unsubscribe link, which blocklists the contact in that pilot's list; after each batch the owner exports the list's unsubscribed contacts, and any written objection received by the pilot or the owner is added by hand. The objected addresses are kept in one encrypted file per pilot in the bucket until the seed below. With the TEM fallback, the script's emails carry a `mailto:` objection address on the owner's domain, collected the same way.
- Concierge objections carry over to the MVP without depending on the pilot (NFR-014, design-audit-1 #10). Before the 30-day deletion deadline, the owner assigns each pilot brokerage its future tenant UUID, generates the production `SUPPRESSION_KEY`, and runs a one-off seed script that turns the objected addresses into `suppression` HMACs (design.md formula) stored encrypted in the bucket; the plain addresses are then deleted with the spreadsheets. At tenant creation the Operator uses the assigned UUID and loads the HMAC file from the `ops` container as `rd_owner` before the first Admin invitation, an infrastructure session logged per NFR-039 and stated to the pilot at onboarding. The NFR-041 deletion record lists the HMAC file and its seeding date. The HMAC file is deleted once seeded, and on 2027-11-30 at the latest if that pilot has not onboarded (its tenant UUID is then void); the deletion is added to the same record. A test checks that the script and the app compute the same HMAC.
