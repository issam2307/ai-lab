---
name: saas
label: SaaS or web app
user_word: customer
item_word: feature slice
max_files: 8
size_guide: "about 500 changed lines or less, tests excluded; one behaviour a user can see, or one API capability, end to end"
builder_roles: [backend-builder, frontend-builder]
verification_types: [unit-test, integration-test, end-to-end-test, manual-check]
---

# Profile: SaaS or web app

Web applications, subscription products, internal tools with accounts, public or private APIs.

## Shape prompts
Sources of assumptions, answered from the description, the repository or a lookup. Never asked as a list: only the questions of `rules/interaction.md` §3 reach the owner.
- Who pays, who uses, who administers? Is that one account or several?
- What tool, spreadsheet or habit does it replace, and what does switching cost the customer?
- How do people sign in (own accounts, single sign-on, social)? Which roles exist?
- How many accounts and active users at launch and in 12 months?
- Which integrations are needed on day one (payments, email, analytics)?
- What is the smallest version a first paying customer would accept?

## Checklist
Every line is covered in the brief (a quality requirement, a constraint, a risk) or marked "not relevant — <reason>". The challenger answers each line by its number, as `<type> <n>` (`rules/interaction.md` §5.5).
1. Separation between customer accounts: data, files, caches, background jobs, logs.
2. Sign-in, roles and permissions; password and secret storage.
3. Personal data: what is stored, why, how long, export and deletion, sub-processors, where it is hosted.
4. Uptime target, backups and a tested restore.
5. Response time for the 3 most common user actions.
6. Abuse protection and rate limits; an audit trail for admin actions.
7. Running cost per customer at expected and 10× load; third-party pricing tiers.
8. Accessibility of public screens.
9. Payments: hosted checkout preferred, refunds, sales tax or VAT.

## Plan sections
How accounts are separated · API surface · Data model and migrations · Sign-in and permissions · Background jobs · Monitoring · Environments and deployment.

## Builder roles
- `backend-builder` — items whose files are server code, data access, migrations, jobs or API contracts.
- `frontend-builder` — items whose files are screens, styles, client state or UI tests.

## Done additions
- Every new data access path has a test proving one account cannot see another's data.
- Migrations can be reversed, or a forward fix is written down.
- API changes stay backward compatible or are versioned.
- No secret in code or logs.

## Known pitfalls
- The account filter applied in the screen or controller instead of the data layer.
- Admin features shipped without an audit trail.
- Free-tier limits of a third-party service discovered in production.
