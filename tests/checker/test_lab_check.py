"""Tests for lab_check.py (plugin 0.2) and for the plugin's structure.

Mutation tests break the valid fixture one way and expect one finding code. The fixture is
built by tests/checker/build_fixture.py with lab_check's own commands.

Run: python3 -m unittest discover -s tests/checker -v
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
PLUGIN = REPO / "plugins" / "ai-lab"
SCRIPT = PLUGIN / "scripts" / "lab_check.py"
VALID = HERE / "valid"
LAB = "docs/lab"
WI1 = f"{LAB}/items/WI-001-read-paid-orders.md"
WI2 = f"{LAB}/items/WI-002-send-confirmations-once.md"


sys.path.insert(0, str(REPO / "tests" / "dryrun"))
import headers  # noqa: E402  the step-header rule, shared with drive.py


def run(cwd, *args):
    p = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


class Base(unittest.TestCase):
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

    def append(self, rel, text):
        p = self.tmp / rel
        p.write_text(p.read_text().rstrip("\n") + "\n" + text)

    def codes(self, severity="error"):
        rc, out, err = run(self.tmp, "check", "--json")
        self.assertNotEqual(rc, 2, err)
        return {f["code"] for f in json.loads(out)["findings"] if f["severity"] == severity}

    def assertError(self, code):
        self.assertIn(code, self.codes(), f"expected error '{code}'")

    def lab(self, *args):
        return run(self.tmp, *args)


class Mutations(Base):
    def test_valid_fixture_passes(self):
        rc, out, _ = self.lab("check")
        self.assertEqual(rc, 0, out)
        self.assertIn("0 error(s), 0 warning(s)", out)

    # state
    def test_schema_version(self):
        self.edit(f"{LAB}/state.md", "schema_version: 2", "schema_version: 1")
        self.assertError("state")

    def test_unknown_step(self):
        self.edit(f"{LAB}/state.md", "step: 3-build", "step: 6-execution")
        self.assertError("state")

    def test_unknown_type(self):
        self.edit(f"{LAB}/state.md", "types: [automation]", "types: [processing-pipeline]")
        self.assertError("state")

    def test_deep_mode_not_available(self):
        self.edit(f"{LAB}/state.md", "mode: quick", "mode: deep")
        self.assertError("state")

    # status
    def test_unlogged_approval(self):
        self.edit(f"{LAB}/state.md", "brief@1.0#", "brief@9.0#")
        self.assertError("unlogged-approval")

    def test_edited_after_approval(self):
        self.edit(f"{LAB}/brief.md", "about 30 minutes a day", "about 45 minutes a day")
        self.assertError("edited-after-approval")

    def test_in_review_status_is_gone(self):
        self.edit(f"{LAB}/plan.md", "status: approved", "status: in-review")
        self.assertError("status")

    def test_placeholder_in_approved(self):
        self.edit(f"{LAB}/conventions.md", "available after WI-001", "{{when}}")
        self.assertError("placeholder")

    def test_clarification_marker_is_an_error(self):
        self.edit(f"{LAB}/brief.md", "Customers sometimes wait hours.", "[NEEDS CLARIFICATION: how long?]")
        self.assertError("marker")

    # structure
    def test_missing_section_in_approved_is_drift(self):
        self.edit(f"{LAB}/brief.md", "## Not now\n- Shipping notifications — a separate process.\n", "")
        self.assertIn("template-drift", self.codes("warning"))

    def test_empty_section_in_approved(self):
        self.edit(f"{LAB}/brief.md", "The shop owner — wants the time back. Customers — want a quick confirmation.", "")
        self.assertError("empty-section")

    def test_unrendered_marker(self):
        self.edit(f"{LAB}/plan.md", "## Decisions", "<!-- type: saas -->\n## Decisions")
        self.assertError("template-marker")

    # IDs
    def test_dangling_ref(self):
        self.edit(f"{LAB}/plan.md", "(R-001, R-002)", "(R-001, R-009)")
        self.assertError("dangling-ref")

    def test_requirement_must_trace_a_goal(self):
        self.edit(f"{LAB}/brief.md", "| R-003 | A daily summary of sent confirmations | should | G-01 |",
                  "| R-003 | A daily summary of sent confirmations | should | — |")
        self.assertError("trace")

    def test_decision_must_trace(self):
        self.edit(f"{LAB}/plan.md", "Fewest moving parts for R-002", "Fewest moving parts")
        self.assertError("trace")

    def test_duplicate_definition(self):
        self.edit(f"{LAB}/brief.md", "| R-003 |", "| R-002 |")
        self.assertError("duplicate-id")

    # items
    def test_size_L(self):
        self.edit(WI2, "size: M", "size: L")
        self.assertError("item-field")

    def test_more_than_five_criteria(self):
        extra = "".join(f"### AC-{n}: more\n- Given a\n- When b\n- Then c\n- Verify: `true`\n\n" for n in range(2, 7))
        self.edit(WI2, "## Files", extra + "## Files")
        self.assertError("S2")

    def test_criterion_without_verify(self):
        self.edit(WI2, "- Verify: `python3 -m unittest tests.test_send -v`", "")
        self.assertError("S6")

    def test_too_many_files(self):
        self.edit(WI2, "files: [mailer/send.py, tests/test_send.py]", "files: [a, b, c, d, e, f, g]")
        self.assertError("S3")

    def test_risk_flag_needs_rollback(self):
        self.edit(WI2, "## Rollback\nStop the schedule; delete nothing. Re-running is safe because sent orders are recorded.\n", "")
        self.assertError("S8")

    def test_item_type_must_be_a_project_type(self):
        self.edit(WI2, "type_profile: automation", "type_profile: game")
        self.assertError("item-type")

    def test_trace_must_be_defined(self):
        self.edit(WI2, "traces: [R-001, R-002, Q-01]", "traces: [R-001, R-007]")
        self.assertError("S7")

    def test_dependency_cycle(self):
        self.edit(WI1, "depends_on: [plan]", "depends_on: [plan, WI-002]")
        self.assertError("S4")

    def test_item_missing_from_order(self):
        self.edit(f"{LAB}/plan.md", "| 2 | WI-002 Send confirmations once | M | 3 | WI-001 | sends to customers |\n", "")
        self.assertError("order")

    def test_requirement_not_covered(self):
        self.edit(f"{LAB}/plan.md", "| R-003 | not now — the owner reads the run log instead |\n", "")
        self.assertError("coverage")

    def test_accepted_needs_judged_evidence(self):
        self.edit(f"{LAB}/evidence/WI-001-1.md", "verdict: accepted", "verdict: pending")
        self.assertError("execution")

    # logs
    def test_noted_objection_needs_words(self):
        self.edit(f"{LAB}/challenges.md", '| yes | noted | "noted, continue" |', "| yes | noted | |")
        self.assertError("log")

    def test_bad_objection_status(self):
        self.edit(f"{LAB}/challenges.md", "| no | logged |", "| no | ignored |")
        self.assertError("log")

    def test_high_objection_is_never_only_logged(self):
        self.edit(f"{LAB}/challenges.md", "Fix: send only after the order is marked paid. | yes | fixed |",
                  "Fix: send only after the order is marked paid. | no | logged |")
        self.assertError("hidden-high")

    def test_serious_category_is_always_high(self):
        for cat in ("legal", "money", "data loss", "irreversible", "stop rule", "owner's stop rule"):
            with self.subTest(cat=cat):
                row = f"| O-002 | 1-shape | medium | {cat} |"
                self.edit(f"{LAB}/challenges.md", "| O-002 | 1-shape | medium | other |", row)
                self.assertError("category")
                self.edit(f"{LAB}/challenges.md", row, "| O-002 | 1-shape | medium | other |")

    def test_other_category_may_be_medium(self):
        self.assertNotIn("category", self.codes())

    def test_unknown_category(self):
        self.edit(f"{LAB}/challenges.md", "| O-003 | 1-shape | low | other |", "| O-003 | 1-shape | low | style |")
        self.assertError("category")

    def test_coverage_row_missing(self):
        self.edit(f"{LAB}/challenges.md", "| 1-shape | U7 |", "| 1-shape | X7 |")
        rc, out, _ = run(self.tmp, "check")
        self.assertIn("[coverage] 1-shape: no coverage row for U7", out)

    def test_coverage_profile_line_missing(self):
        self.edit(f"{LAB}/challenges.md", "| 2-plan | automation 6 |", "| 2-plan | nothing |")
        rc, out, _ = run(self.tmp, "check")
        self.assertIn("2-plan: no coverage row for automation 6", out)

    def test_coverage_result_must_be_one_of_three(self):
        self.edit(f"{LAB}/challenges.md", "| 1-shape | U9 | covered by C-01 |", "| 1-shape | U9 | fine |")
        self.assertError("coverage")

    def test_approve_refuses_without_coverage(self):
        self.edit(f"{LAB}/state.md", "step: 3-build", "step: 2-plan")
        self.edit(f"{LAB}/plan.md", "status: approved", "status: draft")
        self.edit(f"{LAB}/challenges.md", "| 2-plan | U1 |", "| 2-plan | gone |")
        rc, _, err = self.lab("approve", "plan", "--files", "plan", "--words", "ok")
        self.assertEqual(rc, 1)
        self.assertIn("challenges.md coverage: 2-plan: no coverage row for U1", err)

    def test_missing_log(self):
        (self.tmp / LAB / "challenges.md").unlink()
        self.assertError("log")

    # steps
    def test_earlier_step_file_must_be_approved(self):
        self.edit(f"{LAB}/brief.md", "status: approved", "status: draft")
        self.assertError("step")


class Commands(Base):
    def test_render_refuses_unknown_type_and_stage(self):
        self.assertEqual(self.lab("render", "brief", "--types", "pipeline", "--stage", "new")[0], 1)
        self.assertEqual(self.lab("render", "brief", "--types", "saas", "--stage", "greenfield")[0], 1)
        self.assertEqual(self.lab("render", "brief", "--types", "saas,game,other", "--stage", "new")[0], 1)

    def test_render_every_template_for_every_type_and_stage(self):
        types = ["saas", "game", "digital-product", "automation", "other"]
        for tp in sorted((PLUGIN / "templates").rglob("*.md")):
            name = str(tp.relative_to(PLUGIN / "templates"))[:-3]
            for t in types:
                for stage in ("new", "ongoing"):
                    rc, out, err = self.lab("render", name, "--types", t, "--stage", stage)
                    self.assertEqual(rc, 0, f"{name} {t} {stage}: {err}")
                    self.assertNotRegex(out, r"<!--\s*/?(type|stage)\b", f"{name} {t} {stage}")
        rc, out, _ = self.lab("render", "brief", "--types", "automation", "--stage", "ongoing")
        self.assertIn("## Must not change", out)
        self.assertNotIn("## Stop if", out)

    def test_approve_needs_words_and_the_right_step(self):
        self.assertEqual(self.lab("approve", "shape", "--files", "brief", "--words", "")[0], 1)
        rc, _, err = self.lab("approve", "shape", "--files", "brief", "--words", "ok")
        self.assertEqual(rc, 1)
        self.assertIn("cannot be approved now", err)

    def test_set_refusals(self):
        self.assertEqual(self.lab("set", WI2, "status=approved")[0], 1)
        self.assertEqual(self.lab("set", f"{LAB}/plan.md", "version=2.0")[0], 1)
        self.assertEqual(self.lab("set", WI2, "execution=accepted")[0], 1)
        self.assertEqual(self.lab("set", f"{LAB}/state.md", "types=[pipeline]")[0], 1)
        self.assertEqual(self.lab("set", f"{LAB}/state.md", "types=[automation, digital-product]")[0], 0)

    def test_start_item_blocked_by_unverified_fact_then_starts(self):
        rc, out, _ = self.lab("start-item")
        self.assertEqual(rc, 1)
        self.assertIn("unverified fact A-003", out)
        self.edit(f"{LAB}/assumptions.md", "| WI-002 | high | unverified |", "| WI-002 | high | verified |")
        rc, out, _ = self.lab("start-item")
        self.assertEqual(rc, 0, out)
        self.assertTrue(out.startswith("STARTED WI-002 "))
        rc, out, _ = self.lab("start-item")
        self.assertIn("resumed", out)

    def test_start_item_blocked_by_open_change(self):
        self.edit(f"{LAB}/assumptions.md", "| WI-002 | high | unverified |", "| WI-002 | high | verified |")
        rc, _, err = self.lab("render", "change", "--types", "automation", "--stage", "new",
                              "--out", f"{LAB}/changes/CR-001-split-sending.md")
        self.assertEqual(rc, 0, err)
        self.edit(f"{LAB}/changes/CR-001-split-sending.md", "{{nnn}}", "001")
        self.edit(f"{LAB}/changes/CR-001-split-sending.md", "| File or ID | What happens | Action (edit / supersede / none — why) |\n|---|---|---|\n",
                  "| File or ID | What happens | Action (edit / supersede / none — why) |\n|---|---|---|\n| WI-002 | split | edit |\n")
        rc, out, _ = self.lab("start-item", "WI-002")
        self.assertEqual(rc, 1)
        self.assertIn("open change", out)

    def test_accept_item_rules(self):
        self.edit(f"{LAB}/assumptions.md", "| WI-002 | high | unverified |", "| WI-002 | high | verified |")
        self.assertEqual(self.lab("accept-item", "WI-002", "--decision", "accepted", "--words", "ok")[0], 1)
        self.lab("start-item")
        self.lab("set", WI2, "execution=delivered")
        (self.tmp / LAB / "evidence" / "WI-002-1.md").write_text(
            (self.tmp / LAB / "evidence" / "WI-001-1.md").read_text()
            .replace("WI-001", "WI-002").replace("verdict: accepted", "verdict: rejected"))
        rc, _, err = self.lab("accept-item", "WI-002", "--decision", "accepted", "--words", "ok")
        self.assertEqual(rc, 1)
        self.assertIn("--with-gaps", err)
        rc, out, _ = self.lab("accept-item", "WI-002", "--decision", "accepted", "--words", "ok", "--with-gaps")
        self.assertEqual(rc, 0, out)
        self.assertIn("with noted gaps", out)

    def test_reopen_and_approve_again(self):
        self.assertEqual(self.lab("reopen", "--cr", "CR-001", "--files", "plan", "--words", "ok")[0], 1)  # no CR file
        self.lab("render", "change", "--types", "automation", "--stage", "new", "--out", f"{LAB}/changes/CR-001-x.md")
        self.edit(f"{LAB}/changes/CR-001-x.md", "{{nnn}}", "001")
        rc, out, err = self.lab("reopen", "--cr", "CR-001", "--files", "conventions", "--words", "ok")
        self.assertEqual(rc, 0, err)
        self.assertIn("conventions@2.0", out)
        self.assertEqual(self.lab("reopen", "--cr", "CR-001", "--files", "WI-001", "--words", "ok")[0], 1)  # built work

    def test_approve_refuses_when_the_approval_would_create_errors(self):
        self.lab("render", "change", "--types", "automation", "--stage", "new", "--out", f"{LAB}/changes/CR-001-x.md")
        self.edit(f"{LAB}/changes/CR-001-x.md", "{{nnn}}", "001")
        self.assertEqual(self.lab("reopen", "--cr", "CR-001", "--files", "plan", "--words", "ok")[0], 0)
        self.edit(f"{LAB}/plan.md", "| 2 | WI-002 Send confirmations once | M | 3 | WI-001 | sends to customers |\n", "")
        self.assertNotIn("order", self.codes())  # a draft plan: only a warning
        before = {f: (self.tmp / LAB / f).read_bytes() for f in ("state.md", "plan.md")}
        rc, _, err = self.lab("approve", "change", "--files", "plan", "--words", "ok")
        self.assertEqual(rc, 1)
        self.assertIn("approving would create lab_check [order]", err)
        for f, data in before.items():
            self.assertEqual((self.tmp / LAB / f).read_bytes(), data, f"{f} must be restored")
        self.edit(f"{LAB}/plan.md", "| 1 | WI-001 Read paid orders | S | 1.5 | — | — |\n",
                  "| 1 | WI-001 Read paid orders | S | 1.5 | — | — |\n| 2 | WI-002 Send confirmations once | M | 3 | WI-001 | sends to customers |\n")
        rc, out, err = self.lab("approve", "change", "--files", "plan", "--words", "ok")
        self.assertEqual(rc, 0, out + err)

    def test_approve_moves_the_step(self):
        d = Path(tempfile.mkdtemp())
        try:
            for t in ("state", "assumptions", "challenges", "deferred", "lessons", "brief"):
                self.assertEqual(run(d, "render", t, "--types", "game", "--stage", "new", "--out", f"{LAB}/{t}.md")[0], 0)
            rc, _, err = run(d, "approve", "shape", "--files", "brief", "--words", "ok")
            self.assertEqual(rc, 1)
            self.assertIn("placeholders left", err)
        finally:
            shutil.rmtree(d)

    def test_next_id(self):
        rc, out, _ = self.lab("next-id", "R", "A", "WI", "DONE", "CR", "O")
        self.assertEqual(out.split(), ["R-004", "A-004", "WI-003", "DONE-3", "CR-001", "O-004"])

    def test_impact(self):
        rc, out, _ = self.lab("impact", "R-002", "--json")
        data = json.loads(out)
        self.assertIn("WI-001", data["impacted"])
        self.assertIn("WI-002", data["impacted"])

    def test_release_check_not_ready(self):
        rc, out, _ = self.lab("release-check")
        self.assertEqual(rc, 1)
        self.assertIn("WI-002: execution is todo", out)
        self.assertIn("A-003: outside fact still unverified", out)

    def test_team(self):
        self.assertEqual(self.lab("team")[0], 1)
        staged = self.tmp / LAB / "builders"
        staged.mkdir(parents=True)
        agent = ("---\nname: order-mailer-automation-builder\ndescription: builds items\ntools: Read, Edit, Bash\n---\n"
                 "body\n<!-- keep -->\n<!-- /keep -->\n")
        (staged / "order-mailer-automation-builder.md").write_text(agent)
        (self.tmp / "CLAUDE.md").write_text("<!-- lab:begin -->\nx\n<!-- lab:end -->\n")
        rc, out, _ = self.lab("team")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.lab("check")[0], 0)  # builders/ is not a lab file
        rc, out, _ = self.lab("team", "--installed")
        self.assertIn("not installed", out)
        inst = self.tmp / ".claude" / "agents"
        inst.mkdir(parents=True)
        (inst / "order-mailer-automation-builder.md").write_text(agent)
        self.assertEqual(self.lab("team", "--installed")[0], 0)
        (staged / "order-mailer-designer.md").write_text(
            "---\nname: order-mailer-designer\ndescription: x\ntools: Read\n---\n<!-- keep -->\n<!-- /keep -->\n")
        rc, out, _ = self.lab("team")
        self.assertIn("not one of the types' builder_roles", out)

    def test_plan_budget_scales_with_items(self):
        rc, out, _ = self.lab("render", "plan", "--types", "automation", "--stage", "new")
        self.assertNotIn("budget", out)
        p = self.tmp / LAB / "plan.md"
        lines = p.read_text().splitlines()
        p.write_text("\n".join(lines + ["filler"] * (125 - len(lines))) + "\n")  # body under 100 + 10 x 2 items
        self.assertNotIn("budget", self.codes("warning"))
        p.write_text(p.read_text() + "filler\n" * 10)
        self.assertIn("budget", self.codes("warning"))

    def test_summary_without_lab(self):
        d = Path(tempfile.mkdtemp())
        try:
            rc, out, _ = run(d, "summary")
            self.assertEqual(rc, 0)
            self.assertIn("NO_LAB", out)
        finally:
            shutil.rmtree(d)

    def test_summary_header(self):
        rc, out, _ = self.lab("summary")
        self.assertIn("header: Step 3 of 4 · Build", out)


class PluginStructure(unittest.TestCase):
    """The plugin itself: every skill and agent loads the interaction rules; nothing project-specific."""

    SKILLS = sorted((PLUGIN / "skills").glob("*/SKILL.md"))
    AGENTS = sorted((PLUGIN / "agents").glob("*.md"))

    def test_five_commands_and_five_agents(self):
        self.assertEqual({p.parent.name for p in self.SKILLS}, {"lab", "shape", "plan", "build", "change"})
        self.assertEqual({p.stem for p in self.AGENTS},
                         {"challenger", "solution-architect", "backlog-planner", "acceptance-reviewer", "codebase-analyst"})

    def test_every_skill_and_agent_loads_the_interaction_rules(self):
        for p in self.SKILLS + self.AGENTS:
            self.assertIn("rules/interaction.md", p.read_text(), p)

    def test_agents_referenced_exist(self):
        names = {p.stem for p in self.AGENTS}
        for p in self.SKILLS + [PLUGIN / "rules" / "step-procedure.md"]:
            for ref in re.findall(r"`lab:([a-z-]+)`", p.read_text()):
                if ref not in ("shape", "plan", "build", "change", "lab"):
                    self.assertIn(ref, names, f"{p} invokes unknown agent lab:{ref}")

    def test_no_project_specific_content(self):
        banned = re.compile(r"\b(comfyui|etsy|kdp|shopify|podcast|lora|salesbook|woocommerce|gumroad|printful|"
                            r"redbubble|ebay|amazon|issam)\b", re.I)
        for d in ("skills", "agents", "rules", "profiles", "templates"):
            for p in (PLUGIN / d).rglob("*"):
                if p.is_file():
                    m = banned.search(p.read_text())
                    self.assertIsNone(m, f"{p}: '{m.group(0) if m else ''}'")

    def test_profiles(self):
        steps = json.loads((PLUGIN / "rules" / "steps.json").read_text())
        names = {p.stem for p in (PLUGIN / "profiles").glob("*.md")} - {"stages"}
        self.assertEqual(names, set(steps["types"]))
        for n in names:
            text = (PLUGIN / "profiles" / f"{n}.md").read_text()
            for key in ("name:", "label:", "user_word:", "item_word:", "max_files:", "size_guide:", "builder_roles:"):
                self.assertIn(key, text, f"{n}: {key}")
            for sec in ("## Shape prompts", "## Checklist", "## Plan sections", "## Builder roles", "## Done additions"):
                self.assertIn(sec, text, f"{n}: {sec}")
        stages = (PLUGIN / "profiles" / "stages.md").read_text()
        for s in steps["stages"]:
            self.assertIn(f"## {s} ", stages)

    def test_challenger_universal_list_is_capped_at_12(self):
        text = (PLUGIN / "agents" / "challenger.md").read_text()
        m = re.search(r"<!-- universal-list:.*?-->(.*?)<!-- /universal-list -->", text, re.S)
        self.assertIsNotNone(m, "challenger.md has no marked universal list")
        lines = re.findall(r"(?m)^\s*\d+\.\s+\S", m.group(1))
        self.assertGreater(len(lines), 0)
        self.assertLessEqual(len(lines), 12, "the universal list holds at most 12 lines: replace one instead")
        for line in re.findall(r"(?m)^\s*\d+\.\s+(.*)$", m.group(1)):
            self.assertRegex(line, r"— (legal|money|data loss|irreversible|stop rule|other)$", line)

    def test_no_question_widget(self):
        for p in self.SKILLS:
            text = p.read_text()
            self.assertNotRegex(text, r"(?<!Never use the )`AskUserQuestion`", p)


class StepHeader(unittest.TestCase):
    """rules/interaction.md §1: every message starts with the step header, nothing before it."""

    def test_valid_headers(self):
        for h in ("Step 1 of 4 · Shape · Deciding: what the first version builds",
                  "Step 3 of 4 · Build · Item 2 of 7: Send confirmations once · Deciding: accept it or not",
                  "Step 2 of 4 · Plan · Change: six hours a week · Deciding: whether to approve the change",
                  "Step 3 of 4 · Build · Deciding: nothing — stopped before building, as you asked"):
            self.assertIsNone(headers.header_problem(h + "\n\nbody"), h)

    def test_broken_headers(self):
        cases = {"Done. Sending the message now.\n\nStep 2 of 4 · Plan · Deciding: x": "text before the header",
                 "The plan is approved.\n\nWhat was approved: …": "no header",
                 "Step 2 of 4 · Plan · Approved": "malformed header",
                 "Step 2 of 4 · Shape · Deciding: x": "step 2 is Plan",
                 "": "empty message"}
        for msg, why in cases.items():
            self.assertIn(why, headers.header_problem(msg) or "", msg)

    def test_saved_dry_runs(self):
        fx = REPO / "tests" / "fixtures"
        self.assertEqual(headers.check_log(fx / "comfy-standard-0.2" / "dryrun-log.md"), [])
        # REPORT-2 point 5: the two Plan replies of this run broke the rule; the detector must see both.
        self.assertEqual([n for n, _ in headers.check_log(fx / "pipeline-standard-0.2-r2" / "dryrun-log.md")], [3, 4])

    def test_every_sample_message_in_the_plugin_starts_with_a_header(self):
        files = sorted((PLUGIN / "skills").glob("*/SKILL.md")) + [PLUGIN / "rules" / "interaction.md"]
        seen = 0
        for p in files:
            for block in re.findall(r"```[a-z]*\n(.*?)```", p.read_text(), re.S):
                if block.lstrip().startswith("Step "):
                    seen += 1
                    self.assertIsNone(headers.header_problem(block.replace("<n>", "1").replace("<step name>", "Shape")), f"{p}: {block[:80]}")
        self.assertGreater(seen, 0)


if __name__ == "__main__":
    unittest.main()
