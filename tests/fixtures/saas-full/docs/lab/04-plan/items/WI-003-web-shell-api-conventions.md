---
id: WI-003
type: work-item
status: draft
version: 0.1
depends_on: [WI-001, design, ux, ADR-0003, ADR-0008]
last_updated: 2026-10-17
profile: saas
epic: EP-01
traces: [NFR-018, NFR-035, NFR-008]
kind: new
execution: todo
risk_flags: [wide-footprint]
files: [frontend/package.json, frontend/src/app/app.routes.ts, frontend/src/app/shared/layout/, frontend/src/app/shared/errors/error-messages.ts, frontend/src/app/shared/format/, backend/src/main/java/rd/platform/web/, e2e/, .github/workflows/ci.yml]
size: M
---

# WI-003: Build the web shell and the API conventions

## Goal
The Angular app is served by Spring Boot with every screen routed to its own placeholder, French formats and messages, strict security headers, and RFC 9457 errors that the SPA translates, with build, axe and E2E jobs in CI.

## Context
- [design § Web client](../../03-design/design.md#web-client) — SPA served from `/`, lazy areas `/app/**` and `/operator/**`, no third-party script, formats `dd/mm/yyyy` and `1 234,56 €`, French only, footer text.
- [ux.md § Screen inventory](../../03-design/ux.md#screen-inventory) — the screens to route; add the Operator audit view ([design § Audit](../../03-design/design.md#audit)).
- [design § Conventions](../../03-design/design.md#conventions) — `/api/v1`, ISO dates, money as decimal strings, `{items, page, size, total}`, size ≤ 100, `X-XSRF-TOKEN`.
- [design § Error model](../../03-design/design.md#error-model) — problem+json fields and the full code list; foreign tenant record → 404.
- [design § Web hardening](../../03-design/design.md#web-hardening) — CSP `default-src 'self'`, `frame-ancestors 'none'`, nosniff, `Referrer-Policy: same-origin`.
- [ADR-0003 Consequences](../../decisions/ADR-0003-authentication-sessions-mfa.md#consequences) — CSRF through Spring's cookie token, read natively by Angular's `HttpClient`.
- [ux.md § Accessibility and content](../../03-design/ux.md#accessibility-and-content) — WCAG 2.1 AA basics, tone, help line under titles.
- [backlog § Shared contracts](../backlog.md#shared-contracts) — rows SPA routes, API conventions and errors, Formats and language (this item creates them).
- Planner decisions: `size` above 100 → `400 VALIDATION_FAILED`; the footer address comes from the Angular environment value `supportAddress`, set at build from `SUPPORT_ADDRESS`.

## Acceptance criteria
### AC-1: Every screen routed
- Given the screen inventory plus the Operator audit view
- When the SPA is built
- Then each screen has a lazy route under its area pointing to its own feature folder with a French placeholder, reachable from the navigation
- Verify: `cd frontend && npm run build && npm test` — `routes.spec.ts` checks the route list against the inventory

### AC-2: Errors in RFC 9457, translated
- Given an API call that fails validation or targets an unknown ID
- When the response is returned
- Then it is `application/problem+json` with `type`, `title`, `status`, `detail`, a stable `code` and `fieldErrors` where relevant, and the SPA shows the French message mapped from every design code (unknown code → generic French message)
- Verify: `ProblemDetailsIT` (404 `NOT_FOUND`, `VALIDATION_FAILED` with `fieldErrors`, size > 100 refused); `error-messages.spec.ts` lists every design code

### AC-3: French formats and footer
- Given any page
- When dates, amounts and times are shown
- Then they read `jj/mm/aaaa`, `1 234,56 €` and Europe/Paris time, and the footer shows the support address with "N'envoyez pas de données clients par e-mail"
- Verify: pipe unit tests; Playwright smoke test asserts the footer text

### AC-4: Headers, cookies and origins
- Given the app served by Spring Boot
- When any page loads
- Then the CSP, `frame-ancestors`, nosniff and Referrer-Policy headers are set, the only cookie set so far is `XSRF-TOKEN`, and no request leaves the app's origin
- Verify: `SecurityHeadersIT`; Playwright smoke test records requests and cookies

### AC-5: CI jobs for the client
- Given a push
- When `ci.yml` runs
- Then the Angular build, unit tests and an axe check of the shell run on every push, and Playwright E2E on the main branch, with the SPA bundled into the image
- Verify: CI run showing the jobs

## Files / components
- `frontend/package.json` — Angular workspace (with `angular.json`), unit test runner.
- `frontend/src/app/app.routes.ts` — route table for every screen.
- `frontend/src/app/shared/layout/` — shell, navigation, footer.
- `frontend/src/app/shared/errors/error-messages.ts` — code → French message map.
- `frontend/src/app/shared/format/` — date, amount and time pipes.
- `backend/src/main/java/rd/platform/web/` — problem+json handler, page response type, SPA forwarding, security headers, CSRF cookie.
- `e2e/` — Playwright config, axe helper, smoke test.
- `.github/workflows/ci.yml` — client jobs and image bundling.

## Out of scope
- Feature screens (each feature item fills its folder); sign-in screens (WI-012); session cookie (WI-009); `/client-errors` (WI-006).

## Verification
1. `cd frontend && npm run build && npm test` — green.
2. `cd backend && ./mvnw verify` — `ProblemDetailsIT`, `SecurityHeadersIT` green.
3. `cd e2e && npx playwright test tests/smoke.spec.ts` — footer, headers, no third-party request, axe clean on the shell.

## Rollback
Revert the commit and redeploy the previous tag; no data involved. Under 15 minutes.
