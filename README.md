# EDF plugin — the Embedded Design Framework for AI assistants

**English** · [Português](README.pt-BR.md)

Skills, artifact templates and competition profiles that let an AI assistant (Claude or any tool
that reads Agent Skills) guide a student team through the
[Embedded Design Framework](https://github.com/competition-embedded-framework/embedded-design-framework)
for the low-voltage electronics of competition vehicles — **Baja SAE, Formula SAE / Formula
Student, drones, rockets, robots or any other category**.

> **Status:** v0.1, draft. Built from Chapter 5 of the thesis (Poli-USP, 2026). The framework
> documents will be final once the thesis is approved.

## What it does

The assistant becomes a facilitator of the process — not a replacement for the team's judgement:

- runs each of the **seven phases** step by step (prerequisites → architecture → hardware and
  firmware → software and HMI → power → validation → documentation);
- writes the artifacts **as files in the team's repository** (DPR, DAT, BOM, DVP&R, DEC, NC, LL…),
  because the next team inherits files, not a chat;
- prepares **phase reviews** and **traceability audits** (requirements without test, orphan
  tests, reused IDs), leaving the decision to a human reviewer;
- adapts to the category through **profiles** — open by design: if your category is not there,
  the `edf-profile` skill builds one with you.

It is deliberately strict about sources: no invented rule items, standard clauses or measured
values. Estimates are marked preliminary with a revision condition.

## Contents

| Path | What |
|---|---|
| `skills/edf-start` | Entry point: set up or resume a project, overall rules ([framework base](skills/edf-start/references/framework-base.md)) |
| `skills/edf-phase1-prerequisites` … `edf-phase7-documentation` | One skill per phase, with methods and checklists |
| `skills/edf-phase-review` | Transition criterion review and traceability audit |
| `skills/edf-profile` | Create or adapt a profile for any category |
| `skills/edf-safety` | Optional safety module for safety-critical systems |
| `templates/` | Project skeleton, phase documents, records (DEC, NC, LL, TST), review record, traceability matrix, safety (hazard log, FMEA, safety summary) |
| `mcp-server/` | [MCP server and CLI](mcp-server/README.md) with deterministic checks: traceability audit, transition criterion, next free ID, coverage, safety audit |
| `profiles/` | Examples: [Baja SAE](profiles/baja-sae.yaml), [Formula SAE](profiles/formula-sae.yaml), [drones](profiles/drone-uav.yaml), [rocketry](profiles/rocketry.yaml), and the [template](profiles/_template.yaml) for anything else |

## Install

**Claude Code**

```
/plugin marketplace add competition-embedded-framework/edf-plugin
/plugin install edf@competition-embedded-framework
```

Then, in your team's repository: *"Let's start the electronics project with EDF"*.

The plugin also registers the **`edf` MCP server** (deterministic checks). It needs Python ≥ 3.10
and `pip install "mcp>=1.2,<3" pyyaml`; without them the skills still work and the checks are done by
hand. Details and setup for other MCP clients: [mcp-server/README.md](mcp-server/README.md).

**Claude apps (claude.ai, desktop)** — zip each folder under `skills/` and upload it in
Settings → Capabilities → Skills. Keep `templates/` and `profiles/` in your project files or
repository.

**Other assistants** — the skills follow the open Agent Skills format (`SKILL.md` with a name and
description), which several coding assistants read. Where that is not supported, give the assistant
`skills/edf-start/references/framework-base.md` and the phase `SKILL.md` you are working on as
context.

## Scope

**Base framework:** low-voltage electronics — instrumentation, data acquisition and logging,
telemetry, driver and crew interfaces, and their power distribution.

**Optional safety module** (`skills/edf-safety`): brings safety-critical low-voltage systems into
scope — flight controllers and failsafes, rocket arming and recovery deployment, ignition, e-stops,
shutdown circuits. It adds hazard analysis, integrity levels L1–L3, safe states, independence,
stricter verification and a **mandatory independent safety reviewer** to the same seven phases.
It is inspired by ISO 26262 / IEC 61508 but is not compliance with them, was not evaluated in the
thesis, and the category's rulebook always prevails. The AI organises the analysis; **a person signs
off safety**.

High-voltage traction is outside in every case.

## Roadmap

1. ~~Skills, templates, profiles~~ (v0.1) and ~~safety module~~ (v0.2)
2. ~~**MCP server** with deterministic checks~~ (v0.3) — also usable as a CLI in CI
3. **Optional knowledge search** over the team's own material (rulebooks, datasheets, past cycles)
   as an MCP tool
4. Validation with a team of another category

## Reference application

The framework was applied end to end to the CAN data acquisition and telemetry system of the Poli
Baja team: [baja-can-telemetry](https://github.com/competition-embedded-framework/baja-can-telemetry).

## Authors and license

Calebe Mignella Gutirrez ([CalebeMG](https://github.com/CalebeMG)) and Rodrigo Massao Tibana
([massaotibana](https://github.com/massaotibana)). Advisor: Prof. Dr. Renato Machado Monaro.

[CC BY 4.0](LICENSE) — use and adapt for your team; credit the authors.
