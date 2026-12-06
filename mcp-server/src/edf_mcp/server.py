"""MCP server of the Embedded Design Framework.

Thin wrapper: every tool calls a function of `core` or `report`, which hold all the logic and have
no MCP dependency. Runs over stdio:  python -m edf_mcp.server   (or the `edf-mcp` script).

Two transports, same tools:
- with the `mcp` package installed (1.x or 2.x), the official SDK serves them;
- with a bare Python (no `pip install` at all), a small built-in stdio server speaks the same
  protocol (JSON-RPC 2.0, one message per line: initialize, tools/list, tools/call, ping).
  Set EDF_MCP_BUILTIN=1 to force it.

The plugin's templates and profiles are located through EDF_PLUGIN_ROOT, falling back to the
repository this file lives in (mcp-server/src/edf_mcp → ../../..).
"""

from __future__ import annotations

import inspect
import json
import os
import sys
import typing
import zipfile
from pathlib import Path

from . import __version__, core, doctor as _doctor, report, sheets

PLUGIN_ROOT = Path(os.environ.get("EDF_PLUGIN_ROOT") or Path(__file__).resolve().parents[3])
TEMPLATES = PLUGIN_ROOT / "templates"
PROFILES = PLUGIN_ROOT / "profiles"

INSTRUCTIONS = (
    "Deterministic checks of the Embedded Design Framework over a team's repository (the folder "
    "with edf.yaml). Use them instead of counting by hand. They find gaps; they never approve a "
    "phase or declare anything safe — that is the human reviewer's decision. 'manual' items in "
    "check_transition need human judgement."
)


class EdfToolError(Exception):
    """An expected tool failure (bad argument), reported to the client as a tool error."""


def _root(project_root: str) -> str:
    return project_root or os.getcwd()


# --------------------------------------------------------------------------------------------
# Tools (plain functions; registered below with whichever transport is available)
# --------------------------------------------------------------------------------------------

def project_status(project_root: str = "") -> dict:
    """State of an EDF project: current phase, phase statuses, open NCs, provisional and proposed DECs, safety module."""
    return core.project_status(_root(project_root))


def trace_audit(project_root: str = "", up_to_phase: int = 0) -> dict:
    """Traceability gaps by ID: missing origin/method/allocation/design item/test/status, duplicates,
    derived requirements without parent, references to undefined IDs, orphan tests, critical
    requirements not passed. up_to_phase=0 uses the project's current phase."""
    return core.trace_audit(_root(project_root), up_to_phase or None)


def check_transition(project_root: str = "", phase: int = 0) -> dict:
    """Deterministic part of a phase's transition criterion (files, columns, traceability, safety),
    with judgement items marked 'manual'. phase=0 uses the current phase. Does not approve anything."""
    return core.check_transition(_root(project_root), phase or None)


def coverage(project_root: str = "") -> dict:
    """Validation coverage indicators: share of requirements verified and of critical requirements
    verified, failed and not-tested lists, DVP&R execution counts."""
    return core.coverage(_root(project_root))


def next_id(prefix: str, parent: str = "", project_root: str = "") -> dict:
    """Next free ID for REQ, FUN, MOD, INT, DEC, TST, NC, LL or HAZ (IDs are never reused).
    With parent (e.g. REQ-012) returns the next derived ID (REQ-012.1)."""
    return core.next_id(_root(project_root), prefix, parent or None)


def create_record(kind: str, title: str, project_root: str = "") -> dict:
    """Create a DEC, NC, LL or TST record in records/ from the plugin template, with the next free
    ID. Never overwrites. Fill the fields afterwards with the team."""
    return core.create_record(_root(project_root), kind, title, TEMPLATES)


def safety_level(severity: int, exposure: int, controllability: int, rule_item: bool = False) -> dict:
    """Safety module: level (QM, L1-L3) from S, E, C in 1..3; a rulebook safety item is at least L2.
    Inspired by ISO 26262 but not ASIL; the team owns the S/E/C judgements."""
    return {"level": core.safety_level(severity, exposure, controllability, rule_item)}


def safety_audit(project_root: str = "") -> dict:
    """Safety module: hazard log gaps (rating, goal, safe state, requirements, tests), safety
    requirements without test or hazard, levels below the table, missing safety reviewer."""
    return core.safety_audit(_root(project_root))


def render_report(project_root: str = "", lang: str = "en", out: str = "") -> dict:
    """Visual status report: writes one self-contained HTML file (default reports/edf-status.html)
    with the phase timeline, coverage indicators, their evolution over time (one point per day kept
    in reports/history.json), the current phase's transition criterion, the colour-coded
    traceability matrix, records and safety summary. lang: 'en' or 'pt'. Built by code from the
    repository files; Ctrl+P in a browser saves it as PDF. Never approves anything."""
    return report.render_report(_root(project_root), out or None, lang)


def doctor(project_root: str = "") -> dict:
    """Environment self-check: Python, MCP transport, bundled PyYAML, plugin templates and profiles,
    where edf.yaml is. Use it first when something does not work, and show its result to the user."""
    return _doctor.doctor(_root(project_root), PLUGIN_ROOT)


def import_matrix(source: str, project_root: str = "", sheet: str = "", apply: bool = False,
                  overwrite: bool = False, renumber: bool = False) -> dict:
    """Bring a team's requirement spreadsheet (.xlsx or .csv, column names in English or Portuguese)
    into trace/traceability.csv. Default is a PREVIEW (column mapping, new/existing/invalid rows):
    show it to the team and call again with apply=True only after they agree. Never changes an
    existing requirement unless overwrite=True; renumber=True gives REQ IDs to rows with other IDs."""
    return sheets.import_matrix(_root(project_root), source, sheet, apply, overwrite, renumber)


