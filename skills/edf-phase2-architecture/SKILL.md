---
name: edf-phase2-architecture
description: Phase 2 of the Embedded Design Framework — turn the approved DPR into the system architecture and write the Architecture and Topology Document (DAT). Use when a competition team needs a context diagram and system boundary, functional architecture, physical architecture alternatives (centralised vs distributed, buses such as CAN), a weighted decision on the architecture, the interface table, the data dictionary (including CAN IDs and signals), the time base, or technical budgets (power, data rate, storage, latency, radio range).
---

# Phase 2 — Architecture and topology (DAT)

Phase 2 decides **which functions exist, in which physical modules they run, where those modules
sit in the vehicle and how they talk** — blocks, technology per block and interfaces, detailed
enough for Phases 3, 4 and 5 to proceed in parallel without conflict. It does not design circuits
or pick specific parts. Shared rules: `../edf-start/references/framework-base.md`.

Work in the team's `phase2-architecture/`. Templates: `../../templates/phase2/`.

**Inputs:** DPR v1.0 and traceability matrix v0.1; team limits on cost and mass (if absent, compare
alternatives against each other and record the scale in the DEC). If the DPR is not approved, say
so: anything you do now is *provisional* and must be recorded as such.

Principle: **work from the interfaces inwards** — systems usually fail at the interfaces.

## Steps

1. **Energy source first.** Own battery, battery shared with the vehicle, or fed by another
   system? It decides whether the source is inside the boundary.
2. **Boundary and context diagram.** The system as one block, surrounded by everything it exchanges
   energy, signals or information with: vehicle power, existing sensors/actuators/ECUs, driver,
   crew, receiving station, and **equipment imposed by the organisers** (e.g. official data
   loggers, transponders, kill switches) — those become mandatory external interfaces.
   Draw it as a **Mermaid diagram** in the DAT and show it in the chat, so the team checks it at a
   glance; do the same for the physical architecture and the power block diagram.
3. **Functional architecture.** Functions say *what*, not *how*. Typical starting set for data
   acquisition: acquire signals, convert and process, log on board, transmit to crew, show to
   driver, keep common time base, distribute energy. Connect them by data and energy flows. Allocate
   **every REQ to at least one FUN** (matrix column *Allocation*): a REQ with no function is a gap;
   a function with no REQ is something nobody asked for — justify or remove.
4. **Physical alternatives.** At least **two complete** alternatives (centralised, distributed,
   hybrid). Use a **morphological matrix** (rows = functions, columns = technical solutions). Split
   rows that *define* alternatives (grouping into modules, communication medium) from rows valid for
   any alternative (e.g. sensor type) — decide the latter separately in short DECs. Place each MOD
   in a sector of the DPR: it **inherits that sector's robustness codes**, which may make an
   alternative unfeasible or expensive. Record distances (harness length, exposure of analog lines).
5. **Evaluate and select.** Drop alternatives violating a mandatory requirement (e.g. a rule). Rank
   the rest with the same weighted matrix as Phase 1 (pairwise weights, scores 1–3, scale fixed
   beforehand). Suggested criteria in [references/criteria.md](references/criteria.md). **Check
   that the winner survives equal weights**; if not, justify the weights. Ties: reversibility (cost
   of changing later) and the effect of one module's failure on the other functions. Record the
   result in a **DEC** with discarded alternatives and premises.
6. **Interfaces.** Each gets an INT ID and a row in the interface table: ID; origin and destination;
   type (power, analog, data, mechanical); medium and protocol with rate; connector and pinout
   (preliminary); content (refer to the data dictionary); REQs served; **owner** who approves
   changes. Then the **data dictionary**: each channel/message with name, unit, resolution, range,
   update rate, source module; on CAN, message ID, period, and position/scale of each signal (a DBC
   file is a good format). **Define it per quantity, not per node** — keeps the choice between
   architectures reversible. Until the dictionary is approved, Phases 3 and 4 cannot run in parallel.
7. **Time base.** Which module provides the reference, how others sync, to meet the DPR tolerance.
   If the DPR needs absolute time from the first sample, plan a reference that survives power-off
   (battery-backed RTC) — GNSS or network time may be unavailable at boot.
8. **Power architecture** as a block diagram: source, main protection, switches, branches, local
   regulation per module. Sizing is Phase 5, but the structure is needed now.
9. **Technical budgets** ([references/budgets.md](references/budgets.md)): energy, data rate per
   bus and link, storage (Eq. M = (Σ b_i·f_i)·T_max·(1+m)), latency split, radio link budget or
   measured cellular coverage. Values allocated to modules become **derived requirements**
   (REQ-020.1…), verified in Phases 3–6. Minimum **~20 % margin** for estimated values at the end of
   Phase 2, shrinking as measurements replace estimates.

## Transition criterion (checklist for `edf-phase-review`)

| DAT section | Reviewer checks |
|---|---|
| 1 Context and boundary | Every external element linked to at least one interface |
| 2 Functional architecture | Every REQ allocated; every function justified |
| 3 Alternatives and decision | At least two alternatives evaluated; weight check; DEC approved |
| 4 Physical architecture and topology | Every module with sector and robustness requirements; power block diagram |
| 5 Interfaces | Every interface with origin, destination and owner; data dictionary at v1.0; time base incl. absolute time |
| 6 Technical budgets | Minimum margin recorded in every budget, per maturity |
| 7 Risks and pending items | Each pending item with owner and deadline |
| 8 Traceability | No requirement without allocation |

On approval: DAT → v1.0, Phases 3–5 may start. Later interface changes need a new DAT version and
notice to the affected phases. Complete the per-module ISO designation in the DPR robustness matrix.

## Safety module

If `safety_module.enabled` is true in `edf.yaml`, also apply `../edf-safety/SKILL.md` for this
phase: allocate safety requirements to elements independent from non-safety functions, decide redundancy/interlocks (hierarchy of controls), architecture FMEA, safety DEC.
