---
type: log
---

# Deferred findings — watercolor-lora-pipeline

<!-- Append-only. Findings outside the current item's scope. Triaged at planning or release: becomes a WI, a RISK, a CR, or is dropped with a reason. -->

| Date | Found during | Finding | Location | Triage |
|---|---|---|---|---|
| 2026-10-17 | design — GATE-3 audit #4 | Owner accepted (Q-043): A-016's proxy (first order date as go-live) is untested and biases KC-05 toward "do not scale". risks.md is approved, so the accepted risk is not yet in the register. | [design A-016](03-design/design.md#shop-comparator-m-04); KC-05, M-04 | Add as the next RISK-nnn (accepted, owner's words from Q-043) at the next change request to risks.md (e.g. the NFR-002 CR for ADR-0007) |
| 2026-10-17 | plan — readiness WI-017 #1 | design#verification-strategy NFR-018 row says "no master under its final name without a `master` block", while design#master-export allows that orphan (refused by checks, overwritten on re-run). quality.md D13 follows master-export. | [design#verification-strategy](03-design/design.md#verification-strategy) | Align the row's wording in the Q-046 change request |
| 2026-10-17 | plan — readiness WI-020 #5 | KC-06 (2026-11-14) is also at risk with the first A3 around 11-10; Q-046 named KC-04, G-03 and optionally KC-03 / KC-07. | [challenge#kill-criteria](01-discovery/challenge.md#kill-criteria) | Owner decides at the Q-046 change request whether KC-06's date is included |
| 2026-10-17 | plan — readiness WI-030 #3 | quality.md D15 "manifest hashes ⊆ scans.sha256" cannot hold for a character attempt once NFR-002 is amended. | [quality](04-plan/quality.md#definition-of-done) | Amend D15 together with the NFR-002 change request (Q-050) |
