"""Tests of the deterministic core against tests/sample_project, which has planted gaps.

Run without extra dependencies (only PyYAML):  python -m unittest discover -s tests   (from mcp-server/)
"""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from edf_mcp import core, report  # noqa: E402

SAMPLE = HERE / "sample_project"
TEMPLATES = HERE.parents[1] / "templates"


def checks(result):
    return {f["check"]: f["ids"] for f in result["findings"]}


class TraceAudit(unittest.TestCase):
    def setUp(self):
        self.r = core.trace_audit(SAMPLE)
        self.c = checks(self.r)

    def test_current_phase_from_edf_yaml(self):
        self.assertEqual(self.r["phase_considered"], 3)

    def test_planted_gaps_found(self):
        self.assertEqual(self.c["missing_origin"], ["REQ-003"])
        self.assertEqual(self.c["missing_allocation"], ["REQ-002"])
        self.assertEqual(self.c["missing_design_item"], ["REQ-003.1"])
        self.assertEqual(self.c["derived_without_parent"], ["REQ-005.1"])
        self.assertEqual(self.c["unknown_method"], ["REQ-005.1"])
        self.assertEqual(self.c["orphan_tests"], ["TST-002"])
        self.assertEqual(self.c["references_to_undefined_ids"], ["DEC-007", "REQ-009", "REQ-099"])

    def test_phase6_checks_not_applied_in_phase3(self):
        self.assertNotIn("missing_verification", self.c)
        self.assertNotIn("critical_not_passed", self.c)

    def test_phase6_checks_when_asked(self):
        c = checks(core.trace_audit(SAMPLE, up_to_phase=6))
        self.assertIn("REQ-001", c["critical_not_passed"])
        self.assertIn("REQ-004", c["critical_not_passed"])  # safety L2 counts as critical
        self.assertIn("REQ-002", c["missing_verification"])

    def test_derived_with_parent_is_fine(self):
        self.assertNotIn("REQ-003.1", self.c.get("derived_without_parent", []))


class Transition(unittest.TestCase):
    def test_phase3_gate(self):
        r = core.check_transition(SAMPLE, 3)
        by = {i["criterion"]: i for i in r["items"]}
        self.assertEqual(by["BOM per module"]["result"], "ok")
        self.assertEqual(by["Bring-up log per module"]["result"], "missing")
        self.assertEqual(by["Every BOM item traces to a REQ or INT"]["detail"], "U2")
        self.assertEqual(by["Safety module: audit clean"]["result"], "fail")
        self.assertFalse(r["deterministic_items_pass"])
        self.assertTrue(any(i["result"] == "manual" for i in r["items"]))

    def test_phase2_gate_interfaces_and_review(self):
        r = core.check_transition(SAMPLE, 2)
        by = {i["criterion"]: i for i in r["items"]}
        self.assertEqual(by["Every interface has origin, destination and owner"]["detail"], "INT-02")
        self.assertEqual(by["Phase review record"]["result"], "ok")
        self.assertEqual(by["Data dictionary exists"]["result"], "ok")

    def test_never_approves(self):
        r = core.check_transition(SAMPLE, 1)
        self.assertIn("Only the reviewer can approve", r["note"])


class Ids(unittest.TestCase):
    def test_next_id_never_reuses_referenced(self):
        # REQ-099 is only referenced (hazard log) but still counts as taken
        self.assertEqual(core.next_id(SAMPLE, "REQ")["id"], "REQ-100")

    def test_next_derived(self):
        self.assertEqual(core.next_id(SAMPLE, "REQ", "REQ-003")["id"], "REQ-003.2")
        self.assertEqual(core.next_id(SAMPLE, "REQ", "REQ-001")["id"], "REQ-001.1")

    def test_width_by_prefix(self):
        self.assertEqual(core.next_id(SAMPLE, "INT")["id"], "INT-03")
        self.assertEqual(core.next_id(SAMPLE, "DEC")["id"], "DEC-008")  # DEC-007 is referenced
        self.assertEqual(core.next_id(SAMPLE, "LL")["id"], "LL-001")

    def test_bad_prefix(self):
        with self.assertRaises(ValueError):
            core.next_id(SAMPLE, "XYZ")


