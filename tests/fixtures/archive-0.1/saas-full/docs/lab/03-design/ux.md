---
id: ux
type: ux
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-10-17
---

# UX — RenewalDesk

## Actors and top tasks
| Actor | Top tasks (ordered by frequency) | Requirement |
|---|---|---|
| Broker user (Member) | 1. Check the at-risk list and record outcomes (renewed, lost). 2. Review and approve the reminder batch. 3. Look at the monthly pipeline. 4. Add or edit clients and policies. 5. Import a spreadsheet. | R-010, R-008, R-024, R-011, R-012, R-009, R-004, R-005, R-006, R-007 |
| Brokerage Admin | Everything a Member does, plus: 6. Invite and manage users. 7. Set brokerage settings. 8. Subscribe through the payment link and manage billing in Stripe's portal. 9. Grant support access, read the audit log. 10. Request a data export from support, or close the account. | R-002, R-016, R-017, R-018, R-019, R-020, NFR-038 |
| Broker's client (recipient) | 1. Read a reminder and reply to the broker. 2. Object to further reminders. | R-013, R-014 |
| Operator | 1. Create a brokerage and invite its first Admin. 2. Twice a week, record billing outcomes: subscription, read-only, deletion date (CR-001). 3. Work in a tenant under a support grant, including the pilot metric reads (Q-090). 4. Run verified exports (ADR-0012). | R-017, R-018, R-019, R-020, R-022, NFR-038 |

## Flows
<!-- One subsection per key flow: steps, happy path, error and empty states. Mermaid allowed. Headings are link targets. -->
### Flow 1 — First sign-in and MFA enrolment
Implements R-002, R-003, R-022, NFR-002, NFR-003 and NFR-010.
1. The invitation email ("Rejoignez <cabinet> sur RenewalDesk") opens `/invitation/<token>`.
2. Password, with rules shown live: 12 characters minimum, paste allowed, common passwords refused.
3. MFA enrolment: one-line explanation ("Une application d'authentification, par exemple celle de votre téléphone"), QR code and manual key, 6-digit code field. The first correct code completes the first sign-in; for a tenant's first Admin the 14-day free period starts here (R-022, same trigger as design.md).
4. Recovery codes: 10 codes, "Télécharger", and "J'ai conservé mes codes" ticked to continue.
5. First Admin only: DPA screen (version, link to the full text, "J'accepte au nom du cabinet"). Then the home screen.
- **Errors:** expired or used invitation → "Ce lien n'est plus valide. Demandez une nouvelle invitation à votre administrateur." (first Admin: "… contactez le support : support@<domaine>"). Wrong TOTP code → "Code incorrect. Vérifiez l'heure de votre téléphone."; after 5 failures the NFR-004 delay applies, with the wait shown.
- **Empty state:** before the DPA is accepted, home shows "Votre administrateur doit accepter l'accord de traitement des données avant l'ajout de clients." and client creation and import are disabled.

### Flow 2 — Sign-in, recovery and password reset
Implements R-003, NFR-002, NFR-004 and NFR-005.
1. Email and password, then the 6-digit code; "Utiliser un code de secours" leads to recovery-code entry. After a recovery code, a banner gives the codes left, with "Régénérer".
2. Forgotten password: the user enters an email and always sees "Si un compte existe, un e-mail a été envoyé." The link is valid 24 h, single-use; the reset revokes all sessions and lifts a sign-in lock.
- **Errors:** throttled → "Trop de tentatives. Réessayez dans N minute(s)." Session expired (2 h idle or 12 h) → sign-in with "Votre session a expiré", then back to the page.
- **Lost phone and codes:** a Member asks their Admin (Flow 9); the only Admin contacts support (Q-061). Operators are reset by the owner, outside the app.

