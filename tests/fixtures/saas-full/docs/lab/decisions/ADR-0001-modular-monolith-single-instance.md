---
id: ADR-0001
type: adr
status: approved
version: 1.0
depends_on: [brief, nfr]
last_updated: 2026-10-17
---

# ADR-0001: One modular Spring Boot application on a single instance with Docker Compose

## Context
One person runs the service on about 15 h/week (C-05, RISK-007), within €300/month (C-04, NFR-032), at a 99% availability target (NFR-024). The MVP serves the 2 pilots; the 10× target (NFR-034) is deferred to the self-serve CR (CR-001) but should not need a redesign. The stack is Java / Spring Boot and Angular (C-07), hosted at Scaleway in the EU (C-08, NFR-012). The work includes web requests, background jobs (batch preparation, sending, deliverability evaluation, scheduled deletion, file cleanup) and Operator CLIs (export, restore steps). The owner chose the runtime shape in Q-052.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. One Spring Boot process (API, Angular bundle, jobs), Docker Compose with Caddy on one BASIC2-A2C-4G, managed PostgreSQL | Least to operate. One deployable. Jobs share the domain code. Matches the cost table. | One instance is a single point of failure, accepted at 99% (NFR-024, NFR-025). Jobs and web share CPU. | ≈ €16.79/month instance (nfr.md Operating cost). Easy to reverse: modules can be split later. |
| B. Scaleway Serverless Containers | No server to patch | Long-running jobs are awkward. Not priced. Ties the design to Scaleway. | Unpriced. Moderate lock-in. |
| C. Managed Kubernetes (Kapsule) | Scales best | Most to operate and costs the most, far beyond the 99% target and a single operator | Highest cost. Hard to justify, easy to leave. |
| D. Separate web and worker services | Jobs isolated from web load | Two deployables and two lifecycles, with no load that needs them at year-1 volume | Same instance, more ops time. Reversible. |

## Decision
**Option A** (owner, Q-052). One Spring Boot application, organised as modules with package-level boundaries (see design.md Components). It runs in Docker Compose behind Caddy on the single Scaleway instance and connects to managed PostgreSQL. Deciding reason: it is the least operations work that still meets NFR-024 and leaves a second instance possible for the deferred NFR-034, and C-05 makes operations time the scarcest resource.

## Consequences
- Every job must be safe to run on two instances at once: claim rows with `SELECT … FOR UPDATE SKIP LOCKED`, and lock scheduled tasks with ShedLock (ADR-0004). The 10× step of the self-serve CR (a second instance, nfr.md Operating cost) then needs no redesign (NFR-034, deferred).
- Deploys use a two-container swap behind Caddy, so routine deploys cause no downtime. Each migration must therefore be backward compatible with the previous release (expand / contract). An incompatible migration needs a maintenance window (NFR-024, NFR-031).
- Sessions live in PostgreSQL (ADR-0003), so they survive restarts and swaps.
- Module boundaries are enforced by ArchUnit tests (no cross-module access to repositories), which keeps a later split possible.
- RISK-007 and the NFR-025 restore path remain the answer to instance loss. No high availability (nfr.md Not applicable).
