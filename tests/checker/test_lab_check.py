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
        rc, out, err = run(self.tmp, "open-gate", "GATE-4", "--artifacts", "quality")
        self.assertEqual(rc, 0, out + err)
        rc, out, err = run(self.tmp, "gate", "GATE-4", "--decision", "approved", "--artifacts", "quality",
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


if __name__ == "__main__":
    unittest.main()
