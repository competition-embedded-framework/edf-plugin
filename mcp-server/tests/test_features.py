"""Tests of the v0.7 features: translations, doctor, history, spreadsheet import/export, CI summary."""

import ast
import contextlib
import csv
import io
import inspect
import json
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from edf_mcp import cli, core, doctor, i18n, report, sheets  # noqa: E402

SAMPLE = HERE / "sample_project"
PLUGIN = HERE.parents[1]


def copy_sample(d):
    root = Path(d) / "p"
    shutil.copytree(SAMPLE, root)
    return root


def criteria_in_core():
    """Every literal criterion passed to _item/need/trace or listed in a 'for m in (...)' tuple."""
    fn = next(n for n in ast.parse(inspect.getsource(core)).body
              if isinstance(n, ast.FunctionDef) and n.name == "check_transition")
    out = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") in ("_item", "need", "trace"):
            if node.args and isinstance(node.args[0], ast.Constant):
                out.add(node.args[0].value)
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple):
            out |= {e.value for e in node.iter.elts if isinstance(e, ast.Constant)}
    return out


class Translations(unittest.TestCase):
    def test_every_criterion_has_portuguese(self):
        found = criteria_in_core()
        self.assertGreater(len(found), 60)
        self.assertEqual(sorted(found - set(i18n.CRITERIA_PT)), [])

    def test_every_finding_has_portuguese(self):
        checks = set(i18n.FINDINGS["en"])
        self.assertEqual(checks, set(i18n.FINDINGS["pt"]))
        src = inspect.getsource(core)
        for c in ("missing_origin", "orphan_tests", "level_below_table", "safety_req_without_hazard"):
            self.assertIn(f'"{c}"', src)

    def test_report_in_portuguese_has_no_english_criteria(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            html = (root / report.render_report(root, lang="pt")["path"]).read_text(encoding="utf-8")
            self.assertIn("BOM por módulo", html)
            self.assertIn("Sem origem", html)
            self.assertNotIn("Bring-up log per module", html)
            self.assertNotIn("nothing in", html)

    def test_details(self):
        self.assertEqual(i18n.detail("nothing in phase3/", "pt"), "nada em phase3/")
        self.assertEqual(i18n.detail("missing_design_item: REQ-003.1", "pt"), "Sem item de projeto: REQ-003.1")
        self.assertEqual(i18n.detail("HAZ-001 (recorded none, table gives L3)", "pt"),
                         "HAZ-001 (registrado nenhum, tabela indica L3)")
        self.assertEqual(i18n.detail("nothing in phase3/", "en"), "nothing in phase3/")


class Doctor(unittest.TestCase):
    def test_in_project(self):
        r = doctor.doctor(SAMPLE, PLUGIN)
        self.assertTrue(r["ok"], r["problems"])
        self.assertEqual(r["project"]["current_phase"], 3)
        self.assertIn("rocketry", r["plugin"]["profiles"])
        self.assertGreater(r["plugin"]["templates"], 20)

    def test_wrong_folder_points_to_project(self):
        with tempfile.TemporaryDirectory() as d:
            copy_sample(d)
            r = doctor.doctor(d, PLUGIN)
            self.assertNotIn("project", r)
            self.assertTrue(r["edf_yaml_found_in"][0].endswith("p"))
            self.assertTrue(any("not in this folder" in h for h in r["hints"]))

    def test_bad_plugin_root(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(doctor.doctor(SAMPLE, d)["ok"])


class History(unittest.TestCase):
    def test_one_point_per_day_and_chart(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            hist = root / "reports" / "history.json"
            hist.parent.mkdir()
            hist.write_text(json.dumps([
                {"date": "2026-10-01", "phase": 2, "requirements": 4, "verified_pct": 0.0,
                 "critical_verified_pct": 0.0, "gaps": 9, "open_ncs": 0, "gate_open": 4},
                {"date": "2026-11-01", "phase": 3, "requirements": 6, "verified_pct": 33.3,
                 "critical_verified_pct": 50.0, "gaps": 7, "open_ncs": 1, "gate_open": 5},
                {"date": "not a date"}, "junk"]), encoding="utf-8")
            r1 = report.render_report(root, lang="pt")
            r2 = report.render_report(root, lang="pt")          # same day: replaced, not appended
            self.assertEqual(r1["history_points"], 3)
            self.assertEqual(r2["history_points"], 3)
            html = (root / r2["path"]).read_text(encoding="utf-8")
            self.assertIn("<polyline", html)
            self.assertIn("Evolução", html)
            self.assertIn("2026-10-01", html)

    def test_first_report_explains_history(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            html = (root / report.render_report(root)["path"]).read_text(encoding="utf-8")
            self.assertNotIn("<polyline", html)
            self.assertIn("History starts with this report", html)
            self.assertTrue((root / "reports" / "history.json").exists())

    def test_no_history_option(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            report.render_report(root, history=False)
            self.assertFalse((root / "reports" / "history.json").exists())


class Sheets(unittest.TestCase):
    def write_csv(self, path, rows, delim=";", enc="cp1252"):
        with open(path, "w", encoding=enc, newline="") as f:
            csv.writer(f, delimiter=delim).writerows(rows)

    def test_import_portuguese_excel_csv_preview_then_apply(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            src = root / "requisitos.csv"
            self.write_csv(src, [
                ["Código", "Descrição", "Origem", "Método", "Módulo", "Situação", "Responsável"],
                ["REQ-020", "Medir a velocidade da roda", "Regulamento B8", "Ensaio", "MOD-01", "", "Ana"],
                ["REQ-021", "Registrar temperatura do CVT", "Equipe", "análise / ensaio", "MOD-02", "", "Bia"],
                ["REQ-001", "Já existe", "x", "test", "", "", ""],
                ["R-7", "ID fora do padrão", "", "", "", "", ""],
                ["", "", "", "", "", "", ""],
            ])
            before = (root / "trace" / "traceability.csv").read_text(encoding="utf-8")
            prev = sheets.import_matrix(root, "requisitos.csv")
            self.assertFalse(prev["applied"])
            self.assertEqual((root / "trace" / "traceability.csv").read_text(encoding="utf-8"), before)
            self.assertEqual(prev["column_mapping"]["Código"], "req_id")
            self.assertEqual(prev["column_mapping"]["Método"], "planned_method")
            self.assertEqual(prev["unmapped_columns"], ["Responsável"])
            self.assertEqual(prev["new_requirements"], 2)
            self.assertEqual(prev["skipped_existing"], ["REQ-001"])
            self.assertEqual(prev["invalid_ids"], ["R-7"])
            self.assertEqual(prev["preview"][1]["planned_method"], "analysis, test")

            done = sheets.import_matrix(root, "requisitos.csv", apply=True)
            self.assertTrue(done["applied"])
            proj = core.load_project(root)
            ids = [r["req_id"] for r in proj.matrix]
            self.assertEqual(ids[-2:], ["REQ-020", "REQ-021"])
            self.assertEqual(len(ids), 8)
            row = {r["req_id"]: r for r in proj.matrix}["REQ-020"]
            self.assertEqual(row["planned_method"], "test")
            self.assertEqual(row["origin"], "Regulamento B8")
            audit = {f["check"]: f["ids"] for f in core.trace_audit(root)["findings"]}
            self.assertNotIn("REQ-020", audit.get("missing_origin", []))

    def test_renumber_and_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            src = root / "reqs.csv"
            self.write_csv(src, [["id", "title", "notes"], ["R-7", "Odd ID", ""], ["REQ-001", "", "updated note"]],
                           delim=",", enc="utf-8")
            r = sheets.import_matrix(root, src, apply=True, renumber=True, overwrite=True)
            self.assertEqual(r["renumbered"], ["R-7 → REQ-100"])
            self.assertEqual(r["updated_requirements"], ["REQ-001"])
            m = {x["req_id"]: x for x in core.load_project(root).matrix}
            self.assertIn("imported as R-7", m["REQ-100"]["notes"])
            self.assertEqual(m["REQ-001"]["notes"], "updated note")
            self.assertTrue(m["REQ-001"]["title"])                 # empty cell did not erase the title

    def test_no_id_column(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            self.write_csv(root / "x.csv", [["Foo", "Bar"], ["1", "2"]], delim=",", enc="utf-8")
            with self.assertRaises(ValueError):
                sheets.import_matrix(root, "x.csv")

    def test_export_xlsx_and_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            r = sheets.export_matrix(root, lang="pt")
            path = root / r["path"]
            self.assertEqual(r["path"], "reports/traceability.xlsx")
            self.assertGreater(r["cells_with_gaps"], 0)
            with zipfile.ZipFile(path) as z:
                self.assertIn("xl/worksheets/sheet2.xml", z.namelist())
            rows, names = sheets.read_xlsx(path)
            self.assertEqual(names, ["Matriz", "Lacunas"])
            self.assertEqual(rows[0][0], "req_id")
            self.assertIn("REQ-003.1", [x[0] for x in rows])
            gaps, _ = sheets.read_xlsx(path, "Lacunas")
            self.assertIn("Sem origem", [x[0] for x in gaps])
            again = sheets.import_matrix(root, path)
            self.assertEqual(again["new_requirements"], 0)
            self.assertEqual(len(again["skipped_existing"]), 6)


class CiSummary(unittest.TestCase):
    def test_markdown_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            root = copy_sample(d)
            summary = Path(d) / "summary.md"
            with mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["ci", "--root", str(root), "--lang", "pt"]), 0)
                self.assertEqual(cli.main(["ci", "--root", str(root), "--strict"]), 1)
            md = summary.read_text(encoding="utf-8")
            self.assertIn("Fase atual:** 3", md)
            self.assertIn("BOM por módulo", md)
            self.assertIn("Sem origem", md)
            self.assertTrue((root / "reports" / "edf-status.html").exists())
            self.assertTrue((root / "reports" / "traceability.xlsx").exists())
            self.assertFalse((root / "reports" / "history.json").exists())   # CI does not write history

    def test_workflow_template_parses(self):
        from edf_mcp.core import yaml
        wf = yaml.safe_load((PLUGIN / "templates" / "ci" / "edf-check.yml").read_text(encoding="utf-8"))
        run = [s for s in wf["jobs"]["edf"]["steps"] if s.get("name") == "Run the checks"][0]["run"]
        self.assertIn("edf_mcp.cli ci", run)


if __name__ == "__main__":
    unittest.main()
