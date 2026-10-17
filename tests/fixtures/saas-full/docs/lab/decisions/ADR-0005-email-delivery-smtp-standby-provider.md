---
id: ADR-0005
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr, risks]
last_updated: 2026-10-17
---

# ADR-0005: Email delivery over an SMTP relay with Brevo only; no standby provider in the MVP

## Context
Reminders show the brokerage as sender and route replies to it (R-013). They carry an objection link and a one-click List-Unsubscribe header (R-014, NFR-019, NFR-023). Bounces and complaints feed suppression and the pause rules (R-015, NFR-023). Brevo is the chosen provider (C-08), still unverified (C-12, RISK-005). A Brevo suspension stops every tenant (RISK-002).

The owner first chose Scaleway TEM as a DNS-authenticated manual standby (Q-055, Q-057). CR-001 cut it (3 h, Q-078, Q-083): "accept; the standby comes back with the self-serve CR." RISK-002 2.0 now reads: no standby; on a suspension, a second provider is opened, its DPA recorded (NFR-037) and the C-12 checks done before client data reaches it, with a target of ≤ 5 business days (owner's target, not verified, Q-094). NFR-032 2.0 states that no second email provider is in the MVP.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. SMTP relay behind one provider-neutral `MailTransport` adapter; Brevo only; a second provider opened only on a suspension | Switching is mostly configuration: SMTP host, credentials, DNS. No idle provider to verify, secure or test. | During a suspension, reminders wait until the new provider passes its checks and its event-ingestion adapter is written (RISK-002 residual, accepted Q-083) | €0 idle. The switch provider is priced at the switch within the NFR-032 cap. Reversible. |
| B. Same adapter with a pre-authenticated standby (TEM, the former Q-057 choice) | Switch in minutes | Cut by CR-001 (3 h); returns with the self-serve CR | 3 h build plus quarterly test sends |
| C. Provider HTTP APIs instead of SMTP | Message IDs in the response | Brevo's API states that standard headers are not supported, which puts List-Unsubscribe at risk ([Brevo API](https://developers.brevo.com/reference/sendtransacemail)); a provider switch means new send code | More code against the 2 h margin (C-02) |

## Decision
**Option A** — Brevo only, behind a provider-neutral SMTP adapter, as decided in CR-001 (Q-083, Q-094). The deciding reason: it removes the standby work from the 248 h, and SMTP keeps a later switch, or the self-serve standby, close to a configuration change.

## Consequences
- The adapter is Spring Mail over SMTP with STARTTLS (NFR-008). Host and credentials come from the environment. Nothing in sending code names Brevo except the event-ingestion adapter.
- Sending identity: `From: "<brokerage name> via RenewalDesk" <rappels@<sending subdomain>>` and `Reply-To: <brokerage reply-to>` (R-013, R-016). The mail library builds the display name from the structured R-016 field and rejects CR/LF characters.
- Brevo gets DKIM on the sending subdomain, SPF and aligned DMARC (NFR-023), set up and checked before the first send.
- Headers on every reminder:
  - `List-Unsubscribe: <https://<app>/o/<token>>` and `List-Unsubscribe-Post: List-Unsubscribe=One-Click`;
  - `X-RD-Item: <tenant_id>.<item_id>`, also in Brevo's `X-Mailin-custom`, which Brevo echoes in webhook payloads ([Brevo webhooks](https://developers.brevo.com/docs/transactional-webhooks)). The tenant prefix is how webhooks find the tenant (ADR-0002).

  A-022 (design.md): Brevo's relay keeps these headers and adds none of its own; verified in the C-12 check.
- Events: Brevo webhooks (`hard_bounce`, `spam`, `delivered`, `invalid_email`, `blocked`) come through a secret header configured on the webhook ([create-webhook](https://developers.brevo.com/reference/create-webhook)) and a secret path segment. Mapping:
  - delivered → `DELIVERED`;
  - hard bounce or invalid address → `BOUNCED`, client `bounced`;
  - spam → client `complained`;
  - `blocked` → `BOUNCED` with reason `blocked`, client `bounced`, not counted in the bounce rate;
  - events without a parsable `X-RD-Item` → `unmatched_email_event`, address as HMAC only.
- The objection token is tenant-bound (`<tenant_id>.<128 random bits>`, ADR-0002), one per reminder item, with only the SHA-256 of the random part stored (NFR-014).
- **On a Brevo suspension (RISK-002):**
  1. The owner sets the account-wide pause (`sending_state`), so items stay `QUEUED` and system emails stop with the provider.
  2. The owner opens a second EU provider, records its DPA and data location and runs the C-12 checks (NFR-037). Then the owner sets up its DKIM, SPF and DMARC, writes its event-ingestion adapter (mapping as above) and repoints the SMTP settings.
  3. The owner lifts the pause. The validity checks at release drop items whose renewal date has passed (ADR-0004).

  The target is ≤ 5 business days, the owner's own, unverified. A-019 and A-023 (TEM events and TEM terms) are moot for the MVP.
