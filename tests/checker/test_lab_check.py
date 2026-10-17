"""Mutation tests for lab_check.py: each test breaks the valid fixture one way and expects one finding code.

Run: python3 -m unittest discover -s tests/checker -v
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent.parent / "plugins" / "ai-lab" / "scripts" / "lab_check.py"
VALID = HERE / "valid"
WI = "docs/lab/04-plan/items/WI-001-send-confirmation.md"


def run(cwd, *args):
    p = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


class LabCheckMutations(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(VALID, self.tmp, dirs_exist_ok=True)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, rel, old, new):
        p = self.tmp / rel
        text = p.read_text()
        self.assertIn(old, text, f"fixture text not found in {rel}: {old!r}")
        p.write_text(text.replace(old, new, 1))

    def codes(self, severity="error"):
        rc, out, err = run(self.tmp, "check", "--json")
        self.assertNotEqual(rc, 2, err)
        data = json.loads(out)
        return {f["code"] for f in data["findings"] if f["severity"] == severity}

    def assertError(self, code):
        self.assertIn(code, self.codes(), f"expected error '{code}'")

    # -- baseline
    def test_valid_fixture_passes(self):
        rc, out, _ = run(self.tmp, "check")
        self.assertEqual(rc, 0, out)

    # -- status rules
    def test_unlogged_approval(self):
        self.edit("docs/lab/04-plan/quality.md", "status: draft\nversion: 0.1", "status: approved\nversion: 1.0")
        self.assertError("unlogged-approval")

    def test_approved_version_below_one(self):
        self.edit("docs/lab/state.md", "intake@1.0", "intake@0.9")
        self.edit("docs/lab/00-intake/intake.md", "version: 1.0", "version: 0.9")
        self.assertError("version")

    def test_bad_status_value(self):
        self.edit("docs/lab/04-plan/quality.md", "status: draft", "status: done")
        self.assertError("status")

    # -- structure
    def test_missing_required_section_strict(self):
        self.edit("docs/lab/02-definition/brief.md", "## Non-goals\n- Refunds.\n", "")
        self.assertIn("template-drift", self.codes("warning"))  # approved: a template change is not a defect
        self.edit("docs/lab/02-definition/brief.md", "status: approved", "status: in-review")
        self.assertError("missing-section")

    def test_empty_required_section_strict(self):
        self.edit("docs/lab/02-definition/brief.md", "Shop owner — wants time back.", "")
        self.assertError("empty-section")

    def test_clarification_marker_blocks_review(self):
        self.edit("docs/lab/02-definition/brief.md", "Manual confirmations take 30 min/day.",
                  "Manual confirmations take [NEEDS CLARIFICATION: how long?].")
        self.assertError("needs-clarification")

    def test_placeholder_in_approved(self):
        self.edit("docs/lab/02-definition/brief.md", "- Refunds.", "- {{non-goal}}")
        self.assertError("placeholder")

    def test_unrendered_marker(self):
        self.edit("docs/lab/02-definition/brief.md", "## Scope", "<!-- tier: full -->\n## Scope")
        self.assertError("template-marker")

    # -- IDs and traceability
    def test_requirement_without_goal(self):
        self.edit("docs/lab/02-definition/brief.md", "| must | G-01 |", "| must | — |")
        self.assertError("trace")

    def test_duplicate_definition(self):
        self.edit("docs/lab/02-definition/brief.md", "| G-01 | No manual", "| G-01 | Dup | x |\n| G-01 | No manual")
        self.assertError("duplicate-id")

    def test_dangling_reference(self):
        self.edit("docs/lab/02-definition/brief.md", "- R-001", "- R-001, R-009")
        self.assertError("dangling-ref")

    def test_broken_anchor(self):
        self.edit(WI, "brief.md#requirements", "brief.md#no-such-heading")
        self.edit(WI, "status: draft", "status: in-review")
        self.assertError("broken-anchor")

    def test_unknown_depends_on(self):
        self.edit("docs/lab/04-plan/quality.md", "depends_on: [brief]", "depends_on: [nope]")
        self.edit("docs/lab/04-plan/quality.md", "status: draft", "status: in-review")
        self.assertError("depends-on")

    # -- sizing rules
    def _strict_wi(self):
        self.edit(WI, "status: draft", "status: in-review")

    def test_S1_size_L(self):
        self._strict_wi()
        self.edit(WI, "size: S", "size: L")
        self.assertError("wi-field")

    def test_S2_too_many_acs(self):
        self._strict_wi()
        ac = "### AC-{n}: x\n- Given a\n- When b\n- Then c\n- Verify: d\n\n"
        extra = "".join(ac.format(n=n) for n in range(2, 7))
        self.edit(WI, "## Files / components", extra + "## Files / components")
        self.assertError("S2")

    def test_S2_missing_then(self):
        self._strict_wi()
        self.edit(WI, "- Then exactly one message is sent\n", "")
        self.assertError("S2")

    def test_S3_too_many_files(self):
        self._strict_wi()
        self.edit(WI, "files: [src/confirm.py, tests/test_confirm.py]",
                  "files: [a, b, c, d, e, f, g]")
        self.assertError("S3")

    def test_S4_unknown_dependency(self):
        self.edit(WI, "depends_on: [brief]", "depends_on: [brief, WI-009]")
        self.assertError("S4")

    def test_S4_cycle(self):
        src = self.tmp / WI
        other = src.with_name("WI-002-other.md")
        other.write_text(src.read_text().replace("WI-001", "WI-002").replace("depends_on: [brief]", "depends_on: [WI-001]"))
        self.edit(WI, "depends_on: [brief]", "depends_on: [WI-002]")
        self.assertError("S4")

    def test_S6_missing_verify(self):
        self._strict_wi()
        self.edit(WI, "- Verify: pytest tests/test_confirm.py\n", "")
        self.assertError("S6")

    def test_S7_no_traces(self):
        self._strict_wi()
        self.edit(WI, "traces: [R-001, NFR-001]", "traces: []")
        self.assertError("S7")

    def test_S8_modify_without_behavior(self):
        self._strict_wi()
        self.edit(WI, "kind: new", "kind: modify")
        self.assertError("S8")

    def test_S8_risk_flag_without_rollback(self):
        self._strict_wi()
        self.edit(WI, "risk_flags: []", "risk_flags: [money]")
        self.assertError("S8")

    # -- execution gates
    def test_execution_without_approval_or_readiness(self):
        self.edit(WI, "execution: todo", "execution: in-progress")
        codes = self.codes()
        self.assertIn("execution", codes)

    # -- phase completeness and coverage
    def test_completed_phase_with_unapproved_artifact(self):
        self.edit("docs/lab/state.md", "| GATE-2 | 2026-10-16 | approved | brief@1.0 |", "| GATE-2 | 2026-10-16 | rejected | brief@1.0 |")
        self.edit("docs/lab/02-definition/brief.md", "status: approved", "status: in-review")
        self.assertError("phase")

    def test_uncovered_requirement_after_planning(self):
        self.edit("docs/lab/state.md", "phase: 4-planning", "phase: 5-enablement")
        self.edit(WI, "traces: [R-001, NFR-001]", "traces: [NFR-001]")
        self.assertIn("coverage", self.codes())

    # -- other commands
    def test_render_strips_blocks(self):
        rc, out, _ = run(self.tmp, "render", "work-item", "--tier", "lite", "--profiles", "automation")
        self.assertEqual(rc, 0)
        self.assertIn("## Run behavior", out)
        self.assertNotIn("## Run specification", out)
        self.assertNotIn("<!-- profile", out)
        self.assertNotIn("budget:", out)

    def test_items_startable(self):
        rc, out, _ = run(self.tmp, "items", "--json")
        rows = json.loads(out)
        self.assertEqual(rows[0]["id"], "WI-001")
        self.assertFalse(rows[0]["startable"])  # draft, not approved

    def test_impact_follows_traces(self):
        rc, out, _ = run(self.tmp, "impact", "G-01", "--json")
        data = json.loads(out)
        self.assertIn("R-001", data["impacted"])
        self.assertIn("WI-001", data["impacted"])  # via R-001

    # -- gate commands
    def test_set_refuses_approved_and_in_review(self):
        rc, _, err = run(self.tmp, "set", "docs/lab/04-plan/quality.md", "status=approved")
        self.assertEqual(rc, 1)
        self.assertIn("refused", err)
        rc, _, err = run(self.tmp, "set", "docs/lab/04-plan/quality.md", "status=in-review")
        self.assertEqual(rc, 1)

    def test_set_updates_key_and_date(self):
        self.edit("docs/lab/04-plan/quality.md", "last_updated: 2026-10-16", "last_updated: 2026-01-01")
        rc, out, _ = run(self.tmp, "set", "docs/lab/04-plan/quality.md", "version=0.2")
        self.assertEqual(rc, 0, out)
        text = (self.tmp / "docs/lab/04-plan/quality.md").read_text()
        self.assertIn("version: 0.2", text)
        self.assertNotIn("2026-01-01", text)

    def test_open_gate_refuses_markers(self):
        self.edit("docs/lab/04-plan/quality.md", "Sizing rules apply.", "Sizing rules apply. [NEEDS CLARIFICATION: which?]")
        rc, _, err = run(self.tmp, "open-gate", "GATE-4", "--artifacts", "quality")
        self.assertEqual(rc, 1)
        self.assertIn("NEEDS CLARIFICATION", err)

    def test_open_gate_then_gate_approves_atomically(self):
        rc, out, err = run(self.tmp, "open-gate", "GATE-4", "--artifacts", "quality,backlog")
        self.assertEqual(rc, 0, out + err)
        rc, out, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality,backlog",
                           "--words", "ok ship it", "--next-phase", "5-enablement", "--next-action", "/ai-lab:generate-team")
        self.assertEqual(rc, 0, out + err)
        q = (self.tmp / "docs/lab/04-plan/quality.md").read_text()
        self.assertIn("status: approved", q)
        self.assertIn("version: 1.0", q)
        st = (self.tmp / "docs/lab/state.md").read_text()
        self.assertIn('| GATE-4 |', st)
        self.assertIn("quality@1.0", st)
        self.assertIn('"ok ship it"', st)
        self.assertIn("phase: 5-enablement", st)
        self.assertIn("phase_status: in-progress", st)

    def test_gate_refuses_without_words_or_review(self):
        rc, _, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality", "--words", " ")
        self.assertEqual(rc, 1)
        rc, _, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality", "--words", "yes")
        self.assertEqual(rc, 1)  # still draft: open-gate not run
        self.assertIn("in-review", err)

    def test_go_with_conditions_counts_as_approval(self):
        self.edit("docs/lab/state.md", "| GATE-1 | 2026-10-16 | approved |", "| GATE-1 | 2026-10-16 | go-with-conditions |")
        rc, out, _ = run(self.tmp, "check")
        self.assertEqual(rc, 0, out)

    def test_no_coverage_noise_before_items(self):
        (self.tmp / WI).unlink()
        self.assertNotIn("coverage", self.codes("warning") | self.codes())

    def test_next_id(self):
        rc, out, _ = run(self.tmp, "next-id", "WI")
        self.assertEqual(out.strip(), "WI-002")


    # -- Phase 4: backlog, coverage, readiness, item approval
    BACKLOG = """---
