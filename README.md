# EDF plugin — the Embedded Design Framework for AI assistants

**English** · [Português](README.pt-BR.md)

Skills, artifact templates and competition profiles that let an AI assistant (Claude or any tool
that reads Agent Skills) guide a student team through the
[Embedded Design Framework](https://github.com/competition-embedded-framework/embedded-design-framework)
for the low-voltage electronics of student competition teams — **Baja SAE, Formula SAE / Formula
Student, drones, rockets, robots or any other category**.

> **Status:** v0.7.2, draft. Built from Chapter 5 of the thesis (Poli-USP, 2026). The framework
> documents will be final once the thesis is approved.

**New here?** Install it (below, or with the
[step-by-step guide with screenshots](https://competition-embedded-framework.github.io/install/)),
then read the [team usage guide](docs/USAGE.md).

## What it does

The assistant becomes a facilitator of the process — not a replacement for the team's judgement:

- runs each of the **seven phases** step by step (prerequisites → architecture → hardware and
  firmware → software and HMI → power → validation → documentation);
- writes the artifacts **as files in the team's repository** (DPR, DAT, BOM, DVP&R, DEC, NC, LL…),
  because the next team inherits files, not a chat;
- prepares **phase reviews** and **traceability audits** (requirements without test, orphan
  tests, reused IDs), leaving the decision to a human reviewer;
- adapts to the category through **profiles** — open by design: if your category is not there,
  the `edf-profile` skill builds one with you;
- shows the project **visually**: a progress line and diagrams in the chat, and a status report
  (HTML, printable to PDF) with phases, indicators, their evolution over time and the
  traceability matrix with every gap highlighted;
- works with the tools teams already use: imports a requirement spreadsheet (Excel, Google
  Sheets, CSV) and exports the matrix to Excel; a ready **GitHub Actions** workflow checks the
  traceability on every push;
- adds an optional **safety module** (hazard analysis, safety levels, fault-injection tests) for
  safety-critical systems;
- runs in Claude (Code, Cowork, claude.ai), in OpenAI's Codex and ChatGPT, and on free plans
  through a Project kit; the checks also run from the command line, with nothing to install
  beyond Python.

It is deliberately strict about sources: no invented rule items, standard clauses or measured
values. Estimates are marked preliminary with a revision condition.

Version history: [Releases](https://github.com/competition-embedded-framework/edf-plugin/releases).

## Contents

| Path | What |
|---|---|
| `skills/edf-start` | Entry point: set up or resume a project, overall rules ([framework base](skills/edf-start/references/framework-base.md)) |
| `skills/edf-phase1-prerequisites` … `edf-phase7-documentation` | One skill per phase, with methods and checklists |
| `skills/edf-phase-review` | Transition criterion review and traceability audit |
| `skills/edf-profile` | Create or adapt a profile for any category |
| `skills/edf-safety` | Optional safety module for safety-critical systems |
| `templates/` | Project skeleton, a [GitHub Actions workflow](templates/ci/edf-check.yml) for automatic checks on every push, phase documents, records (DEC, NC, LL, TST), review record, traceability matrix, safety (hazard log, FMEA, safety summary) |
| `mcp-server/` | [MCP server and CLI](mcp-server/README.md) with deterministic checks: traceability audit, transition criterion, next free ID, coverage, safety audit, a **visual status report** with its evolution over time (HTML, printable to PDF), spreadsheet import/export (Excel, Google Sheets) and a self-check (`doctor`) |
| `profiles/` | Examples: [Baja SAE](profiles/baja-sae.yaml), [Formula SAE](profiles/formula-sae.yaml), [drones](profiles/drone-uav.yaml), [rocketry](profiles/rocketry.yaml), and the [template](profiles/_template.yaml) for anything else |
| `.claude-plugin/`, `.codex-plugin/`, `.agents/plugins/` | Manifests and marketplaces for Claude and for OpenAI (Codex, ChatGPT), over the same files |
| `scripts/build_skill_zips.py` | Builds one standalone ZIP per skill for upload (claude.ai, ChatGPT) |
| `project-kit/`, `scripts/build_project_kit.py` | Project kit: instructions + knowledge files for chats without skills (free plans) |

## Install

Pick the line for the assistant your team uses. The **skills** work everywhere; the **`edf` MCP
server** (deterministic checks: traceability audit, transition criteria, next free ID, coverage)
runs only where the assistant can start a program on your computer. Without it the skills still
work and the checks are done by hand.

| Assistant | Skills | MCP checks | How |
|---|---|---|---|
| Claude Code | yes | yes | marketplace (below) |
| Claude desktop app (Cowork) | yes | yes¹ | marketplace (below) |
| claude.ai in the browser or phone | yes | no | upload the skill ZIPs |
| OpenAI Codex | yes | yes¹ | marketplace (below) |
| ChatGPT desktop app | yes | yes¹ | Plugins directory |
| ChatGPT in the browser | yes | no² | skill ZIPs |
| Free plans (Claude, ChatGPT) or any chat that takes files | as knowledge files | no | [Project kit](project-kit/README.md) |

¹ Needs only Python ≥ 3.10 on the machine where the app runs its tools — nothing to `pip install`
(the server falls back to a built-in MCP transport and a bundled PyYAML). In the plugin, connect
**edf** in the *Connectors* tab. Where the tools still do not show up, the skills run the same
checks through the plugin's CLI.
² ChatGPT in the browser only connects to MCP servers hosted on the internet.

**Claude Code**

```
/plugin marketplace add competition-embedded-framework/edf-plugin
/plugin install edf@competition-embedded-framework
```

**Claude desktop app** — *Customize → Plugins → Add marketplace*, enter
`competition-embedded-framework/edf-plugin`, then install **edf**. On Team/Enterprise plans an owner
can add it for everyone (*Organization settings → Plugins & skills → Marketplaces*).

**Codex**

```
codex plugin marketplace add competition-embedded-framework/edf-plugin
```

then install **edf** from `/plugins`. The **ChatGPT desktop app** lists the same marketplace in its
Plugins directory. The repository carries both manifests (`.claude-plugin/` for Claude,
`.codex-plugin/` + `.agents/plugins/marketplace.json` for OpenAI) over the same skills and templates.

**claude.ai or ChatGPT in the browser** — download the ZIPs from the
[latest release](https://github.com/competition-embedded-framework/edf-plugin/releases/latest), one
per skill, and upload each one (claude.ai: *Customize → Skills → + → Upload a skill*; needs a paid
plan with code execution on). Each ZIP carries its own copy of the templates and profiles under
`assets/`. Start with `edf-start`; build them yourself with `python scripts/build_skill_zips.py`.

**Free plan or any other chat** — the [Project kit](project-kit/README.md): instructions to paste
plus four knowledge files (framework, phases, safety and profiles, templates), in
`edf-project-kit.zip` on the same release. Build it with `python scripts/build_project_kit.py`.

**MCP server set up by hand** (any client that runs local MCP servers) — see
[mcp-server/README.md](mcp-server/README.md). For Codex, in `~/.codex/config.toml`:

```toml
[mcp_servers.edf]
command = "python"
args = ["-m", "edf_mcp.server"]
env = { PYTHONPATH = "C:/path/to/edf-plugin/mcp-server/src", EDF_PLUGIN_ROOT = "C:/path/to/edf-plugin" }
```

Then, in your team's repository: *"Let's start the electronics project with EDF"*.

## Scope

**Base framework:** low-voltage electronics — instrumentation, data acquisition and logging,
telemetry, driver and crew interfaces, and their power distribution.

**Optional safety module** (`skills/edf-safety`): brings safety-critical low-voltage systems into
scope — flight controllers and failsafes, rocket arming and recovery deployment, ignition, e-stops,
shutdown circuits. It adds hazard analysis, integrity levels L1–L3, safe states, independence,
stricter verification and a **safety reviewer** (recommended: someone who is not an author) to the
same seven phases.
It is inspired by ISO 26262 / IEC 61508 but is not compliance with them, was not evaluated in the
thesis, and the category's rulebook always prevails. The AI organises the analysis; **a person signs
off safety**.

High-voltage traction is outside in every case.

## Reference application

The framework was applied end to end to the CAN data acquisition and telemetry system of the Poli
Baja team: [baja-can-telemetry](https://github.com/competition-embedded-framework/baja-can-telemetry).

## Authors and license

Calebe Mignella Gutirrez ([CalebeMG](https://github.com/CalebeMG)) and Rodrigo Massao Tibana
([massaotibana](https://github.com/massaotibana)). Advisor: Prof. Dr. Renato Machado Monaro.

[Non-commercial licenses](LICENSE): content under CC BY-NC-SA 4.0 and code under PolyForm
Noncommercial 1.0.0. Use and adapt for your team, credit the authors; commercial use requires their
permission. Bundled third-party code:
PyYAML (MIT), see [mcp-server/src/edf_mcp/_vendor](mcp-server/src/edf_mcp/_vendor/README.md).
