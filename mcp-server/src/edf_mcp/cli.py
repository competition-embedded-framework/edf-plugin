"""Command-line access to the same checks, for teams without an MCP client and for CI.

    python -m edf_mcp.cli status      [--root DIR]
    python -m edf_mcp.cli audit       [--root DIR] [--phase N]
    python -m edf_mcp.cli gate        [--root DIR] [--phase N]
    python -m edf_mcp.cli coverage    [--root DIR]
    python -m edf_mcp.cli safety      [--root DIR]
    python -m edf_mcp.cli next-id REQ [--parent REQ-012] [--root DIR]
    python -m edf_mcp.cli report      [--root DIR] [--lang pt] [--out FILE]

Exit code 1 when `audit`, `gate` or `safety` find problems, so it can fail a CI job.
"""

from __future__ import annotations

import argparse
import json
import sys

from . import core, report


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="edf-check", description="EDF deterministic checks")
    ap.add_argument("command", choices=["status", "audit", "gate", "coverage", "safety", "next-id", "report"])
    ap.add_argument("prefix", nargs="?")
    ap.add_argument("--root", default=".")
    ap.add_argument("--phase", type=int)
    ap.add_argument("--parent")
    ap.add_argument("--json", action="store_true", help="raw JSON output")
    ap.add_argument("--lang", default="en", help="report language: en or pt")
    ap.add_argument("--out", help="report file (default reports/edf-status.html)")
    a = ap.parse_args(argv)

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
        out, bad = report.render_report(a.root, a.out, a.lang), False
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
