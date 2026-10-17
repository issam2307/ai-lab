---
id: WI-003-readiness-1
type: review
subject: WI-003
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0003@1.0, ADR-0008@1.0, backlog@0.1, design@1.0, nfr@2.0, quality@0.1, ux@1.0, WI-003#12656668]
date: 2026-10-17
---

# readiness review — WI-003

## Verdict
FAIL — the design's CSP may block Angular's runtime styles and no approach is chosen; all French texts and the route list would be invented; AC-1's scope conflicts with the design; the Dockerfile is missing from the files.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5 | CSP `default-src 'self'` (design § Web hardening, ADR-0003) may block Angular's injected `<style>` elements and inlined critical CSS; no approach recorded (global stylesheet with `inlineCritical` off, server-injected nonce, or relaxed `style-src`); binds every later UI item. [no Q] | /ai-lab:plan if inside the design's CSP; /ai-lab:change-request if the CSP must be relaxed |
| 2 | major | S5 | Executor would write every user-visible text: French message per error and field code, generic fallback, navigation labels, placeholders, help lines (ux.md). [no Q] | /ai-lab:plan (code → message table, or a rule that the executor drafts under ux.md tone and the owner reviews at acceptance) |
| 3 | major | AC-1 | "Every screen" conflicts with the design: objection page is server-rendered without JS, legal pages are static, banner and footer are not routes, sign-in screens out of scope; no route/path list beyond `/invitation/:token` and `/password-reset/:token`, so `routes.spec.ts` has nothing to check. [no Q] | /ai-lab:plan (route, path, area, folder list) |
| 4 | major | S3 | WI-001 assigns SPA bundling in the `Dockerfile` to this item, but it is not listed; placeholder folders under `src/app/{public,broker,operator}/` not listed; list already at 8. [no Q] | /ai-lab:plan |
| 5 | major | S1 | Five concerns across three layers (shell and routes, format pipes, backend web conventions, Playwright/axe harness, CI and image bundling); split backend conventions (AC-2 server half, AC-4) from the SPA shell. [no Q] | /ai-lab:plan |
| 6 | minor | S5 | Default access rule for `/api/v1/**` before WI-009 not chosen; error model has no unauthenticated (401) code. [no Q] | /ai-lab:plan; /ai-lab:design if a code is added |
| 7 | minor | S5 | Problem `type` URI value and the field code for `size` > 100 not recorded. [no Q] | /ai-lab:plan |
| 8 | minor | S5 | Baking `SUPPORT_ADDRESS` at build time needs a GitHub Actions variable (not listed) and staging/production share one value; value open under Q-105, placeholder works. [Q-105 open] | /ai-lab:plan |
| 9 | minor | S5 | Angular version and unit-test runner not named in Build dependencies. [no Q] | /ai-lab:plan |

Invented decisions: CSP-compatible styling approach; all French UI and error texts; route list and paths; default `/api` access rule and 401 shape; problem `type` URI; Angular version and test runner.

## Owner decision
Pending — plan mode; CONCERNS acceptance asked in /ai-lab:plan step 6, approval at GATE-4.
