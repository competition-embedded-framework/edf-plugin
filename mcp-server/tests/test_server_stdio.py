"""End-to-end test: start the MCP server over stdio and talk to it as a client would.

Skipped when the `mcp` package is not installed (the core tests do not need it).
"""

import asyncio
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
PLUGIN = HERE.parents[1]
SAMPLE = HERE / "sample_project"

try:
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client
    HAVE_MCP = True
except ImportError:
    HAVE_MCP = False

EXPECTED_TOOLS = {"project_status", "trace_audit", "check_transition", "coverage", "next_id",
                  "create_record", "safety_level", "safety_audit", "list_templates", "get_template",
                  "list_profiles", "get_profile", "render_report", "import_matrix", "export_matrix",
                  "doctor"}


def payload(result):
    """Tool result → Python value (structured content when present, else the JSON text)."""
    sc = getattr(result, "structuredContent", None) or getattr(result, "structured_content", None)
    if sc is not None:
        return sc.get("result", sc) if isinstance(sc, dict) and set(sc) == {"result"} else sc
    texts = [c.text for c in result.content if getattr(c, "type", "") == "text"]
    if len(texts) == 1:
        try:
            return json.loads(texts[0])
        except ValueError:
            return texts[0]
    return [json.loads(t) if t[:1] in "[{\"" else t for t in texts]


async def session_run(fn, cwd):
    env = dict(os.environ, PYTHONPATH=str(SRC), EDF_PLUGIN_ROOT=str(PLUGIN))
    params = StdioServerParameters(command=sys.executable, args=["-m", "edf_mcp.server"], env=env, cwd=str(cwd))
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            return await fn(s)


@unittest.skipUnless(HAVE_MCP, "mcp package not installed")
class ServerOverStdio(unittest.TestCase):
    def test_tools_and_calls(self):
        async def go(s):
            tools = {t.name for t in (await s.list_tools()).tools}
            audit = payload(await s.call_tool("trace_audit", {"project_root": str(SAMPLE)}))
            gate = payload(await s.call_tool("check_transition", {"project_root": str(SAMPLE), "phase": 3}))
            level = payload(await s.call_tool("safety_level", {"severity": 3, "exposure": 3, "controllability": 3}))
            nid = payload(await s.call_tool("next_id", {"prefix": "REQ", "parent": "REQ-003",
                                                         "project_root": str(SAMPLE)}))
            profiles = payload(await s.call_tool("list_profiles", {}))
            tpl = payload(await s.call_tool("get_template", {"path": "records/DEC.md"}))
            bad = await s.call_tool("get_template", {"path": "../README.md"})
            return tools, audit, gate, level, nid, profiles, tpl, bad

        tools, audit, gate, level, nid, profiles, tpl, bad = asyncio.run(session_run(go, SAMPLE))
        self.assertEqual(tools, EXPECTED_TOOLS)
        self.assertIn("missing_origin", {f["check"] for f in audit["findings"]})
        self.assertFalse(gate["deterministic_items_pass"])
        self.assertEqual(level["level"], "L3")
        self.assertEqual(nid["id"], "REQ-003.2")
        self.assertIn("rocketry", profiles)
        self.assertIn("DEC-nnn", tpl)
        # no path traversal out of templates/ (field is isError in mcp 1.x, is_error in 2.x)
        self.assertTrue(getattr(bad, "is_error", None) or getattr(bad, "isError", None))

    def test_default_root_is_cwd_and_create_record(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "p"
            shutil.copytree(SAMPLE, root)

            async def go(s):
                st = payload(await s.call_tool("project_status", {}))
                rec = payload(await s.call_tool("create_record", {"kind": "LL", "title": "Lock the SD card"}))
                return st, rec

            st, rec = asyncio.run(session_run(go, root))
            self.assertEqual(st["current_phase"], 3)
            self.assertEqual(rec["id"], "LL-001")
            self.assertTrue((root / rec["path"]).exists())


if __name__ == "__main__":
    unittest.main()
