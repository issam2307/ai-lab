---
id: WI-046-readiness-1
type: review
subject: WI-046
kind: readiness
verdict: FAIL
reviewer: ai-lab:readiness-reviewer
basis: [ADR-0005@1.0, design@1.0, nfr@1.0, quality@0.1, WI-046#ea9f121b]
date: 2026-10-17
---

# readiness review — WI-046

## Verdict
FAIL — if the six patterns are plain substrings, the scan hits files the repo must contain, so AC-2 and AC-4 cannot pass without the executor inventing the matching rule.

## Findings
| # | Severity (blocker/major/minor) | Location (file#anchor or ID) | Finding | Fix with |
|---|---|---|---|---|
| 1 | blocker | S5, AC-2, AC-4 | Whether `hf_`, `ghp_`, `github_pat_`, `key=`, `token=` are substrings or token-shaped patterns is unstated. As substrings they match the RUNBOOK "Secrets scan" section this item writes, design.md#security, quality.md D17 and this item file; the skip list covers only `secrets.py` and `test_secrets.py`. | `/ai-lab:plan`: record the match rule per pattern and the exact skip list |
| 2 | major | S5 | Files scanned by `--data` and `--repo` unstated; `<DATA>` holds ~7 GB of weights and `.7z`; design § security limits the scan to run records, manifests, workflows, logs, but no folder/extension list is given. | `/ai-lab:plan`: list folders and extensions per flag |
| 3 | major | S5 | "Image, weight and archive extensions" has no list. | `/ai-lab:plan`: list the extensions |
| 4 | minor | S5 | No hook rule for a push to a new branch (remote SHA all zeros), which AC-4's first push is: whole history or new tip only? | `/ai-lab:plan` |
| 5 | minor | AC-4 | WI-034 uses "fixture images" without saying they are built at run time; committed `.png` fixtures would make AC-4's first push refused. | `/ai-lab:plan`: state it in WI-034 |

Invented decisions: pattern matching rule and skip list; file set scanned by `--data` / `--repo`; refused extension list; push range on a new branch; masking format.

## Owner decision
—