class Safety(unittest.TestCase):
    def test_level_table(self):
        L = core.safety_level
        self.assertEqual(L(3, 3, 3), "L3")
        self.assertEqual(L(3, 2, 2), "L2")
        self.assertEqual(L(3, 1, 1), "L1")
        self.assertEqual(L(2, 3, 3), "L2")
        self.assertEqual(L(2, 2, 2), "L1")
        self.assertEqual(L(2, 1, 1), "QM")
        self.assertEqual(L(1, 3, 3), "QM")
        self.assertEqual(L(1, 1, 1, rule_item=True), "L2")
        with self.assertRaises(ValueError):
            L(4, 1, 1)

    def test_audit(self):
        c = checks(core.safety_audit(SAMPLE))
        self.assertEqual(c["level_below_table"], ["HAZ-001 (recorded L2, table gives L3)"])
        self.assertEqual(c["hazard_without_safety_goal"], ["HAZ-003"])
        self.assertEqual(c["hazard_without_tests"], ["HAZ-001", "HAZ-003"])
        self.assertEqual(c["safety_req_method_not_test"], ["REQ-004"])
        self.assertEqual(c["hazard_points_to_unknown_req"], ["REQ-099"])
        self.assertNotIn("HAZ-002", str(c))  # QM hazards need nothing more

    def test_disabled(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "p"
            shutil.copytree(SAMPLE, root)
            y = (root / "edf.yaml").read_text(encoding="utf-8").replace("enabled: true", "enabled: false")
            (root / "edf.yaml").write_text(y, encoding="utf-8")
            self.assertFalse(core.safety_audit(root)["enabled"])
            items = [i["criterion"] for i in core.check_transition(root, 3)["items"]]
            self.assertFalse(any("Safety" in i for i in items))


class StatusCoverageRecords(unittest.TestCase):
    def test_status(self):
        s = core.project_status(SAMPLE)
        self.assertEqual(s["current_phase"], 3)
        self.assertEqual(s["open_ncs_from_files"], ["NC-001"])

    def test_coverage(self):
        c = core.coverage(SAMPLE)
        self.assertEqual(c["requirements"], 6)
        self.assertEqual(c["critical"], 2)
        self.assertEqual(c["verified"], 0)

    def test_create_record(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "p"
            shutil.copytree(SAMPLE, root)
            r = core.create_record(root, "dec", "Choose CAN at 500 kbit/s", TEMPLATES)
            self.assertEqual(r["id"], "DEC-008")
            text = (root / r["path"]).read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# DEC-008 — Choose CAN at 500 kbit/s"))
            r2 = core.create_record(root, "DEC", "Second one", TEMPLATES)
            self.assertEqual(r2["id"], "DEC-009")

    def test_no_edf_yaml(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                core.load_project(d)


class PendingDecs(unittest.TestCase):
    def test_proposed_dec_is_listed_and_gated(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "p"
            shutil.copytree(SAMPLE, root)
            (root / "records" / "DEC-003-fuse.md").write_text(
                "# DEC-003 — eFuse on 5 V channels\n\n| Field | Content |\n|---|---|\n"
                "| Status | proposed |\n"
                "| Proposed by / approved by / date | assistant (delegated by Ana) / pending / 2026-12-06 |\n",
                encoding="utf-8")
            self.assertEqual(core.project_status(root)["pending_decs_from_files"], ["DEC-003"])
            gate = core.check_transition(root, 3)
            item = [i for i in gate["items"] if i["criterion"].startswith("Proposed or provisional DECs")][0]
            self.assertEqual(item["result"], "manual")
            self.assertIn("DEC-003", item["detail"])
            self.assertEqual(core.project_status(SAMPLE)["pending_decs_from_files"], [])


class Report(unittest.TestCase):
    def test_report_written_with_state_and_gaps(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "p"
            shutil.copytree(SAMPLE, root)
            r = report.render_report(root, lang="pt")
            html = (root / r["path"]).read_text(encoding="utf-8")
            self.assertEqual(r["path"], "reports/edf-status.html")
            self.assertEqual(r["current_phase"], 3)
            self.assertIn("Matriz de rastreabilidade", html)
            self.assertIn("REQ-003.1", html)
            self.assertIn('<td class="gap">', html)          # gaps highlighted
            self.assertIn("NC-001", html)
            self.assertIn("@media print", html)             # Ctrl+P → PDF
            self.assertNotIn("<script", html)               # static, self-contained
            self.assertNotIn("http", html.split("<style>")[1].split("</style>")[0])

    def test_escaping_and_out_of_scope_phase(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "p"
            shutil.copytree(SAMPLE, root)
            cfg = (root / "edf.yaml").read_text(encoding="utf-8")
            cfg = cfg.replace('name: "Sample telemetry"', 'name: "<b>x</b> & y"')
            cfg = cfg.replace("4-software-hmi:      {status: not-started}", "4-software-hmi:      {status: out-of-scope}")
            (root / "edf.yaml").write_text(cfg, encoding="utf-8")
            html = (root / report.render_report(root, out="r.html")["path"]).read_text(encoding="utf-8")
            self.assertIn("&lt;b&gt;x&lt;/b&gt; &amp; y", html)
            self.assertIn('class="ph out"', html)
            self.assertIn("out of scope", html)


if __name__ == "__main__":
    unittest.main()