### Flow 3 — Import a spreadsheet
Implements R-006, R-007, NFR-033, NFR-013 and NFR-040; measured by M-09.
1. **Upload:** drag and drop or browse, .xlsx or .csv, ≤ 10 MB and ≤ 10,000 rows; downloadable example file.
2. **Mapping:** each field (client name, email, phone, address, postcode, city, insurer, policy type, policy number, renewal date, term, premium) has a dropdown of the file's columns, pre-filled from French headers. Only renewal date and client name are required; policy number is optional (Q-070). Note: "Les colonnes non associées ne seront pas importées."
3. **Preview:** counters "N lignes prêtes", "N signalées", "N rejetées"; the first 50 ready rows; a tab of flagged and rejected rows with the reason ("Date d'échéance manquante", "Nom du client manquant", "E-mail invalide — importé sans e-mail", "Doublon : police déjà présente", "Doublon possible — importée, à vérifier" (flagged, when insurer or policy type is empty), "Assureur ou type de contrat non conforme (60 caractères max., sans lien, sans % ni €)", "Adresse ayant demandé à ne plus recevoir de rappels"); "Télécharger les lignes rejetées et signalées (CSV)".
4. **Commit:** "Importer N polices", progress, then a summary linking to the pipeline and the at-risk list. **Cancel** at any step deletes the file.
- **Errors:** wrong format or too large → the message names the limit. Unreadable dates → the mapping screen shows sample values and the expected `jj/mm/aaaa`. Idle 24 h → "Import expiré, veuillez recharger le fichier".
- **Empty state:** "Aucune ligne trouvée dans ce fichier." **Blocked:** DPA not accepted → upload disabled, with the Flow 1 message.

### Flow 4 — Manage clients and policies
Implements R-004, R-005, R-008, R-024 and R-015.
1. Client list with search by name or email. A client page shows contact details, an email badge ("Rebond", "Plainte", "Opposition", "Sans e-mail") and the policies.
2. Forms use only the C-10 fields, no notes field. Policy number optional; term defaults to 12 months; insurer and policy type ≤ 60 characters, no link, no % or €, with autocomplete.
3. "Statut" offers À faire, Rappel envoyé, Renouvelée, Perdue. "Renouvelée" opens "Prochaine échéance : <date + durée>" (editable) → confirm → "À faire". Choosing "À faire" on a policy with an uncertain send shows "Envoi incertain : aucun rappel ne sera reproposé pour cette échéance" and keeps the at-risk tag.
4. Deleting a client: "Supprimer <nom> et ses N polices ? Cette action est définitive."
- **Errors:** an invalid email or a domain without MX is refused inline ("Adresse e-mail invalide"). Changing a bounced or complained address clears the badge; saving the same address keeps it ("Modifiez l'adresse pour la réactiver"). Text rule broken → inline message naming the rule. Duplicate policy → "Cette police existe déjà"; partial match (insurer or policy type empty) → warning "Une police semblable existe déjà", saving allowed.
- **Empty state:** "Aucun client pour l'instant", with "Importer un fichier" and "Ajouter un client".

### Flow 5 — Review and approve the reminder batch
Implements R-011, R-012, R-013 and NFR-023; measured by M-03 and M-04.
1. "Rappels à envoyer" shows N reminders: client, policy type, insurer, renewal date, email, with "Aperçu" and "Retirer". "Aperçu" opens the exact email: sender "<cabinet> via RenewalDesk", reply-to, subject, body. A removed reminder stays out of this batch, even after "Actualiser" or the next morning's preparation; it can come back only in the next batch, after this one is approved.
2. "Approuver et envoyer N rappels" opens a confirmation repeating the count, then shows per-item progress: en file, envoyé, rebond, échec, incertain.
3. Batch history lists past batches with per-item states.
- **Errors:** brokerage paused → "Envois suspendus : trop d'adresses en erreur" with the addresses to fix, approval disabled; account-wide pause → "Envois temporairement suspendus par RenewalDesk."; read-only → approval disabled, link to the billing page. Items dropped at approval or before sending (policy changed, date passed, objection, email) are listed with their reason.
- **Empty state:** "Aucun rappel à envoyer. Les polices dont l'échéance tombe dans les <N> prochains jours apparaîtront ici.", with a link to the at-risk list.

