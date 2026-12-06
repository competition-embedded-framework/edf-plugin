# edf-mcp — deterministic checks of the Embedded Design Framework

An MCP server (and a CLI) that reads a team's EDF repository — the folder with `edf.yaml` — and
answers the questions an AI should **not** answer by eyeballing: which requirements have no test,
which IDs are referenced but never defined, whether a phase's artifacts exist, the next free ID,
the validation coverage, the gaps in the hazard log.

It **never approves** anything. Items that need human judgement come back as `manual`; phases are
approved by a person of the team, safety by the safety reviewer named in `edf.yaml`.

## Tools

| Tool | What it returns |
|---|---|
| `project_status` | Current phase, phase statuses, open NCs, provisional DECs, safety module |
| `trace_audit` | Traceability gaps by ID, by the columns each phase must have filled |
| `check_transition` | Deterministic part of a phase's transition criterion + `manual` items |
| `coverage` | Share of requirements (and critical ones) verified; failed and not-tested lists; DVP&R counts |
| `next_id` | Next free REQ/FUN/MOD/INT/DEC/TST/NC/LL/HAZ, or the next derived REQ-nnn.n (IDs are never reused) |
| `create_record` | New DEC/NC/LL/TST file in `records/` from the template, with the next ID (never overwrites) |
| `safety_level` | QM/L1/L2/L3 from S, E, C (safety module table) |
| `safety_audit` | Hazard log gaps, safety requirements without test or hazard, levels below the table |
| `list_templates`, `get_template` | The plugin's artifact templates |
| `list_profiles`, `get_profile` | The competition profiles (open list) |
| `render_report` | Visual status report: one self-contained HTML (`reports/edf-status.html`) with phase timeline, indicators and their evolution (one point per day in `reports/history.json`), the current phase's criterion, the colour-coded traceability matrix, records and safety; `lang` `en` or `pt`; Ctrl+P in a browser saves it as PDF |
| `import_matrix` | Bring a requirement spreadsheet (`.xlsx`/`.csv`, column names in English or Portuguese, `;` or `,`, UTF-8 or Windows encoding) into `trace/traceability.csv`. Preview by default; `apply`, `overwrite`, `renumber` |
| `export_matrix` | The matrix as `reports/traceability.xlsx`, gaps in red, plus a sheet listing the gaps |
| `doctor` | Environment self-check: Python, transport, PyYAML, templates/profiles found, where `edf.yaml` is |

"Critical" = `priority` high/critical in the matrix, or `safety_level` L1–L3.

## How the repository is read

- `edf.yaml` — project state and safety module flag
- `trace/traceability.csv` — one row per requirement (columns as in `templates/trace/`)
- `records/` — DEC, NC, LL, TST files named `<ID>-<slug>.md`
- `phaseN-*/` — phase artifacts (DPR, DAT, interfaces, BOM, DVP&R…), found by name pattern
- `reviews/phaseN-*.md` — phase review records
- `safety/hazard-log.csv` — with the safety module

An ID counts as **defined** where it is the first cell of a table row, in a heading, in a file name
or in the first column of a CSV; anywhere else it is a **reference**. `data/`, `_history/`, `.git/`
and build folders are skipped.

## Install

Needs only **Python ≥ 3.10** — no `pip install`:

- If the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) is installed (1.x or
  2.x, tested with 2.3.0), the server uses it.
- If not, it serves the same tools with a small **built-in stdio transport** (JSON-RPC 2.0:
  `initialize`, `tools/list`, `tools/call`, `ping`); `EDF_MCP_BUILTIN=1` forces it.
- PyYAML is used when installed; otherwise the bundled pure-Python copy in
  `src/edf_mcp/_vendor/yaml` (MIT license) is.

Optional: `pip install "mcp>=1.2,<3" pyyaml` to use the official SDK and the faster PyYAML.

**With the plugin** (Claude Code, Claude desktop/Cowork), the server is registered by the plugin's
`.mcp.json` (it runs `python -m edf_mcp.server` with the plugin's `mcp-server/src` on
`PYTHONPATH`). Connect **edf** in the plugin's *Connectors* tab where the app asks for it.

**Any other MCP client** (Claude Desktop, Cursor, VS Code, ChatGPT connectors that take stdio…):

```json
{
  "mcpServers": {
    "edf": {
      "command": "python",
      "args": ["-m", "edf_mcp.server"],
      "env": { "PYTHONPATH": "/path/to/edf-plugin/mcp-server/src",
               "EDF_PLUGIN_ROOT": "/path/to/edf-plugin" }
    }
  }
}
```

or `pip install ./mcp-server` and use the `edf-mcp` command.

## CLI and CI

The same checks without any AI:

```bash
PYTHONPATH=mcp-server/src python -m edf_mcp.cli gate --root path/to/team-repo
python -m edf_mcp.cli audit | coverage | safety | status | next-id REQ [--parent REQ-012]
python -m edf_mcp.cli report --lang pt          # writes reports/edf-status.html (+ history point)
python -m edf_mcp.cli import reqs.xlsx [--apply] # spreadsheet -> matrix (preview unless --apply)
python -m edf_mcp.cli export --lang pt          # writes reports/traceability.xlsx
python -m edf_mcp.cli doctor                    # what runs, what is missing
python -m edf_mcp.cli ci --lang pt [--strict]   # Markdown summary for CI + report + xlsx
```

`audit`, `gate` and `safety` exit with code 1 when they find problems. For GitHub, the ready
workflow is [`templates/ci/edf-check.yml`](../templates/ci/edf-check.yml): copy it to the team's
`.github/workflows/`. It runs `ci`, writes the summary to the run page and attaches the report and
the Excel copy; it fails the job only with `--strict`. The report and summary are translated with
`lang` (`src/edf_mcp/i18n.py`; a test checks that every criterion has a translation).

## Tests

```bash
cd mcp-server && python -m unittest discover -s tests -v
```

`test_core.py` needs nothing beyond Python. `test_server_builtin.py` starts the server with a bare
Python (`python -S`: no site-packages, so no `mcp` and no installed PyYAML) and talks raw JSON-RPC
to it. `test_server_stdio.py` uses the official MCP client; it is skipped when `mcp` is not
installed (run it with `EDF_MCP_BUILTIN=1` to check the built-in transport against that client).

`tests/sample_project/` is a small project with planted gaps; it doubles as an example of the
repository layout.
