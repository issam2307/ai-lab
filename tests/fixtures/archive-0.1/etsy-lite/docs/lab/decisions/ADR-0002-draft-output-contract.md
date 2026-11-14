---
id: ADR-0002
type: adr
status: approved
version: 1.0
depends_on: [brief]
last_updated: 2026-10-17
---

# ADR-0002: Draft output contract — structured JSON, local assembly and checks

## Context
- R-004 says the description holds every template heading in order, that the **tool** fixes the layout, and that the model writes only the section content. Template reformatting was about 7 of the 14 baseline minutes, the cause that authorised the build (C-01).
- R-005 and NFR-002: no draft reaches the owner with an unflagged Etsy format violation.
- M-03: 100 % of drafts paste cleanly. R-010, R-012 and R-013 add content rules.
- The model's raw text therefore has to come back in a shape the code can rely on.

Facts from the [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) page:
- `output_config.format` with a JSON schema works on `claude-opus-5-5`, `claude-sonnet-5-5` and `claude-haiku-5-5`.
- It works with thinking: grammars apply only to the final output.
- It is incompatible with prefill and with citations.
- Schemas do not support `maxLength`, or array limits beyond `minItems` 0/1.

## Options
| Option | Pros | Cons | Cost / reversibility |
|---|---|---|---|
| A. JSON schema (`title`, `tags[]`, `sections[{heading ∈ template enum, content}]`); the tool assembles the description; the Checker enforces every limit | Layout guaranteed by code (R-004); parsing cannot fail on valid output; the heading enum restricts the model to template headings | Limits still checked locally; the schema is rebuilt from the template each run | ≈ 3 h in model client and assembler. Internal, reversible |
| B. Free text with delimiter lines, parsed by regex | No schema | Fragile parsing; the model can reorder or drop headings, so repair logic is needed | Similar build effort, more failure paths |
| C. The same schema carried as a strict tool (`strict: true`) | Schema-valid as well | Tool-call plumbing for no gain over A | Slightly more code |
| D. The model writes the whole description; the checker only verifies headings | Simplest prompt | Contradicts R-004 ("the tool fixes the layout"); this was the baseline's main edit cause | Rejected: out of the approved scope |

## Decision
**A.** It is the only option where the layout is produced by code rather than requested from the model, which is exactly what R-004 asks for.

Heading convention: the template sits between `=== TEMPLATE ===` and `=== END TEMPLATE ===`, and each heading line starts with `# `. Owner decision Q-023, 2026-10-17.

## Consequences
- **The Checker is the single authority** for the Etsy limits (13 tags, ≤ 20 characters, allowed characters, title ≤ 140). Those limits are constants in `etsy_rules.py` and are re-verified at plan (C-09). See the design's [Checker](../03-design/design.md#checker).
- **The style file carries the heading markers.** The owner adds them once (Q-023); the Style loader stops the run if they are missing.
- **R-013 numbers are checked locally too.** Numbers from notes.txt or the PDF text pass unless they contradict notes.txt (Q-025); see the design's [Checker](../03-design/design.md#checker).
- **Failure paths.** A refusal, `max_tokens` or unparsable JSON goes to the provider-error path: no draft, exit 2 (NFR-005).
- **Model constraint.** Any future model must support structured outputs. All current models listed on the page do (RISK-004).