### Flow 6 — Pipeline and at-risk list
Implements R-009, R-010 and R-024.
1. **Pipeline:** 15-month bar or table view (3 back, 12 ahead), count and premium per month; filters insurer, policy type, status; a month opens its policy list.
2. **At-risk list ("À surveiller"):** (a) "À faire dans le délai de relance", tagged "Client non joignable" when needed; (b) "Rappel envoyé, échéance proche ou dépassée", and, whatever the date or status, policies whose send has had an unknown outcome for 24 h, tagged "Envoi incertain — vérifiez auprès du client" (Q-068). Each row has "Renouvelée" and "Perdue"; rows stay until an outcome is recorded.
- **Empty state:** "Rien à surveiller pour le moment." **Loading:** skeleton rows, expected under 1 s (design target).

### Flow 7 — Client objection
Implements R-014 and NFR-014.
1. "Ne plus recevoir ces rappels" opens a page with the brokerage name — "Vous ne recevrez plus de rappels d'échéance de la part de <cabinet>." — and "Confirmer". Confirmation: "C'est noté. Pour toute question, contactez directement <cabinet> : <reply-to>." The mail client's one-click unsubscribe has the same effect with no page.
- **Errors:** unknown or obsolete link → "Ce lien n'est plus valide. Contactez votre courtier pour toute demande." No login, no JavaScript.

### Flow 8 — Brokerage settings
Implements R-016. Brokerage name, reply-to, postal address, phone, ORIAS number, lead time in days (default 90), with a signature preview.
- **Errors:** invalid ORIAS (8 digits) or email refused inline. Lead-time change: "Prend effet à la prochaine préparation des rappels".

### Flow 9 — Users and roles
Implements R-002 and NFR-002. List with role, status (invité, actif), last sign-in; "Inviter" (email, role), "Changer le rôle", "Réinitialiser la double authentification", "Retirer" ("<nom> perdra l'accès immédiatement. Le siège ne sera plus facturé à partir du prochain cycle.").
- **Errors:** last Admin → "Le cabinet doit garder au moins un administrateur". Address already used → "Cette adresse est déjà utilisée". Over 20 invitations in an hour → "Trop d'invitations, réessayez plus tard".

### Flow 10 — Subscribe, billing and read-only
Implements R-017, R-018 and NFR-020 (ADR-0006).
1. Billing page (Admins): "Période gratuite jusqu'au <date>" or the account state, active users × €29 HT, terms of sale link. "S'abonner" opens the brokerage's Stripe payment link in a new tab, with the text "La facturation commence le jour de l'abonnement, même pendant la période gratuite." (Q-100, ADR-0006). After paying: "Votre abonnement sera pris en compte sous 4 jours au plus." (NFR-028)
2. "Gérer la facturation" opens Stripe's customer portal login: payment method, invoices, cancellation at period end.
3. **Read-only:** banner on every page: "Compte en lecture seule depuis le <date>." plus "Vos données seront supprimées le <date>." once the Operator has set it. Admins see a link to the billing page; Members see "Contactez votre administrateur".
- **Errors:** no payment link set yet → "Votre lien d'abonnement n'est pas encore disponible ; contactez le support : support@<domaine>."

### Flow 11 — Data export and closing the account
Implements R-019, R-020 and NFR-015.
1. "Données et compte" explains the export: "Pour recevoir un export complet (clients, polices, historique des rappels), écrivez à support@<domaine> depuis votre adresse d'administrateur. Nous vous rappelons au numéro du cabinet, puis vous recevez un lien valable 7 jours ; le mot de passe de l'archive est donné par téléphone. Délai : 5 jours ouvrés." (ADR-0012)
2. "Fermer le compte" explains read-only status, the export window, cancelling the subscription in the portal, and the deletion date: 30 days after closure, or the end of the paid period if later, confirmed by email. The Admin types the brokerage name to confirm.
- **Errors:** wrong brokerage name → the confirm button stays disabled.

### Flow 12 — Support access (Admin and Operator)
Implements NFR-038, R-022 and Q-063.
1. **Admin:** "Accès support" → duration (1–24 h) → "Autoriser"; the grant shows its end time and "Révoquer". The audit log highlights Operator actions.
2. **Operator:** tenant list badge "Support autorisé jusqu'à <heure>"; "Ouvrir" starts the session with a permanent banner "Session support — <cabinet> — expire dans N min".
- **Errors:** expired or revoked grant → next request returns to the console with "Accès support expiré".

