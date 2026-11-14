---
id: WI-048
type: work-item
status: draft
version: 0.1
depends_on: [WI-025, WI-034, WI-036, WI-039, WI-040, WI-042, WI-049, nfr, design, ux, quality]
last_updated: 2026-10-17
profile: saas
epic: EP-10
traces: [NFR-035, NFR-018]
kind: new
execution: todo
risk_flags: []
files: [e2e/tests/a11y-screens.spec.ts, e2e/tests/cookies.spec.ts, frontend/src/styles.scss, frontend/src/app/shared/layout/, frontend/src/app/public/legal/]
size: S
---

# WI-048: Audit accessibility, keyboard use and cookies before launch

## Goal
Before launch, every screen passes axe at WCAG 2.1 AA, the top 5 screens pass a recorded keyboard-only pass, the reminder email meets the email accessibility rules, and every page sets only the session cookie and `XSRF-TOKEN`, as the privacy notice lists.

## Context
- [nfr § Requirements](../../02-definition/nfr.md#requirements) — NFR-035 (automated check on the top 5 screens, manual keyboard pass before launch), NFR-018 (only strictly necessary cookies, listed in the privacy notice; browser audit on every page before launch).
- [ux.md § Accessibility and content](../../03-design/ux.md#accessibility-and-content) — visible focus, labels, contrast ≥ 4.5:1, errors through `aria-live`, no information by colour alone; emails with a text alternative and real text; UX-13 in [UX acceptance criteria](../../03-design/ux.md#ux-acceptance-criteria); [screen inventory](../../03-design/ux.md#screen-inventory) — every page and state.
- [design § Verification strategy](../../03-design/design.md#verification-strategy) — NFR-018 / NFR-035 row (Playwright cookie check on every page, axe in CI, manual browser audit and keyboard pass); [§ Data protection](../../03-design/design.md#data-protection) — cookies: the session cookie and `XSRF-TOKEN` only.
- [quality § Definition of Done](../quality.md#definition-of-done) — D4, D15, D17.
- [WI-003](WI-003-web-shell-api-conventions.md) — axe helper, route table, smoke test; [WI-018](WI-018-dpa-acceptance-legal-pages.md) — privacy notice and cookie list in `public/legal/`; [WI-030](WI-030-batch-review-preview.md) — server-rendered email preview; [WI-039](WI-039-read-only-account-state.md), [WI-049](WI-049-read-only-controls.md) — read-only states; [WI-040](WI-040-support-grants-sessions.md) — support mode.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — E2E sign-in helper, SPA routes, Formats and language.
- Planner decisions: `a11y-screens.spec.ts` runs axe with the WCAG 2.1 A and AA rule tags on every route of the route table, in each state seeded data reaches (broker Admin and Member, Operator, public, read-only, support mode, empty and error states the API can produce), and on the HTML of a reminder preview. `cookies.spec.ts` visits every route signed out and signed in, asserts the only cookies are the session cookie and `XSRF-TOKEN` and that no request leaves the origin, and compares the names with the privacy notice's list. The keyboard pass covers the top 5 screens (home, batch, pipeline, import, client detail): Tab order, visible focus, every action reachable, dialogs keep and return focus, disabled read-only controls announced; one evidence line per screen. Fixes here are limited to the listed files (global stylesheet, shell, legal texts); any other finding goes to `deferred.md` with screen and rule (D4) and is reported before launch.

## Acceptance criteria
### AC-1: axe on every screen (UX-13)
- Given seeded staging-like data on local Compose and users signed in through the helper
- When `a11y-screens.spec.ts` runs
- Then no WCAG 2.1 A or AA violation is reported on any route and state, or each remaining one is in `deferred.md` with its screen and rule
- Verify: `cd e2e && npx playwright test tests/a11y-screens.spec.ts`; report in evidence

### AC-2: Keyboard pass on the top 5 screens
- Given home, batch, pipeline, import and client detail
- When the owner uses each with the keyboard only, in an active and a read-only account
- Then every action is reachable, focus is always visible and returns after dialogs, and disabled controls are announced with their reason
- Verify: manual-check, one evidence line per screen

### AC-3: Cookies on every page (NFR-018)
- Given every route, signed out and signed in
- When `cookies.spec.ts` runs, and the owner checks the browser's storage view on staging
- Then only the session cookie and `XSRF-TOKEN` exist, no request leaves the origin, and the privacy notice lists exactly those cookies
- Verify: `cd e2e && npx playwright test tests/cookies.spec.ts`; manual browser audit record in evidence

### AC-4: Reminder email accessibility
- Given a reminder preview for a seeded item
- When its HTML is checked with axe and the text part is read
- Then the HTML has no AA violation, carries real text rather than images, and the text alternative holds the same information
- Verify: `a11y-screens.spec.ts` preview case; review note in evidence

## Files / components
- `e2e/tests/a11y-screens.spec.ts` — axe across routes and the preview.
- `e2e/tests/cookies.spec.ts` — cookie and origin check on every page.
- `frontend/src/styles.scss` — global focus and contrast fixes (the global stylesheet WI-003 set up).
- `frontend/src/app/shared/layout/` — skip link, landmarks, focus handling fixes.
- `frontend/src/app/public/legal/` — cookie list correction if it differs.

## Out of scope
- Fixes inside feature folders (logged in `deferred.md` and reported); the reminder wording (legal sign-off, C-03); the second legal engagement.

## Verification
1. `cd e2e && npx playwright test tests/a11y-screens.spec.ts tests/cookies.spec.ts` — green, or every remaining violation logged.
2. Keyboard pass and manual cookie audit recorded in `docs/lab/evidence/`.
3. `cd frontend && npm test` — green after any fix.