id: backlog
type: backlog
status: {status}
version: 0.1
depends_on: [brief, quality]
last_updated: 2026-10-16
---

# Backlog — Sample shop

## Delivery order
| Wave | Item | Epic | Depends on | Size |
|---|---|---|---|---|
{rows}

## Coverage
| Requirement | Work items |
|---|---|
{coverage}
"""

    def write_backlog(self, rows="| 1 | WI-001 | none | — | S |", coverage="| R-001 | WI-001 |", status="draft"):
        (self.tmp / "docs/lab/04-plan/backlog.md").write_text(
            self.BACKLOG.format(rows=rows, coverage=coverage, status=status))

    def add_item(self, n, depends="[brief]", flags="[]", extra=""):
        src = (self.tmp / WI).read_text()
        src = src.replace("id: WI-001", f"id: WI-00{n}").replace("# WI-001:", f"# WI-00{n}:")
        src = src.replace("depends_on: [brief]", f"depends_on: {depends}").replace("risk_flags: []", f"risk_flags: {flags}")
        (self.tmp / f"docs/lab/04-plan/items/WI-00{n}-x.md").write_text(src + extra)

    def add_readiness(self, wi, verdict="PASS", basis=None, n=1):
        if basis is None:
            _, out, _ = run(self.tmp, "basis", wi)
            basis = out.split(":", 1)[1].strip()
        (self.tmp / "docs/lab/reviews").mkdir(exist_ok=True)
        (self.tmp / f"docs/lab/reviews/{wi}-readiness-{n}.md").write_text(
            f"---\nid: {wi}-readiness-{n}\ntype: review\nsubject: {wi}\nkind: readiness\nverdict: {verdict}\n"
            f"reviewer: ai-lab:readiness-reviewer\nbasis: {basis}\ndate: 2026-10-16\n---\n\n# r\n")

    def test_backlog_order_missing_item(self):
        self.write_backlog(rows="| 1 | WI-009 | none | — | S |", status="in-review")
        self.assertError("order")

    def test_backlog_order_dependency_wave(self):
        self.add_item(2, depends="[brief, WI-001]")
        self.write_backlog(rows="| 1 | WI-001 | none | — | S |\n| 1 | WI-002 | none | WI-001 | S |", status="in-review")
        self.assertError("order")
        self.write_backlog(rows="| 1 | WI-001 | none | — | S |\n| 2 | WI-002 | none | WI-001 | S |", status="in-review")
        self.assertNotIn("order", self.codes())

    def test_coverage_error_when_backlog_in_review_and_deferral_exempts(self):
        self.edit(WI, "traces: [R-001, NFR-001]", "traces: [NFR-001]")
        self.write_backlog(coverage="| R-001 | — |", status="in-review")
        self.assertIn("coverage", self.codes())
        self.write_backlog(coverage="| R-001 | deferred — Q-001 owner answer |", status="in-review")
        self.assertNotIn("coverage", self.codes() | self.codes("warning"))

    def test_epic_must_be_defined(self):
        self.edit(WI, "epic: none", "epic: EP-07")
        self.edit(WI, "status: draft", "status: in-review")
        self.assertError("wi-field")

    def test_approved_item_needs_readiness(self):
        self.edit(WI, "status: draft\nversion: 0.1", "status: approved\nversion: 1.0")
        self.edit("docs/lab/state.md", '| GATE-3 | 2026-10-16 | skipped | — | "skip design" |',
                  '| GATE-3 | 2026-10-16 | skipped | — | "skip design" |\n| READY | 2026-10-16 | approved | WI-001@1.0 | "yes" |')
        self.assertError("readiness")

    def test_approve_items_requires_readiness_then_records_row(self):
        rc, _, err = run(self.tmp, "approve-items", "--items", "WI-001", "--words", "yes")
        self.assertEqual(rc, 1)
        self.assertIn("readiness", err)
        self.add_readiness("WI-001")
        rc, out, err = run(self.tmp, "approve-items", "--items", "WI-001", "--words", "Approve WI-001")
        self.assertEqual(rc, 0, out + err)
        st = (self.tmp / "docs/lab/state.md").read_text()
        self.assertIn('| READY |', st)
        self.assertIn("WI-001@1.0", st)
        self.assertIn("phase: 4-planning", st)  # approve-items never moves the phase

    def test_risk_flagged_item_is_approved_alone(self):
        self.add_item(2, flags="[money]", extra="\n## Rollback\nRevert the job and refund by hand.\n")
        self.add_readiness("WI-001")
        self.add_readiness("WI-002")
        rc, _, err = run(self.tmp, "approve-items", "--items", "WI-001,WI-002", "--words", "yes")
        self.assertEqual(rc, 1)
        self.assertIn("alone", err)
        rc, out, err = run(self.tmp, "approve-items", "--items", "WI-002", "--words", "Approve WI-002")
        self.assertEqual(rc, 0, out + err)

    def test_risk_flagged_item_in_shared_row_is_flagged(self):
        self.add_item(2, flags="[money]", extra="\n## Rollback\nRevert.\n")
        self.add_readiness("WI-002")
        self.edit("docs/lab/04-plan/items/WI-002-x.md", "status: draft\nversion: 0.1", "status: approved\nversion: 1.0")
        self.edit("docs/lab/state.md", '| GATE-3 | 2026-10-16 | skipped | — | "skip design" |',
                  '| GATE-3 | 2026-10-16 | skipped | — | "skip design" |\n| GATE-4 | 2026-10-16 | approved | quality@1.0, WI-002@1.0 | "yes" |')
        self.assertIn("risk-approval", self.codes())

    def test_jit_ready_then_stale_after_major_change(self):
        self.add_readiness("WI-001")
        run(self.tmp, "approve-items", "--items", "WI-001", "--words", "yes")
        rc, out, _ = run(self.tmp, "jit", "WI-001")
        self.assertEqual(rc, 0, out)
        self.assertIn("READY WI-001", out)
        # the brief changes after approval (CR): MAJOR bump
        self.edit("docs/lab/02-definition/brief.md", "version: 1.0", "version: 2.0")
        self.edit("docs/lab/state.md", "brief@1.0", "brief@1.0, brief@2.0")
        rc, out, _ = run(self.tmp, "jit", "WI-001")
        self.assertEqual(rc, 1)
        self.assertIn("brief@1.0 → brief@2.0", out)
        self.assertIn("stale-readiness", self.codes("warning"))

    def test_jit_first_approval_is_not_a_change(self):
        self.add_readiness("WI-001")  # basis records quality@0.1
        rc, out, err = run(self.tmp, "open-gate", "GATE-4", "--artifacts", "quality,backlog,WI-001")
        self.assertEqual(rc, 0, out + err)
        rc, out, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality,backlog,WI-001",
                           "--words", "approve", "--next-phase", "5-enablement")
        self.assertEqual(rc, 0, out + err)
        rc, out, _ = run(self.tmp, "jit", "WI-001")
        self.assertEqual(rc, 0, out)

    def test_jit_blocks_on_unaccepted_dependency(self):
        self.add_item(2, depends="[brief, WI-001]")
        self.add_readiness("WI-002")
        run(self.tmp, "approve-items", "--items", "WI-002", "--words", "yes")
        rc, out, _ = run(self.tmp, "jit", "WI-002")
        self.assertEqual(rc, 1)
        self.assertIn("dependency WI-001 is todo", out)

    def test_gate_refuses_items_without_readiness(self):
        run(self.tmp, "open-gate", "GATE-4", "--artifacts", "quality,WI-001")
        rc, _, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality,WI-001",
                         "--words", "approve")
        self.assertEqual(rc, 1)
        self.assertIn("readiness", err)

    def test_adr_must_trace(self):
        (self.tmp / "docs/lab/decisions").mkdir()
        (self.tmp / "docs/lab/decisions/ADR-0001-x.md").write_text(
            "---\nid: ADR-0001\ntype: adr\nstatus: in-review\nversion: 0.1\ndepends_on: [brief]\n"
            "last_updated: 2026-10-16\n---\n\n# ADR-0001: Use cron\n\n## Context\nWe need a schedule.\n\n"
            "## Options\n| Option | Pros | Cons | Cost / reversibility |\n|---|---|---|---|\n| cron | simple | none | low |\n\n"
            "## Decision\ncron\n\n## Consequences\nnone\n")
        self.assertError("trace")

    def test_item_edit_after_review_makes_readiness_stale(self):
        self.add_readiness("WI-001")
        rc, out, _ = run(self.tmp, "items", "--json")
        self.assertEqual(json.loads(out)[0]["readiness"], "PASS")
        self.edit(WI, "- Refund messages.", "- Refund messages.\n- Cancellation messages.")
        self.assertIn("stale-readiness", self.codes("warning"))
        rc, out, _ = run(self.tmp, "items", "--json")
        self.assertEqual(json.loads(out)[0]["readiness"], "PASS (stale)")
        rc, _, err = run(self.tmp, "approve-items", "--items", "WI-001", "--words", "yes")
        self.assertEqual(rc, 1)
        self.assertIn("text changed", err)

    # -- Phase 5: execution and change control
    def approve_wi001(self):
        self.add_readiness("WI-001")
        rc, out, err = run(self.tmp, "approve-items", "--items", "WI-001", "--words", "yes")
        self.assertEqual(rc, 0, out + err)

    def write_acceptance(self, verdict="ACCEPT"):
        (self.tmp / "docs/lab/evidence").mkdir(exist_ok=True)
        (self.tmp / "docs/lab/evidence/WI-001-1.md").write_text(
            "---\nid: WI-001-1\ntype: evidence\nsubject: WI-001\nkind: acceptance\nverdict: recorded\ndate: 2026-10-17\n---\n\n# e\n")
        (self.tmp / "docs/lab/reviews/WI-001-acceptance-1.md").write_text(
            f"---\nid: WI-001-acceptance-1\ntype: review\nsubject: WI-001\nkind: acceptance\nverdict: {verdict}\n"
            "reviewer: ai-lab:acceptance-reviewer\ndate: 2026-10-17\n---\n\n# a\n")

    def test_set_refuses_execution_shortcuts(self):
        rc, _, err = run(self.tmp, "set", WI, "execution=accepted")
        self.assertEqual(rc, 1)
        rc, _, err = run(self.tmp, "set", WI, "execution=in-progress")
        self.assertEqual(rc, 1)

    def test_start_item_requires_ready(self):
        rc, _, _ = run(self.tmp, "start-item", "WI-001")
        self.assertEqual(rc, 1)
        self.approve_wi001()
        rc, out, err = run(self.tmp, "start-item", "WI-001")
        self.assertEqual(rc, 0, out + err)
        self.assertIn("execution: in-progress", (self.tmp / WI).read_text())
        rc, out, _ = run(self.tmp, "check")
        self.assertEqual(rc, 0, out)  # base_commit (if any) does not make readiness stale

    def test_accept_item_needs_delivery_evidence_and_accept_verdict(self):
        self.approve_wi001()
        run(self.tmp, "start-item", "WI-001")
        rc, _, err = run(self.tmp, "accept-item", "WI-001", "--decision", "accepted", "--words", "ok")
        self.assertEqual(rc, 1)
        self.assertIn("delivered", err)
        run(self.tmp, "set", WI, "execution=delivered")
        self.write_acceptance("REJECT")
        rc, _, err = run(self.tmp, "accept-item", "WI-001", "--decision", "accepted", "--words", "ok")
        self.assertEqual(rc, 1)
        self.assertIn("ACCEPT", err)
        self.write_acceptance("ACCEPT")
        rc, out, err = run(self.tmp, "accept-item", "WI-001", "--decision", "accepted", "--words", "Accept WI-001")
        self.assertEqual(rc, 0, out + err)
        self.assertIn("| ACCEPT |", (self.tmp / "docs/lab/state.md").read_text())
        rc, out, _ = run(self.tmp, "check")
        self.assertEqual(rc, 0, out)

    def test_reopen_bumps_major_and_marks_reopened(self):
        (self.tmp / "docs/lab/changes").mkdir()
        (self.tmp / "docs/lab/changes/CR-001-x.md").write_text(
            "---\nid: CR-001\ntype: change-request\nstatus: draft\nversion: 0.1\ndepends_on: [brief]\n"
            "last_updated: 2026-10-17\n---\n\n# CR-001: x\n")
        rc, out, err = run(self.tmp, "reopen", "--cr", "CR-001", "--artifacts", "brief", "--words", "yes, change R-001")
        self.assertEqual(rc, 0, out + err)
        b = (self.tmp / "docs/lab/02-definition/brief.md").read_text()
        self.assertIn("version: 2.0", b)
        self.assertIn("status: draft", b)
        self.assertIn("| CR-001 |", (self.tmp / "docs/lab/state.md").read_text())
        self.assertNotIn("phase", self.codes())
        self.assertIn("reopened", self.codes("warning"))
        rc, _, err = run(self.tmp, "reopen", "--cr", "CR-001", "--artifacts", "quality", "--words", "x")
        self.assertEqual(rc, 1)  # not approved

    def test_team_validation(self):
        rc, out, _ = run(self.tmp, "team")
        self.assertEqual(rc, 1)
        self.assertIn("no generated agent", out)
        (self.tmp / ".claude/agents").mkdir(parents=True)
        (self.tmp / ".claude/skills/sample-shop-deliver").mkdir(parents=True)
        agent = ("---\nname: sample-shop-automation-engineer\ndescription: x\ntools: Read, Edit, Bash\nmodel: inherit\n---\n"
                 "body\n<!-- keep -->\n<!-- /keep -->\n")
        (self.tmp / ".claude/agents/sample-shop-automation-engineer.md").write_text(agent)
        (self.tmp / ".claude/skills/sample-shop-deliver/SKILL.md").write_text(
            "---\nname: sample-shop-deliver\ndescription: d\n---\n| `sample-shop-automation-engineer` | all |\n"
            "| `sample-shop-test-engineer` | verify |\n<!-- keep -->\n<!-- /keep -->\n")
        (self.tmp / "CLAUDE.md").write_text("<!-- ai-lab:begin -->\nx\n<!-- ai-lab:end -->\n")
        rc, out, _ = run(self.tmp, "team")
        self.assertEqual(rc, 1)
        self.assertIn("sample-shop-test-engineer", out)  # routed but not generated
        (self.tmp / ".claude/agents/sample-shop-test-engineer.md").write_text(
            agent.replace("automation-engineer", "test-engineer").replace("tools: Read, Edit, Bash", "tools: Read, Agent"))
        rc, out, _ = run(self.tmp, "team")
        self.assertIn("must not have the Agent tool", out)
        (self.tmp / ".claude/agents/sample-shop-test-engineer.md").write_text(agent.replace("automation-engineer", "test-engineer"))
        rc, out, _ = run(self.tmp, "team")
        self.assertEqual(rc, 0, out)

    def test_render_generated_templates(self):
        rc, out, _ = run(self.tmp, "render", "generated/agent", "--tier", "lite", "--profiles", "automation")
        self.assertEqual(rc, 0)
        self.assertIn("<!-- keep -->", out)

    def test_release_check(self):
        rc, out, _ = run(self.tmp, "release-check")
        self.assertEqual(rc, 1)
        self.assertIn("must be accepted", out)
        self.approve_wi001()
        run(self.tmp, "start-item", "WI-001")
        run(self.tmp, "set", WI, "execution=delivered")
        self.write_acceptance("ACCEPT")
        run(self.tmp, "accept-item", "WI-001", "--decision", "accepted", "--words", "ok")
        rc, out, _ = run(self.tmp, "release-check")
        self.assertEqual(rc, 0, out)
        self.assertIn("READY", out)

    def test_edit_after_approval_is_an_error(self):
        rc, out, err = run(self.tmp, "open-gate", "GATE-4", "--artifacts", "quality,backlog")
        rc, out, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality,backlog",
                           "--words", "ok", "--next-phase", "5-enablement")
        self.assertEqual(rc, 0, out + err)
        self.assertRegex((self.tmp / "docs/lab/state.md").read_text(), r"quality@1\.0#[0-9a-f]{8}")
        self.edit("docs/lab/04-plan/quality.md", "Sizing rules apply.", "Sizing rules apply, mostly.")
        self.assertIn("edited-after-approval", self.codes())

    def test_gate_refuses_artifact_with_errors(self):
        self.edit("docs/lab/04-plan/quality.md", "Sizing rules apply.", "Sizing rules apply (see C-09).")
        run(self.tmp, "open-gate", "GATE-4", "--artifacts", "quality,backlog")
        rc, _, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality,backlog",
                         "--words", "ok", "--next-phase", "5-enablement")
        self.assertEqual(rc, 1)
        self.assertIn("dangling-ref", err)

    # -- audit fixes (Phase 6)
    def test_latest_record_is_highest_attempt_number(self):
        self.add_readiness("WI-001", "PASS", n=2)
        self.add_readiness("WI-001", "FAIL", n=10)
        rc, out, err = run(self.tmp, "approve-items", "--items", "WI-001", "--words", "yes")
        self.assertEqual(rc, 1, out + err)

    def test_owner_words_with_pipe_and_newline_stay_in_one_cell(self):
        self.approve_wi001()
        state = (self.tmp / "docs/lab/state.md")
        run(self.tmp, "open-gate", "GATE-4", "--artifacts", "quality,backlog")
        rc, out, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality,backlog",
                           "--words", "yes | but\nlater", "--next-phase", "5-enablement")
        self.assertEqual(rc, 0, out + err)
        row = [l for l in state.read_text().splitlines() if l.startswith("| GATE-4")][-1]
        self.assertIn("yes \\| but", row)
        self.assertEqual(self.codes(), set())

    def test_set_refuses_status_change_on_approved_file(self):
        rc, _, err = run(self.tmp, "set", "docs/lab/02-definition/brief.md", "status=draft")
        self.assertEqual(rc, 1)
        self.assertIn("reopen", err)
        rc, _, err = run(self.tmp, "set", "docs/lab/02-definition/brief.md", "status=superseded", "--cr", "CR-001")
        self.assertEqual(rc, 0, err)

    def test_render_drops_missing_depends_on(self):
        rc, out, err = run(self.tmp, "render", "design", "--tier", "lite", "--profiles", "automation",
                           "--out", "docs/lab/03-design/design.md")
        self.assertEqual(rc, 0, err)
        text = (self.tmp / "docs/lab/03-design/design.md").read_text()
        self.assertIn("depends_on: [brief]", text)

    def test_tier_change_row_leaves_phase_in_progress(self):
        self.edit("docs/lab/state.md", "phase_status: in-progress", "phase_status: awaiting-gate")
        rc, out, err = run(self.tmp, "gate", "CR-001", "--decision", "tier-change", "--words", "go standard")
        self.assertEqual(rc, 0, out + err)
        self.assertIn("phase_status: in-progress", (self.tmp / "docs/lab/state.md").read_text())

    def test_skip_only_where_tiers_allow(self):
        rc, _, err = run(self.tmp, "gate", "GATE-1", "--decision", "skipped", "--words", "skip")
        self.assertEqual(rc, 1)
        self.assertIn("cannot be skipped", err)
        self.edit("docs/lab/state.md", "mode: greenfield", "mode: brownfield")
        rc, out, err = run(self.tmp, "gate", "GATE-1", "--decision", "skipped", "--words", "skip")
        self.assertIn("recorded | GATE-1", out, err)  # (the fixture then lacks onboarding.md: an unrelated error)
        self.edit("docs/lab/state.md", "tier: lite", "tier: full")
        rc, _, err = run(self.tmp, "gate", "GATE-2", "--decision", "skipped", "--words", "skip")
        self.assertEqual(rc, 1)

if __name__ == "__main__":
    unittest.main()