### Flow 13 — Operator creates a brokerage
Implements R-022. "Nouveau cabinet": name, declared book size, first Admin email, optional pre-assigned identifier (concierge pilots, ADR-0010, seeded before the invitation). The tenant shows "En attente de première connexion", then "Période gratuite — fin le <date>".
- **Errors:** address already used → refused. "Renvoyer l'invitation" issues a new token and invalidates the old one.

### Flow 14 — Operator billing check and account state
Implements R-017, R-018, R-020 and R-022 (ADR-0006).
1. Tenant list: state, free-period end ("Période gratuite terminée — à vérifier" once passed without a recorded subscription), deletion date ("date de suppression à fixer" after a closure or a read-only switch). Tenant detail: active-user count for the seat quantity.
2. Tenant detail actions, each with a confirmation naming the brokerage:
   - "Lien de paiement" (URL);
   - "Abonnement constaté" (→ active);
   - "Passer en lecture seule" with a reason (période gratuite terminée, paiement en échec depuis 7 jours, abonnement terminé);
   - "Date de suppression": date, paid-through date read in Stripe, and the box "Aucune demande d'export en cours".
- **Errors:** link not on `https://buy.stripe.com/` → refused. A deletion date before the later of +30 days and the paid-through date → "Date trop proche : au plus tôt le <date>". Lifting read-only on a closed account → refused.

## Screen inventory
| Screen | Purpose | Flows | Key states (empty / loading / error / success) |
|---|---|---|---|
| Sign-in, MFA code, recovery code | Authenticate | 2 | — / submitting / wrong code, throttled, expired session / home |
| Invitation: password, MFA enrolment, recovery codes, DPA | Onboard a user | 1 | — / — / invalid link, wrong code / home |
| Password reset (request, new password) | Reset | 2 | — / sending / invalid link / signed out everywhere |
| Home ("À surveiller") | At-risk list and outcomes | 6 | nothing to watch / skeleton / load error / outcome saved |
| Pipeline | Monthly view and month drill-down | 6 | no policies / skeleton / load error / — |
| Batch ("Rappels à envoyer") and email preview | Review and approve | 5 | no reminders / preparing / paused, read-only, items dropped / sending progress, sent |
| Batch history and batch detail | Per-item states | 5 | no batches / skeleton / — / — |
| Clients list, client detail, client and policy forms | Book upkeep | 4 | no clients / skeleton / validation, duplicate / saved |
| Import wizard (upload, mapping, preview, summary) | Import | 3 | empty file / parsing / format, size, expired, DPA missing / imported summary |
| Settings | Brokerage settings | 8 | — / saving / validation / saved |
| Users | Users and roles | 9 | only me / skeleton / last Admin, email used, too many invitations / invited |
| Billing | Free period, state, payment link, portal link | 10 | free period / — / no link yet / active |
| Data and account (export request, closure) | Export instructions and closure | 11 | — / — / wrong name / closed |
| Audit log | Admin view of actions | 12 | no events / skeleton / — / — |
| Support access | Grant and revoke | 12 | no grant / — / — / grant active |
| Objection page and confirmation (public) | Client objection | 7 | — / — / invalid link / confirmed |
| Operator: tenant list, new tenant, tenant detail (state actions), sending state | Operate | 12, 13, 14 | no tenants / skeleton / email used, link refused, date too early / invited, state saved, pause lifted |
| Read-only banner (global); footer with support address | Account state; support | 10 | — |
| Legal pages (privacy and cookies, sub-processors, terms of sale) | Information | — | — |

