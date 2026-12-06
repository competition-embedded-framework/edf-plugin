---
name: edf-phase3-hardware-firmware
description: Phase 3 of the Embedded Design Framework — turn each module of the DAT into an assembled board and working firmware, verified at module level. Use when a competition team is choosing sensors and components, deciding between commercial modules and an own PCB, drawing schematics, doing PCB layout and fabrication files, bringing up a new board, structuring firmware (layers, state machine, degraded modes), setting up version control and coding standards, or writing the BOM, bring-up log and module verification report.
---

# Phase 3 — Hardware and firmware

Each module of the DAT becomes a **board** and a **firmware**, verified at module level. Hardware
and firmware share a phase because they depend on each other: firmware targets a specific board,
and some hardware faults only show up when firmware exercises the peripherals. Shared rules:
`../edf-start/references/framework-base.md`. Checklists and fields:
[references/checklists.md](references/checklists.md).

Work in the team's `phase3-hardware-firmware/<MOD-xx>/`. Templates: `../../templates/phase3/`.

**Inputs:** DAT v1.0 (modules, interfaces, data dictionary, budgets) and DPR v1.0 (variable
parameters, robustness matrix). **Outputs:** BOM, schematics, fabrication files, bring-up log,
versioned source code, module verification report.

## Before designing: build, adapt or buy?

Per module, decide in a DEC: commercial ready-made module, adapt a previous team design, or a new
board. Factors: previous designs, technology practice, available skills, how long the item must be
reproducible. Commercial modules cut time and risk (good for bench prototypes); own boards cut mass,
volume and connections and make robustness easier.

**Commercial-module path (reduced):** schematic → interconnection diagram with the pinout of each
link; fabrication package → assembly list; if the processor runs an OS, firmware → program plus
configured services, under the same version control. **Verification steps stay the same.**

## Hardware flow

1. **Component and sensor selection** for each data-dictionary channel (sensor + conditioning) and
   each module (processor, memory, transceivers, regulators). Ask the seven questions in the
   checklist (range, accuracy incl. ADC LSB = V_FS / 2^N, dynamic response, temperature vs sector
   code, protection/fixing vs IP and vibration, electrical interface, availability with an
   alternative). Prefer automotive-qualified parts (AEC-Q100 grades) when available — not mandatory;
   what is mandatory is temperature compatibility with the mounting sector. A commercial board
   without a published range takes the most limiting component's range or a test. Every part goes
   in the **BOM** with its REQ/INT.
2. **Schematic** in hierarchical sheets matching DAT blocks (power input and protection,
   regulation, processor, conditioning, communication, connectors). Connectors follow the interface
   table — divergences are fixed **in the DAT first**. Power input designed for the electrical events
   of the chosen code (supply range, overvoltage, dips, reverse polarity, switching transient,
   micro-interruptions): reverse-polarity protection, TVS, decoupling. Analog inputs: anti-aliasing
   filter and overvoltage protection. Test points and debug access. Before layout: ERC plus an
   inspection review (interfaces, values and power ratings, protections, decoupling, estimated
   consumption vs the energy budget). Record the review in the module's folder; every correction
   it proposes becomes a DEC (status *proposed* if you drafted it) and every computed value a
   planned bring-up or DVP&R check linked to its REQ — the board confirms the numbers, not the
   review.
3. **Layout and fabrication.** Place by functional block; separate sensitive analog from digital and
   power; continuous ground plane; trace widths/clearances per IPC-2221B; fab house rules set before
   routing; outline, connectors and holes checked against the enclosure for the sector. Package
   (Gerber, drill, BOM, pick-and-place) generated **from an identified repo version**, board revision
   **printed on the silkscreen**.
4. **Assembly and bring-up**, gradually: visual inspection; continuity/resistance rails-to-ground
   before power; first power-up on a **current-limited bench supply**, comparing with expected
   current; each regulator voltage at test points; minimal firmware and each peripheral tested
   alone. Record results and **modifications** (swapped parts, bodge wires) in the bring-up log — the
   *as-built* configuration. **Send the measured consumption to Phase 5.**

## Firmware flow

5. **Architecture:** layers — hardware abstraction (drivers), services (acquisition, logging,
   communication, time base), application (operating modes). Modes as a **finite state machine**:
   init, normal, degraded, fault. For every foreseeable fault (sensor unplugged, no memory card, radio
   link lost, bus-off on CAN…) specify the degraded behaviour and the recovery — this is the
   reference for Phase 6 fault injection. With an OS, a distributed state machine (main program +
   services) is fine as long as each fault's behaviour is specified. Periodic tasks get periods from
   the DPR sampling rates; super-loop vs RTOS decided in a DEC; execution times and CPU load
   **measured on the real hardware**.
6. **Implementation and versioning:** a coding standard recorded in the repo (suggested: a MISRA C
   subset + BARR-C:2018 style). Everything in version control; every commit cites the REQ/INT/NC that
   motivated it; releases numbered `major.minor.patch` (SemVer); **the version is written into the
   header of every data file** the system produces. At each release, check the code against the DAT
   function by function (rates, messages published) — the change list is the output. Each source file
   starts with a comment: purpose, interfaces implemented, requirements met. A **README** explains how
   to build, flash and test without help.

## Module verification

7. Three levels: **unit tests** of logic on the PC (scaling, filters, packet building);
   **on-target integration** with known stimuli (voltage sources, signal generators, physical
   references); **performance** (accuracy per channel, execution times, effective sample rate,
   consumption). Accuracy = system reading vs reference instrument at several points of the range,
   difference below the required accuracy **including the reference's own uncertainty** (GUM).
   Each test gets a **TST** ID and a record with hardware and firmware versions, instruments and
   result. Together: the **module verification report**.

If the own board is late, a commercial-module prototype may go to Phase 6 as a provisional
configuration — record the difference in a DEC and repeat affected tests on the final board.

**Traceability:** fill *Design item* (schematic sheet, component, code file) for each REQ allocated
to the module, and the TSTs with results. BOM traceability column and file headers give the reverse
link.

## Transition criterion

See the artifact table in [references/checklists.md](references/checklists.md); use
`edf-phase-review` to run it.

## Safety module

If `safety_module.enabled` is true in `edf.yaml`, also apply `../edf-safety/SKILL.md` for this
phase: design FMEA for L2/L3 boards, watchdog and brown-out handling, defined power-up/down state, safe state in the state machine, full coding standard + static analysis on safety code, second-person code review.
