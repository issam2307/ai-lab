# Item sizing rules

An item is **ready** only if every rule holds. `M` = checked mechanically by `lab_check.py`; `J` = judged by the planner's self-check and by the challenger in Plan.

| # | Rule | Check |
|---|---|---|
| S1 | Buildable in **one builder session**: `size` is `S` or `M` (no `L` — split it), and it fits the type profile's `size_guide`. | M (`size`) + J |
| S2 | **1–5 acceptance criteria**, each `### AC-n` with `Given` / `When` / `Then` / `Verify` lines. More than 5 → split. | M |
| S3 | Touches a **small, bounded area**: `files` lists the likely files, at most the profile's `max_files`. | M (count) + J |
| S4 | **No dependency on unfinished work**: every `depends_on` item exists, comes earlier in the order, and is `accepted` before this one starts. | M |
| S5 | **Self-contained**: the `Context` section links (with anchors) or states everything the builder needs. The builder never reads the whole documentation and never has to invent a decision. | M (links resolve) + J |
| S6 | States **out of scope** and **how to verify** (`Verification` section; every criterion has `Verify:`). | M |
| S7 | **Traces** to ≥ 1 `R-nnn` or `Q-nn`. | M |
| S8 | `kind: modify` or `fix` → a `Behaviour` section with Current / Expected / Unchanged. `risk_flags` not empty → a `Rollback` section. | M |

The readiness question (J) is one sentence: **could a builder deliver this item using only what it links, without inventing a decision nothing records?**

Risky items (`risk_flags` not empty) get a concrete rollback, the Plan message names them in one question, and acceptance checks the rollback still applies. The action itself (paying, sending, publishing, deleting in a real account) stays the owner's, with a default of **no** (`interaction.md` §6).
