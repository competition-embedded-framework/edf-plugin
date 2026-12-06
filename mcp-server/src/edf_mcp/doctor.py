"""Self-check of the environment: what runs, what is missing, where the project is.

Meant to be pasted whole into a chat or an issue when the plugin "does not work": one output
answers the questions that otherwise take several rounds (which Python, is the MCP SDK there,
did the bundled PyYAML load, where are the templates, is there an edf.yaml here).

    python -m edf_mcp.cli doctor [--root DIR]        (no MCP needed)
"""

from __future__ import annotations

import os
import platform
import sys
from pathlib import Path

from . import __version__


def _sdk() -> dict:
    try:
        import mcp  # noqa: F401
    except ImportError:
        return {"installed": False, "note": "not installed: the built-in server is used (that is fine)"}
    try:
        from importlib.metadata import version
        v = version("mcp")
    except Exception:  # noqa: BLE001
        v = "?"
    return {"installed": True, "version": v}


def _yaml() -> dict:
    from . import core
    mod = core.yaml
    bundled = "_vendor" in (getattr(mod, "__name__", "") or "")
    return {"source": "bundled copy" if bundled else "installed package",
            "version": getattr(mod, "__version__", "?")}


def _find_projects(root: Path) -> list[str]:
    """edf.yaml in root, its parents, or one/two levels below (a common mistake is opening the wrong folder)."""
    hits = []
    for p in [root, *root.parents]:
        if (p / "edf.yaml").is_file():
            hits.append(str(p))
            break
    if not hits:
        for pattern in ("*/edf.yaml", "*/*/edf.yaml"):
            hits += [str(x.parent) for x in sorted(root.glob(pattern))[:10]]
    return hits


def doctor(root: str | Path = "", plugin_root: str | Path | None = None) -> dict:
    root = Path(root or os.getcwd()).resolve()
    plugin = Path(plugin_root or os.environ.get("EDF_PLUGIN_ROOT") or Path(__file__).resolve().parents[3])
    problems, hints = [], []

    out = {
        "edf_mcp_version": __version__,
        "python": {"version": platform.python_version(), "executable": sys.executable,
                   "ok": sys.version_info >= (3, 10)},
        "platform": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "transport": ("built-in (forced by EDF_MCP_BUILTIN=1)" if os.environ.get("EDF_MCP_BUILTIN") == "1"
                      else "official MCP SDK" if _sdk()["installed"] else "built-in (no pip needed)"),
        "mcp_sdk": _sdk(),
    }
    if not out["python"]["ok"]:
        problems.append("Python 3.10 or newer is needed.")

    try:
        out["yaml"] = _yaml()
    except Exception as e:  # noqa: BLE001
        out["yaml"] = {"error": str(e)}
        problems.append("PyYAML could not be loaded (neither installed nor the bundled copy).")

    templates, profiles = plugin / "templates", plugin / "profiles"
    out["plugin"] = {
        "root": str(plugin),
        "templates": sum(1 for p in templates.rglob("*") if p.is_file()) if templates.is_dir() else 0,
        "profiles": sorted(p.stem for p in profiles.glob("*.yaml")) if profiles.is_dir() else [],
    }
    if not out["plugin"]["templates"]:
        problems.append(f"No templates under {templates}. Set EDF_PLUGIN_ROOT to the plugin folder.")

    out["working_folder"] = str(root)
    project = None
    if (root / "edf.yaml").is_file():
        project = root
    else:
        found = _find_projects(root)
        out["edf_yaml_found_in"] = found
        if found:
            hints.append("edf.yaml is not in this folder but in: " + ", ".join(found)
                         + ". Open that folder, or pass project_root / --root.")
        else:
            hints.append("No edf.yaml here: this is not an EDF project yet (the edf-start skill sets one up).")
    if project:
        from . import core
        try:
            proj = core.load_project(project)
            out["project"] = {
                "root": str(project),
                "name": (proj.config.get("project") or {}).get("name"),
                "current_phase": core.current_phase(proj),
                "matrix": proj.matrix_path.relative_to(project).as_posix() if proj.matrix_path else None,
                "requirements": len(proj.matrix),
                "text_files_scanned": len(proj.files),
                "safety_module": proj.safety_enabled,
            }
            if not proj.matrix_path:
                hints.append("No trace/traceability.csv yet: the audit and the report will be mostly empty.")
        except Exception as e:  # noqa: BLE001
            out["project"] = {"root": str(project), "error": str(e)}
            problems.append(f"edf.yaml could not be read: {e}")

    out["problems"] = problems
    out["hints"] = hints
    out["ok"] = not problems
    out["fallback"] = ("If the MCP tools do not show up in the chat, the same checks run from a terminal: "
                       f"PYTHONPATH={plugin / 'mcp-server' / 'src'} python -m edf_mcp.cli report --root <project>")
    return out