def export_matrix(project_root: str = "", lang: str = "en", out: str = "") -> dict:
    """Write the traceability matrix as an Excel file (default reports/traceability.xlsx) with the
    audit's gaps in red and a second sheet listing them. A copy for sharing; the CSV stays the source."""
    return sheets.export_matrix(_root(project_root), out or None, lang)


def list_templates() -> list:
    """Artifact templates shipped with the plugin (paths relative to templates/)."""
    return sorted(p.relative_to(TEMPLATES).as_posix() for p in TEMPLATES.rglob("*") if p.is_file())


def get_template(path: str) -> str:
    """Content of one template, e.g. 'phase1/DPR.md' or 'records/DEC.md'."""
    p = (TEMPLATES / path).resolve()
    if TEMPLATES.resolve() not in p.parents or not p.is_file():
        raise EdfToolError(f"No template {path}. Use list_templates.")
    return p.read_text(encoding="utf-8")


def list_profiles() -> list:
    """Competition profiles shipped with the plugin. Open list: any category can get one (skill edf-profile)."""
    return sorted(p.stem for p in PROFILES.glob("*.yaml"))


def get_profile(profile_id: str) -> str:
    """Content of a profile (YAML), e.g. 'baja-sae', 'rocketry', or '_template' for a new category."""
    p = (PROFILES / f"{profile_id}.yaml").resolve()
    if PROFILES.resolve() not in p.parents or not p.is_file():
        raise EdfToolError(f"No profile {profile_id}. Use list_profiles.")
    return p.read_text(encoding="utf-8")


TOOLS = [project_status, trace_audit, check_transition, coverage, next_id, create_record,
         safety_level, safety_audit, render_report, import_matrix, export_matrix, doctor,
         list_templates, get_template, list_profiles, get_profile]


# --------------------------------------------------------------------------------------------
# Transport 1: the official SDK
# --------------------------------------------------------------------------------------------

def _sdk_server():
    try:  # mcp >= 2: FastMCP was renamed MCPServer
        from mcp.server.mcpserver import MCPServer as FastMCP
        from mcp.server.mcpserver.exceptions import ToolError
    except ImportError:  # mcp 1.x
        from mcp.server.fastmcp import FastMCP
        from mcp.server.fastmcp.exceptions import ToolError

    server = FastMCP("edf", instructions=INSTRUCTIONS)

    def make(f):
        def wrapper(*a, **k):
            try:
                return f(*a, **k)
            except EdfToolError as e:
                raise ToolError(str(e)) from None
        wrapper.__name__, wrapper.__doc__ = f.__name__, f.__doc__
        wrapper.__signature__ = inspect.signature(f)
        wrapper.__annotations__ = typing.get_type_hints(f)
        return wrapper

    for fn in TOOLS:
        server.tool()(make(fn))
    return server


# --------------------------------------------------------------------------------------------
# Transport 2: built-in stdio server (no dependencies)
# --------------------------------------------------------------------------------------------

_JSON_TYPES = {str: "string", int: "integer", bool: "boolean", float: "number"}
PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")


def _schema(fn) -> dict:
    hints = typing.get_type_hints(fn)
    props, required = {}, []
    for name, p in inspect.signature(fn).parameters.items():
        props[name] = {"type": _JSON_TYPES.get(hints.get(name), "string")}
        if p.default is inspect.Parameter.empty:
            required.append(name)
        else:
            props[name]["default"] = p.default
    return {"type": "object", "properties": props, "required": required}


def tool_descriptors() -> list:
    return [{"name": f.__name__, "description": inspect.cleandoc(f.__doc__ or ""), "inputSchema": _schema(f)}
            for f in TOOLS]


def call_tool(name: str, arguments: dict) -> dict:
    """Run one tool and wrap the result as an MCP CallToolResult."""
    fn = {f.__name__: f for f in TOOLS}.get(name)
    if fn is None:
        return {"content": [{"type": "text", "text": f"Unknown tool {name}"}], "isError": True}
    try:
        value = fn(**(arguments or {}))
    except (EdfToolError, OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile) as e:
        return {"content": [{"type": "text", "text": str(e)}], "isError": True}
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)
    result = {"content": [{"type": "text", "text": text}], "isError": False}
    if not isinstance(value, str):
        result["structuredContent"] = value if isinstance(value, dict) else {"result": value}
    return result


def handle(msg: dict):
    """One JSON-RPC message in, the response out (None for notifications)."""
    method, mid, params = msg.get("method"), msg.get("id"), msg.get("params") or {}
    if "id" not in msg:  # notification (e.g. notifications/initialized): no reply
        return None
    if method == "initialize":
        asked = params.get("protocolVersion")
        result = {"protocolVersion": asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                  "capabilities": {"tools": {"listChanged": False}},
                  "serverInfo": {"name": "edf", "version": __version__},
                  "instructions": INSTRUCTIONS}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": tool_descriptors()}
    elif method == "tools/call":
        result = call_tool(params.get("name", ""), params.get("arguments") or {})
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def run_builtin(stdin=None, stdout=None) -> None:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            if isinstance(msg, list):
                reply = [r for r in (handle(m) for m in msg) if r is not None] or None
            else:
                reply = handle(msg)
        if reply:
            stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            stdout.flush()


def main() -> None:
    server = None
    if os.environ.get("EDF_MCP_BUILTIN") != "1":
        try:
            server = _sdk_server()
        except ImportError:
            server = None
    if server is not None:
        server.run()
        return
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    run_builtin()


if __name__ == "__main__":
    main()
