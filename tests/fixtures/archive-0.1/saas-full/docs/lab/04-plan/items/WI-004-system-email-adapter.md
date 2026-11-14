---
id: WI-004
type: work-item
status: draft
version: 0.1
depends_on: [WI-001, design, ADR-0005]
last_updated: 2026-10-17
profile: saas
epic: EP-02
traces: [R-002, R-003, NFR-008, NFR-029]
kind: new
execution: todo
risk_flags: [external-party]
files: [backend/src/main/java/rd/notifications/MailTransport.java, backend/src/main/java/rd/notifications/SystemMailer.java, backend/src/main/resources/templates/mail/layout.html, backend/src/main/resources/templates/mail/layout.txt, backend/src/main/resources/application.yml, backend/src/test/java/rd/notifications/]
size: S
---

# WI-004: Add the provider-neutral SMTP adapter and the system-email base

## Goal
The app can send a French system email (HTML and text) over SMTP with STARTTLS required, only after the requesting transaction commits, through an adapter that names no provider.

## Context
- [ADR-0005 Consequences](../../decisions/ADR-0005-email-delivery-smtp-standby-provider.md#consequences) — Spring Mail over SMTP with STARTTLS; host and credentials from the environment; nothing in sending code names Brevo except event ingestion.
- [design § Notifications](../../03-design/design.md#notifications) — system emails from `ne-pas-repondre@<sending subdomain>`, French Thymeleaf templates; the list of system emails that later items add.
- [design § Data protection](../../03-design/design.md#data-protection) — logs carry IDs only; SMTP STARTTLS required.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — Config keys (`SMTP_*`, `SENDING_DOMAIN`), Integration test base (GreenMail joins here).
- Planner decision: `MailTransport` is the single sending port that reminders (WI-033) also use; `SystemMailer` is the system-email layer on top of it.

## Acceptance criteria
### AC-1: Sent only after commit
- Given a transaction that asks `SystemMailer` for a system email
- When the transaction commits, and in a second case rolls back
- Then exactly one email reaches GreenMail after the commit, from `ne-pas-repondre@<SENDING_DOMAIN>`, with HTML and text parts; none after the rollback
- Verify: `SystemMailerIT` with GreenMail

### AC-2: STARTTLS required
- Given the mail configuration
- When the SMTP session is set up
- Then STARTTLS is required (`mail.smtp.starttls.required=true`) and host, port and credentials come from `SMTP_*`
- Verify: `MailTransportConfigTest` asserts the properties

### AC-3: French layout
- Given the base layout templates
- When a test template extends them
- Then the email is French, real text (no image-only content), with the text part carrying the same content
- Verify: `SystemMailerIT` asserts both parts

### AC-4: No personal data in logs, no provider name
- Given a sent system email
- When logs are captured
- Then they hold the message type and IDs only (no address, no link), and `rd.notifications` contains no reference to Brevo
- Verify: log-capture assertion in `SystemMailerIT`; `grep -ri brevo backend/src/main/java/rd/notifications` returns nothing

## Files / components
- `backend/src/main/java/rd/notifications/MailTransport.java` — SMTP port and Spring Mail adapter.
- `backend/src/main/java/rd/notifications/SystemMailer.java` — after-commit sending of templated system emails.
- `backend/src/main/resources/templates/mail/layout.html`, `layout.txt` — base French layout.
- `backend/src/main/resources/application.yml` — mail property values bound to `SMTP_*`.
- `backend/src/test/java/rd/notifications/` — GreenMail tests.

## Out of scope
- The invitation, reset, MFA-reset and Admin-change templates (WI-011, WI-013, WI-015, WI-014); reminder emails and headers (WI-028, WI-033).

## Verification
1. `cd backend && ./mvnw verify` — `SystemMailerIT`, `MailTransportConfigTest` green.
2. `grep -ri brevo backend/src/main/java/rd/notifications` — no match.

## Rollback
Revert the commit; no email is sent by any feature yet and no data is stored. Under 10 minutes.
