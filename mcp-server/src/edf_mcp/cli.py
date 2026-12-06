"""Command-line access to the same checks, for teams without an MCP client and for CI.

    python -m edf_mcp.cli status      [--root DIR]
    python -m edf_mcp.cli audit       [--root DIR] [--phase N]
    python -m edf_mcp.cli gate        [--root DIR] [--phase N]
    python -m edf_mcp.cli coverage    [--root DIR]
    python -m edf_mcp.cli safety      [--root DIR]
    python -m edf_mcp.cli next-id REQ [--parent REQ-012] [--root DIR]
    python -m edf_mcp.cli report      [--root DIR] [--lang pt] [--out FILE] [--no-history]
    python -m edf_mcp.cli doctor      [--root DIR]
    python -m edf_mcp.cli import FILE [--sheet NAME] [--apply] [--overwrite] [--renumber] [--root DIR]
    python -m edf_mcp.cli export      [--root DIR] [--lang pt] [--out FILE]
    python -m edf_mcp.cli ci          [--root DIR] [--lang pt] [--strict]

Exit code 1 when `audit`, `gate` or `safety` find problems, so it can fail a CI job.
`ci` prints a Markdown summary (also written to $GITHUB_STEP_SUMMARY when set), writes the HTML
report and the Excel copy under reports/, and fails only with --strict.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from . import core, i18n, report, sheets
from .doctor import doctor


def ci_summary(root: str, lang: str = "en") -> tuple[str, bool]:
    """Markdown summary for a CI job, and whether audit or safety found gaps."""
    pt = lang.lower().startswith("pt")
    st = core.project_status(root)
    cur = st["current_phase"]
    cov = core.coverage(root)
    audit = core.trace_audit(root)
    gate = core.check_transition(root, cur)
    proj = core.load_project(root)
    safety = core.safety_audit(root) if proj.safety_enabled else None
    names = report.LABELS["pt" if pt else "en"]["names"]
    name = (st.get("project") or {}).get("name") or ""
    pct = lambda v: "—" if v is None else f"{v}%"                       # noqa: E731
    icon = {"ok": "✅", "missing": "❌", "fail": "❌", "manual": "👤", "info": "ℹ️"}
    out = [f"## EDF — {name}".rstrip(" —"), "",
           (f"**Fase atual:** {cur} — {names[cur]}" if pt else f"**Current phase:** {cur} — {names[cur]}"), "",
           "| " + " | ".join(["Requisitos", "Verificados", "Críticos verificados", "NCs abertas"] if pt
                             else ["Requirements", "Verified", "Critical verified", "Open NCs"]) + " |",
           "|---|---|---|---|",
           f"| {cov['requirements']} | {pct(cov['verified_pct'])} | {pct(cov['critical_verified_pct'])} | "
           f"{len(st['open_ncs_from_files'])} |", ""]
    if "error" in audit:
        out += [f"⚠️ {audit['error']}", ""]
    out += [f"### {'Lacunas de rastreabilidade' if pt else 'Traceability gaps'}", ""]
    if audit.get("findings"):
        for f in audit["findings"]:
            title, why = i18n.finding(f["check"], f["why"], lang)
            out.append(f"- **{title}** ({f['count']}): {', '.join(map(str, f['ids'][:20]))}"
                       + (" …" if f["count"] > 20 else "") + f"  \n  _{why}_")
    else:
        out.append("Nenhuma lacuna encontrada." if pt else "No gaps found.")
    out += ["", f"### {'Critério de transição — fase' if pt else 'Transition criterion — phase'} {cur}", ""]
    for it in gate["items"]:
        d = i18n.detail(it["detail"], lang)
        out.append(f"- {icon[it['result']]} {i18n.tr(it['criterion'], lang)}" + (f" — `{d}`" if d else ""))
    if safety:
        out += ["", f"### {'Módulo de segurança' if pt else 'Safety module'}", ""]
        if safety["findings"]:
            for f in safety["findings"]:
                title, _ = i18n.finding(f["check"], f["why"], lang)
                out.append(f"- **{title}** ({f['count']})" + (f": {', '.join(map(str, f['ids']))}" if f["ids"] else ""))
        else:
            out.append("Nenhuma lacuna." if pt else "No gaps.")
    out += ["", ("_👤 = decisão humana. Esta verificação aponta lacunas; aprovar a fase é decisão do revisor._" if pt
                 else "_👤 = people decide. This check points out gaps; approving the phase is the reviewer's call._")]
    bad = bool(audit.get("findings")) or bool(safety and safety["findings"])
    return "\n".join(out) + "\n", bad


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="edf-check", description="EDF deterministic checks")
    ap.add_argument("command", choices=["status", "audit", "gate", "coverage", "safety", "next-id", "report",
                                        "doctor", "import", "export", "ci"])
    ap.add_argument("prefix", nargs="?", help="next-id: the prefix (REQ...); import: the spreadsheet file")
    ap.add_argument("--root", default=".")
    ap.add_argument("--phase", type=int)
    ap.add_argument("--parent")
    ap.add_argument("--json", action="store_true", help="raw JSON output")
    ap.add_argument("--lang", default="en", help="report language: en or pt")
    ap.add_argument("--out", help="output file (report / export)")
    ap.add_argument("--no-history", action="store_true", help="report: do not update reports/history.json")
    ap.add_argument("--sheet", default="", help="import: sheet name (default: the first)")
    ap.add_argument("--apply", action="store_true", help="import: write the matrix (default: preview only)")
    ap.add_argument("--overwrite", action="store_true", help="import: update requirements already in the matrix")
    ap.add_argument("--renumber", action="store_true", help="import: give REQ IDs to rows with other IDs")
    ap.add_argument("--strict", action="store_true", help="ci: exit 1 when the audit or safety audit finds gaps")
    a = ap.parse_args(argv)

    if a.command == "ci":
        md, bad = ci_summary(a.root, a.lang)
        report.render_report(a.root, None, a.lang, history=False)
        if core.load_project(a.root).matrix_path:
            sheets.export_matrix(a.root, None, a.lang)
        print(md)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
                fh.write(md)
        return 1 if (bad and a.strict) else 0

    if a.command == "status":
        out, bad = core.project_status(a.root), False
    elif a.command == "audit":
        out = core.trace_audit(a.root, a.phase)
        bad = not out.get("clean", False)
    elif a.command == "gate":
        out = core.check_transition(a.root, a.phase)
        bad = not out["deterministic_items_pass"]
    elif a.command == "coverage":
        out, bad = core.coverage(a.root), False
    elif a.command == "safety":
        out = core.safety_audit(a.root)
        bad = out.get("enabled", False) and not out.get("clean", False)
    elif a.command == "report":
        out, bad = report.render_report(a.root, a.out, a.lang, history=not a.no_history), False
    elif a.command == "doctor":
        out = doctor(a.root)
        bad = not out["ok"]
    elif a.command == "import":
        if not a.prefix:
            ap.error("import needs the spreadsheet file, e.g. import requisitos.xlsx")
        out, bad = sheets.import_matrix(a.root, a.prefix, a.sheet, a.apply, a.overwrite, a.renumber), False
    elif a.command == "export":
        out, bad = sheets.export_matrix(a.root, a.out, a.lang), False
    else:
        if not a.prefix:
            ap.error("next-id needs a prefix, e.g. REQ")
        out, bad = core.next_id(a.root, a.prefix, a.parent), False

    if a.json or a.command not in ("audit", "gate", "safety"):
        print(json.dumps(out, indent=2, ensure_ascii=False))
    elif a.command == "gate":
        print(f"Phase {out['phase']} — {out['phase_name']}")
        for i in out["items"]:
            mark = {"ok": "[ok]  ", "missing": "[MISS]", "fail": "[FAIL]", "manual": "[ -- ]", "info": "[info]"}[i["result"]]
            print(f"  {mark} {i['criterion']}" + (f"  — {i['detail']}" if i["detail"] else ""))
        print(f"  {out['counts']}  ({out['note']})")
    else:
        if "error" in out:
            print(out["error"])
        for f in out.get("findings", []):
            print(f"[{f['check']}] {f['count']}: {', '.join(map(str, f['ids']))}\n    {f['why']}")
        if out.get("clean"):
            print("No findings.")
        if out.get("note"):
            print(out["note"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
