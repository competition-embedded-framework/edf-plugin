"""MCP server of the Embedded Design Framework.

Thin wrapper: every tool calls a function of `core`, which holds all the logic and has no MCP
dependency. Runs over stdio:  python -m edf_mcp.server   (or the `edf-mcp` script).

The plugin's templates and profiles are located through EDF_PLUGIN_ROOT, falling back to the
repository this file lives in (mcp-server/src/edf_mcp → ../../..).
"""

from __future__ import annotations

import os
from pathlib import Path

try:  # mcp >= 2: FastMCP was renamed MCPServer
    from mcp.server.mcpserver import MCPServer as FastMCP
    from mcp.server.mcpserver.exceptions import ToolError
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP
    from mcp.server.fastmcp.exceptions import ToolError

from . import core, report

PLUGIN_ROOT = Path(os.environ.get("EDF_PLUGIN_ROOT") or Path(__file__).resolve().parents[3])
TEMPLATES = PLUGIN_ROOT / "templates"
PROFILES = PLUGIN_ROOT / "profiles"

mcp = FastMCP(
    "edf",
    instructions=(
        "Deterministic checks of the Embedded Design Framework over a team's repository (the folder "
        "with edf.yaml). Use them instead of counting by hand. They find gaps; they never approve a "
        "phase or declare anything safe — that is the human reviewer's decision. 'manual' items in "
        "check_transition need human judgement."
    ),
)


def _root(project_root: str) -> str:
    return project_root or os.getcwd()


@mcp.tool()
def project_status(project_root: str = "") -> dict:
    """State of an EDF project: current phase, phase statuses, open NCs, provisional DECs, safety module."""
    return core.project_status(_root(project_root))


@mcp.tool()
def trace_audit(project_root: str = "", up_to_phase: int = 0) -> dict:
    """Traceability gaps by ID: missing origin/method/allocation/design item/test/status, duplicates,
    derived requirements without parent, references to undefined IDs, orphan tests, critical
    requirements not passed. up_to_phase=0 uses the project's current phase."""
    return core.trace_audit(_root(project_root), up_to_phase or None)


@mcp.tool()
def check_transition(project_root: str = "", phase: int = 0) -> dict:
    """Deterministic part of a phase's transition criterion (files, columns, traceability, safety),
    with judgement items marked 'manual'. phase=0 uses the current phase. Does not approve anything."""
    return core.check_transition(_root(project_root), phase or None)


@mcp.tool()
def coverage(project_root: str = "") -> dict:
    """Validation coverage indicators: share of requirements verified and of critical requirements
    verified, failed and not-tested lists, DVP&R execution counts."""
    return core.coverage(_root(project_root))


@mcp.tool()
def next_id(prefix: str, parent: str = "", project_root: str = "") -> dict:
    """Next free ID for REQ, FUN, MOD, INT, DEC, TST, NC, LL or HAZ (IDs are never reused).
    With parent (e.g. REQ-012) returns the next derived ID (REQ-012.1)."""
    return core.next_id(_root(project_root), prefix, parent or None)


@mcp.tool()
def create_record(kind: str, title: str, project_root: str = "") -> dict:
    """Create a DEC, NC, LL or TST record in records/ from the plugin template, with the next free
    ID. Never overwrites. Fill the fields afterwards with the team."""
    return core.create_record(_root(project_root), kind, title, TEMPLATES)


@mcp.tool()
def safety_level(severity: int, exposure: int, controllability: int, rule_item: bool = False) -> dict:
    """Safety module: level (QM, L1-L3) from S, E, C in 1..3; a rulebook safety item is at least L2.
    Inspired by ISO 26262 but not ASIL; the team owns the S/E/C judgements."""
    return {"level": core.safety_level(severity, exposure, controllability, rule_item)}


@mcp.tool()
def safety_audit(project_root: str = "") -> dict:
    """Safety module: hazard log gaps (rating, goal, safe state, requirements, tests), safety
    requirements without test or hazard, levels below the table, missing safety reviewer."""
    return core.safety_audit(_root(project_root))


@mcp.tool()
def render_report(project_root: str = "", lang: str = "en", out: str = "") -> dict:
    """Visual status report: writes one self-contained HTML file (default reports/edf-status.html)
    with the phase timeline, coverage indicators, the current phase's transition criterion, the
    colour-coded traceability matrix, records and safety summary. lang: 'en' or 'pt'. Built by code
    from the repository files; Ctrl+P in a browser saves it as PDF. Never approves anything."""
    return report.render_report(_root(project_root), out or None, lang)


@mcp.tool()
def list_templates() -> list[str]:
    """Artifact templates shipped with the plugin (paths relative to templates/)."""
    return sorted(p.relative_to(TEMPLATES).as_posix() for p in TEMPLATES.rglob("*") if p.is_file())


@mcp.tool()
def get_template(path: str) -> str:
    """Content of one template, e.g. 'phase1/DPR.md' or 'records/DEC.md'."""
    p = (TEMPLATES / path).resolve()
    if TEMPLATES.resolve() not in p.parents or not p.is_file():
        raise ToolError(f"No template {path}. Use list_templates.")
    return p.read_text(encoding="utf-8")


@mcp.tool()
def list_profiles() -> list[str]:
    """Competition profiles shipped with the plugin. Open list: any category can get one (skill edf-profile)."""
    return sorted(p.stem for p in PROFILES.glob("*.yaml"))


@mcp.tool()
def get_profile(profile_id: str) -> str:
    """Content of a profile (YAML), e.g. 'baja-sae', 'rocketry', or '_template' for a new category."""
    p = (PROFILES / f"{profile_id}.yaml").resolve()
    if PROFILES.resolve() not in p.parents or not p.is_file():
        raise ToolError(f"No profile {profile_id}. Use list_profiles.")
    return p.read_text(encoding="utf-8")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