## UX acceptance criteria
<!-- Given/When/Then statements that work items will reuse. -->
- **UX-01 (Flow 1):** Given an invited user who has set a password, when they have not confirmed a TOTP code and ticked the recovery-codes box, then no screen or API returns tenant data.
- **UX-02 (Flow 1):** Given the first Admin of a new tenant, when they enter their first correct TOTP code, then the free period starts; after the recovery codes the DPA screen is shown, and import and client creation stay disabled until it is accepted.
- **UX-03 (Flow 2):** Given any email address, when a password reset is requested, then the same confirmation message is shown whether or not the account exists.
- **UX-04 (Flow 3):** Given an uploaded file, when the preview is displayed, then every rejected or flagged row appears with its reason, and the downloadable CSV contains exactly those rows with the reason column.
- **UX-05 (Flow 3):** Given a pilot's real spreadsheet of up to 5,000 rows, with or without policy numbers, when a broker user imports it unaided, then upload → commit takes ≤ 60 minutes with no operator help (M-09), and the preview appears in ≤ 30 s (NFR-026).
- **UX-06 (Flow 4):** Given a policy with renewal date D and a term of T months, when the user marks it "Renouvelée", then the dialog proposes D + T, and after confirmation the policy shows that date with status "À faire".
- **UX-07 (Flow 5):** Given a batch of up to 30 reminders, when a broker user reviews and approves it, then the screen needs no more than one click per removed item plus one approval confirmation, and the median review time observed by the owner is ≤ 10 minutes (M-04, Q-090).
- **UX-08 (Flow 5):** Given sending is paused for the brokerage, when a user opens the batch screen, then the approval button is disabled and the addresses to fix are listed with links to the clients.
- **UX-09 (Flow 6):** Given a "to do" policy within the lead time whose client has no usable email, when the user opens "À surveiller", then the policy is listed with the "Client non joignable" tag; given a send still unknown after 24 h, the policy is listed with "Envoi incertain" until an outcome is recorded, even if a user sets it back to "À faire".
- **UX-14 (Flow 5):** Given a reminder removed from the open batch, when "Actualiser" runs or the next morning's preparation passes, then the reminder does not reappear in that batch; it can reappear only in the batch created after this one is approved.
- **UX-10 (Flow 7):** Given a reminder email, when the recipient opens the objection link, then the page loads without login or JavaScript and nothing changes until "Confirmer" is pressed. After confirmation, the next batch of that brokerage excludes the address, even after a re-import.
- **UX-11 (Flow 10):** Given a read-only account, when any user opens any page, then the read-only banner (with the deletion date once set) is visible, and every editing control is disabled except the billing page links, closure and the user's own password and MFA settings.
- **UX-12 (Flow 12):** Given an Operator support session, when the grant expires, then the next request ends the session, and every action taken during it is visible in the tenant's audit log.
- **UX-15 (Flow 14):** Given an Operator who switches a tenant to read-only or sets its deletion date, when an Admin of that tenant opens the audit log, then the action appears with the Operator, the reason or dates, and the time; the banner shows the change on the next page load.
- **UX-16 (Flow 14):** Given a tenant read-only since D with a paid-through date P, when the Operator enters a deletion date before the later of D + 30 days and P, then it is refused with the earliest allowed date.
- **UX-13 (all):** Given any screen in the top five (home, batch, pipeline, import, client detail), when checked with axe and by keyboard only, then there are no WCAG 2.1 AA violations and every action is reachable without a mouse (NFR-035).

## Accessibility and content
- **Target:** WCAG 2.1 AA for the broker UI and the reminder emails (NFR-035, voluntary per nfr.md Not applicable): visible focus, labels on every input, contrast ≥ 4.5:1, errors announced through `aria-live`, no information by colour alone (badges carry text). Emails have a text alternative, real text rather than images, readable sizes.
- **Language and tone:** French only (C-08), "vous", plain words ("échéance", "rappel", "polices"), no jargon or English. Errors state what happened and what to do. Formats: `jj/mm/aaaa`, `1 234,56 €`, Europe/Paris times.
- **Reminder wording:** the legally reviewed template (C-03, NFR-019); the UI never offers free text in emails (Q-044).
- **Help:** a one-line explanation under each screen title; the import screen links to an example file; the footer gives the support address with "N'envoyez pas de données clients par e-mail". No product tour, chat widget or third-party help script (NFR-018).
