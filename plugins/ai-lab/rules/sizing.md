# Work-item sizing rules

A work item is **ready** only if every rule holds. `M` = checked mechanically by `lab_check.py`; `J` = judged by `readiness-reviewer`.

| # | Rule | Check |
|---|---|---|
| S1 | Completable in **one executor session** without losing context. `size` is `S` or `M`; there is no `L` — split instead. Fits the profile's `size_guide`. | M (`size`) + J |
| S2 | **1–5 acceptance criteria**, each `### AC-n` with `Given` / `When` / `Then` / `Verify` lines. More than 5 → split. | M |
| S3 | Touches a **small, bounded area**: `files` lists the likely files/components, at most the profile's `max_files`. | M (count) + J (bounded) |
| S4 | **No dependency on undelivered work**: every `depends_on` item exists, is planned earlier, and is `accepted` before this one starts. | M |
| S5 | **Self-contained**: the `Context` section links (with anchors) or embeds everything the executor needs; the executor never reads the whole documentation and never has to invent a decision. | M (links resolve) + J |
| S6 | States **out of scope** and **how to verify** (`Verification` section; every AC has `Verify:`). | M |
| S7 | **Traces** to ≥1 `R-nnn` or `NFR-nnn`. | M |
| S8 | `kind: modify` or `fix` → `Behavior` section with Current / Expected / Unchanged. `risk_flags` non-empty → `Rollback` section. | M |

The readiness question (J) is one sentence: **could an executor deliver this item using only what it links, without inventing a decision nothing records?**

Per-item escalation: any `risk_flags` value raises the item to Full treatment regardless of project tier — rollback plan, explicit owner approval of that item at readiness, NFR evidence at acceptance.
