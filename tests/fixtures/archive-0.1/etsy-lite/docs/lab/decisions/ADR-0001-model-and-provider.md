---
id: ADR-0001
type: adr
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-10-17
---

# ADR-0001: AI provider and model

## Context
- **Provider: fixed.** The owner chose the Anthropic API (Q-018). The provider must not train on inputs, which is the RISK-005 condition; the cited Commercial Terms meet it (design [Data](../03-design/design.md#data)).
- **Model: chosen by the owner (Q-026).** The model drives three things: draft quality, cost (C-04 ≤ €20/month, NFR-003, R-011 guard at €15) and wall-clock time (NFR-006 ≤ 2 min). Draft quality is the binding risk: tags are borderline (RISK-002, M-02), and review time is the kill metric (M-01, C-07).
- **Anthropic's guidance** is to "start with Claude Opus 5.5 for most workloads" ([models overview](https://platform.claude.com/docs/en/about-claude/models/overview)).

Cost basis per draft (A-011): about 31K input tokens at the provisional PDF cap, and about 8K output tokens including adaptive thinking. The ceiling is 16K output tokens (`max_tokens`). Prices come from the [pricing page](https://platform.claude.com/docs/en/about-claude/pricing) (USD, checked 2026-10-17). Costs below are typical, with the ceiling in brackets.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| `claude-opus-5-5` | Anthropic's default recommendation; strongest drafts, the best odds on tags (RISK-002) and fewer edits (M-04) | "Moderate" latency, so NFR-006 must be measured (A-013). Thinking is "Adaptive (always on)", so thinking tokens are always produced | $4 in / $20 out per MTok → ≈ $0.28/draft ($0.44). **10/month ≈ $2.84 ($4.44) · 20/month ≈ $5.68 ($8.88).** Config edit, fully reversible |
| `claude-sonnet-5-5` | "Fast" latency; half the price | Draft quality on this task not measured against Opus | $2 / $10 → ≈ $0.14/draft ($0.22). **10/month ≈ $1.42 ($2.22) · 20/month ≈ $2.84 ($4.44).** Config edit |
| `claude-haiku-5-5` | "Fastest"; about 1/40 of the Opus cost | Positioned "for classification, extraction, and routing"; high quality risk on creative title and tags | $0.10 / $0.50 for prompts ≤ 100K tokens → ≈ $0.007/draft ($0.011). **10/month ≈ $0.07 ($0.11) · 20/month ≈ $0.14 ($0.22).** Config edit |

## Decision
Use the Anthropic Messages API (owner, Q-018) with `claude-opus-5-5`. Why this model: every option stays under the €15 guard, even at twice the volume with ceiling output: the worst case, $8.88, stays below €15 at any rate where one euro buys at least $0.60. So cost does not force a downgrade, and quality is the binding risk.

**Model: `claude-opus-5-5`.** Owner decision Q-026, 2026-10-17. The model ID, effort, `max_tokens` and prices live in config. Not used:
- Batch API (50 % off): asynchronous, and the owner waits at the terminal.
- Prompt caching: no cache hits at this run frequency.

## Consequences
- **Cost.** NFR-003 is met on estimate and proven by the pilot and the first bill (A-011). The guard (R-011) and the provider spend limit (Q-024) cap any error in the estimate.
- **Speed.** If the pilot misses NFR-006 (A-013), lower `effort` first, then consider Sonnet. Either change is a config edit and an owner decision.
- **Currency.** Prices are in USD, so the log converts them with `eur_per_usd`, which the owner enters from the card statement and updates monthly; the Console spend limit is `20 / eur_per_usd` USD (Q-024).
- **Model lifecycle (RISK-004).** `claude-opus-5-5` retires "not sooner than September 22, 2027". A swap is a config edit; the chat project stays the manual fallback.
- **Model constraint.** Any model chosen must support structured outputs (ADR-0002). All three options do.
