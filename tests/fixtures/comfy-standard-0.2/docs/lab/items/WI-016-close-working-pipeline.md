---
id: WI-016
type: item
status: approved
version: 1.0
depends_on: [plan, WI-007, WI-009, WI-015]
last_updated: 2026-11-14
type_profile: automation
traces: [R-007]
kind: new
execution: todo
risk_flags: []
files: [pyproject.toml, CHANGELOG.md]
size: S
hours: 1
---

# WI-016: Close the working pipeline: network check and version bump

## Goal
The working pipeline with its style check (C-07, A-061, A-069; due 2026-12-26, landing about 2027-01-26, O-034) is shown to send nothing off the PC, and it carries version `0.2.0` with a changelog entry (A-067).

## Context
- [plan § Solution](../plan.md#solution): what the working pipeline is and what comes after it.
- [plan § Owner approvals, delivery and listing](../plan.md#owner-approvals-delivery-and-listing): no code path uploads, emails or posts; `127.0.0.1` is the only address.
- [plan § How it is checked](../plan.md#how-it-is-checked): row R-007. [Done rules](../plan.md#done-rules): DONE-12, DONE-13.
- [plan § Shared rules](../plan.md#shared-rules): rows Repository layout (`CHANGELOG.md` at the root), Commands.
- [plan § Item order](../plan.md#item-order) and [Not in this version](../plan.md#not-in-this-version): the commands built in this version, and what is not built yet.
- [assumptions](../assumptions.md#assumptions): A-015 (Shopify only), A-067 and A-069 (version numbers; the style check is in `0.2.0`).

## Acceptance criteria
### AC-1: Nothing leaves the PC
- Given the whole `wcp/` source and `scripts/`
- When the network test and a code search run
- Then the only address is `127.0.0.1`, and no upload, mail, Shopify or other outside call exists. The only downloads are the pinned installs in `scripts/install.sh` (R-007, DONE-13).
- Verify: `~/.venvs/wcp/bin/python -m pytest tests/test_doctor.py -k network`; `grep -rnE "https?://|smtp|shopify" wcp/ scripts/`, every hit explained in the evidence

### AC-2: The version is bumped
- Given `pyproject.toml` at `0.1.0`
- When the version is bumped
- Then it reads `0.2.0`, and `CHANGELOG.md` has a dated `0.2.0` entry listing each `wcp` command of this version (`comfy`, `doctor`, `dataset`, `train`, `backup`, `generate`, `stop`, `eval`, `enlarge`, `finish`) and the known limits: Shopify only; publisher sets wait for the contract check; nothing is listed until its listing check is signed; no character models, remake or prune yet; no upload.
- Verify: `~/.venvs/wcp/bin/pip install -e .`, then `~/.venvs/wcp/bin/pip show wcp` shows `0.2.0`; `~/.venvs/wcp/bin/python -m pytest tests/` passes; `wcp doctor` exits 0

## Files
- `pyproject.toml`: version `0.2.0`
- `CHANGELOG.md`: the `0.2.0` entry

## Behaviour
<!-- optional -->

## Run behaviour
Run once by the builder as the last item of this version. It reads the code and changes no data under the data root. Re-running the checks is safe; the bump is done once.

## Out of scope
- Tagging or pushing the release (Ship, explicit yes only). The `1.0.0` bump: the last of the items under Not in this version (A-067). Any code change: a failed search goes back to the item that added the call.

## Verification
1. The AC-1 test and code search, with each hit explained.
2. `pip install -e .` and `pip show wcp` shows `0.2.0`.
3. `~/.venvs/wcp/bin/python -m pytest tests/`: all pass.
4. `wcp doctor` exits 0.
