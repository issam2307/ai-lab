---
id: WI-028
type: work-item
status: draft
version: 0.1
depends_on: [WI-004, WI-011, WI-017, WI-021, brief, nfr, design, ux, ADR-0002, ADR-0005, threat-model, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-07
traces: [R-013, R-016, NFR-019, NFR-023, NFR-035]
kind: new
execution: todo
risk_flags: [personal-data, intent-gap]
files: [backend/src/main/resources/templates/mail/reminder.html, backend/src/main/resources/templates/mail/reminder.txt, backend/src/main/java/rd/reminders/template/, backend/src/test/java/rd/reminders/template/]
size: M
---

# WI-028: Build the fixed reminder email template and its composer

## Goal
One fixed, legally signed-off French reminder (HTML and text) is composed from structured fields only, names the brokerage as sender and RenewalDesk as sending service, carries the objection link and the one-click unsubscribe headers, and refuses any value that breaks the text rules.

## Context
- [brief § Requirements](../../02-definition/brief.md#requirements) — R-013 (informational only: renewal date, insurer, policy type, invitation to contact the broker; brokerage as sender, replies to the brokerage), R-016 (signature fields only).
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-019 (brokerage as sender, RenewalDesk as sending service, objection link, no offer, structured fields only, wording approved by the legal review), NFR-023 (one-click List-Unsubscribe), NFR-035 (reminder emails WCAG 2.1 AA).
- [design § Reminders](../../03-design/design.md#reminders) — Template: fixed Thymeleaf template (HTML and text) using only renewal date, insurer, policy type (each phrase omitted when empty), client name and the R-016 signature fields; version stored per item; wording changes need legal sign-off.
- [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — `From: "<brokerage name> via RenewalDesk" <rappels@<sending subdomain>>`, `Reply-To`, `List-Unsubscribe: <https://<app>/o/<token>>`, `List-Unsubscribe-Post: List-Unsubscribe=One-Click`; CR/LF rejected, headers built by the mail library.
- [ADR-0002 Consequences](../../decisions/ADR-0002-tenant-isolation-rls.md#consequences) — tenant-bound token form `<tenant_id>.<128 random bits>` (the link carries the raw token).
- [ux.md § Accessibility and content](../../03-design/ux.md#accessibility-and-content) — emails: text alternative, real text, readable sizes, contrast; the UI never offers free text in emails.
- [quality § Definition of Ready](../quality.md#definition-of-ready) — R3: this item links the signed-off wording.
- [WI-004](WI-004-system-email-adapter.md) — `MailTransport`; [WI-017](WI-017-brokerage-settings.md) — settings fields; [WI-021](WI-021-policies.md) — `TextRules`.
- [threat-model § Threats](../../03-design/threat-model.md#threats) — T-018.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Objection token lifecycle (this item renders), Provider reference (`X-RD-Item` is WI-033's), Insurer and policy-type text, Formats and language, Config keys (`APP_BASE_URL`, `SENDING_DOMAIN`).
- Planner decisions: `ReminderComposer.compose(ReminderModel, objectionToken)` returns the message (sender display name and address, reply-to, subject, HTML, text, headers) that WI-033 sends through `MailTransport` and WI-030 previews with a placeholder token. `ReminderModel` holds only renewal date, insurer, policy type, client name, and the brokerage name, reply-to, postal address, phone and ORIAS number. `TEMPLATE_VERSION` is a constant bumped with any wording change. The template does not use the system-email layout.
- Wording: [NEEDS CLARIFICATION: where is the reminder wording (subject included) and objection-link text signed off in the first legal engagement (C-03, due 2026-10-30) stored, so this item can link it (DoR R3)? The executor must not write the wording.]

## Acceptance criteria
### AC-1: Mandatory content (NFR-019 template test)
- Given a model with every field and the signed-off wording
- When the composer renders it with a token for tenant A
- Then the HTML and text parts carry the signed-off wording and subject, the renewal date as `jj/mm/aaaa`, insurer, policy type, client name, the signature fields, the brokerage named as sender, RenewalDesk named as sending service, and the link `<APP_BASE_URL>/o/<token>`
- Verify: `ReminderTemplateTest`

### AC-2: Empty phrases and no free text
- Given models with an empty insurer, an empty policy type, and both empty; and the template sources
- When each model is rendered and the sources are scanned for expressions
- Then each phrase is omitted with no dangling words; every expression reads an allowed `ReminderModel` field
- Verify: `ReminderTemplateTest` (expression allow-list case)

### AC-3: Forbidden values refused
- Given insurer and policy-type values that break `TextRules` (URL, `%`, `€`, 61 characters) and a brokerage name or reply-to with CR/LF
- When each is composed
- Then the composer refuses it with an error naming the field and builds no message
- Verify: `ReminderComposerTest`

### AC-4: Sending identity and headers
- Given a composed message sent through `MailTransport` to GreenMail
- When the received message is read
- Then `From` is `"<cabinet> via RenewalDesk" <rappels@<SENDING_DOMAIN>>`, `Reply-To` is the brokerage reply-to, `List-Unsubscribe: <<APP_BASE_URL>/o/<token>>` and `List-Unsubscribe-Post: List-Unsubscribe=One-Click` are present, and the text part holds the same content as the HTML part
- Verify: `ReminderHeadersIT` with GreenMail

### AC-5: Accessible French email
- Given the rendered HTML
- When its structure is checked
- Then it has `lang="fr"`, no image and no external resource, real text at a readable size, colours with contrast ≥ 4.5:1, and the message exposes `TEMPLATE_VERSION`
- Verify: `ReminderTemplateTest` (structure case); contrast check noted in evidence

## Files / components
- `templates/mail/reminder.html`, `templates/mail/reminder.txt` — the fixed template.
- `rd/reminders/template/` — `ReminderComposer`, `ReminderModel`, `TEMPLATE_VERSION`.
- `backend/src/test/java/rd/reminders/template/` — tests above.

## Out of scope
- Objection-token creation, `X-RD-Item` / `X-Mailin-custom` and sending (WI-033); the preview (WI-030); the objection page (WI-032); SPF, DKIM and DMARC (WI-046).

## Verification
1. `cd backend && ./mvnw verify` — the tests above green.
2. Evidence links the signed-off wording (DoR R3) and shows the template matches it.

## Rollback
Revert the commit; no reminder is sent before WI-033 and no data is stored. Under 10 minutes.
