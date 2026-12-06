"""End-to-end test of the built-in stdio server with a bare Python.

`python -S` skips site-packages, so neither `mcp` nor PyYAML is importable: this is the situation
of a fresh machine or sandbox. The server must still answer the MCP handshake and run the tools
(using the bundled PyYAML).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
PLUGIN = HERE.parents[1]
SAMPLE = HERE / "sample_project"

EXPECTED_TOOLS = {"project_status", "trace_audit", "check_transition", "coverage", "next_id",
                  "create_record", "safety_level", "safety_audit", "render_report", "import_matrix", "export_matrix", "doctor", "list_templates",
                  "get_template", "list_profiles", "get_profile"}


def converse(messages, cwd):
    env = dict(os.environ, PYTHONPATH=str(SRC), EDF_PLUGIN_ROOT=str(PLUGIN), PYTHONIOENCODING="utf-8")
    env.pop("EDF_MCP_BUILTIN", None)
    proc = subprocess.run([sys.executable, "-S", "-m", "edf_mcp.server"], cwd=str(cwd), env=env,
                          input="".join(json.dumps(m) + "\n" for m in messages),
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    replies = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    return {r["id"]: r for r in replies}, proc.stderr


class BuiltinServer(unittest.TestCase):
    def test_bare_python_handshake_and_tools(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "p"
            shutil.copytree(SAMPLE, root)
            msgs = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                 "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                            "clientInfo": {"name": "test", "version": "0"}}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                 "params": {"name": "next_id", "arguments": {"prefix": "REQ", "parent": "REQ-003"}}},
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                 "params": {"name": "render_report", "arguments": {"lang": "pt"}}},
                {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                 "params": {"name": "get_template", "arguments": {"path": "../README.md"}}},
                {"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                 "params": {"name": "list_profiles", "arguments": {}}},
                {"jsonrpc": "2.0", "id": 7, "method": "nope"},
            ]
            r, err = converse(msgs, root)
            self.assertEqual(r[1]["result"]["serverInfo"]["name"], "edf", err)
            self.assertEqual(r[1]["result"]["protocolVersion"], "2025-06-18")
            self.assertEqual({t["name"] for t in r[2]["result"]["tools"]}, EXPECTED_TOOLS)
            schema = {t["name"]: t["inputSchema"] for t in r[2]["result"]["tools"]}["next_id"]
            self.assertEqual(schema["required"], ["prefix"])
            self.assertEqual(r[3]["result"]["structuredContent"]["id"], "REQ-003.2")
            self.assertFalse(r[4]["result"]["isError"])
            self.assertTrue((root / "reports" / "edf-status.html").exists())
            self.assertTrue(r[5]["result"]["isError"])            # no path traversal
            self.assertIn("rocketry", r[6]["result"]["structuredContent"]["result"])
            self.assertEqual(r[7]["error"]["code"], -32601)
            self.assertEqual(len(r), 7)                           # no reply to the notification


if __name__ == "__main__":
    unittest.main()
