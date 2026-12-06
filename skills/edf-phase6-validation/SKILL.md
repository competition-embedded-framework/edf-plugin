---
name: edf-phase6-validation
description: Phase 6 of the Embedded Design Framework — produce objective evidence that the integrated system meets its requirements (verification) and serves its users in real conditions (validation). Use when a competition team needs a DVP&R test plan and report, test procedures, robustness tests chosen by risk (ISO 16750-2/-3/-4 electrical, vibration, temperature, IP, or the profile's equivalents), fault injection, test levels from bench to track, data-integrity checks, nonconformity (NC) records, or a validation report with coverage indicators.
---

# Phase 6 — Validation (DVP&R)

**Verification** confirms the system meets the specified requirements; **validation** confirms that,
in use and in the real environment, it serves the users and its purpose. A system can pass every
bench test and fail on the track — so this phase combines controlled tests and real use. Plan and
results live in one spreadsheet, the **DVP&R** (Design Verification Plan and Report). Shared rules:
`../edf-start/references/framework-base.md`. Robustness test table:
[references/robustness-tests.md](references/robustness-tests.md).

Work in the team's `phase6-validation/`. Templates: `../../templates/phase6/` and
`../../templates/records/`.

**Inputs:** DPR and traceability matrix with the planned method per REQ; the integrated system from
Phases 3–5; module verification reports; robustness matrix. **Outputs:** DVP&R; test procedures;
test records; NC records; traceability matrix with results.

## Steps

1. **Plan** (can start right after the DPR is approved). Start from the planned method of each REQ —
   **inspection, analysis, demonstration or test** — confirm or revise it (record changes). Per test:
   level, **quantitative acceptance criterion taken from the requirement statement**, number of
   samples, resources, owner, and the **project event** that triggers it (not a calendar date).

   | Method | Meaning | Example |
   |---|---|---|
   | Inspection | Examine against documentation, simple measurements | Connector pinout vs interface table; rule-mandated switch present |
   | Analysis | Calculations, models, simulation | Battery autonomy memo; radio link budget |
   | Demonstration | Qualitative operation, little instrumentation | Driver identifies the alert; logging starts at power-on |
   | Test | Quantitative, controlled conditions, instruments | Channel accuracy vs reference; ISO 16750-2 voltage dip |

2. **Choose robustness tests by risk.** The module's environmental designation says which tests apply
   and how severe. Teams rarely have every test rig, so **prioritise by the criticality ranking** and,
   if available, an FMEA. Many electrical and thermal tests need only a programmable supply, an oven
   and common lab instruments; vibration needs a shaker. Record the **operating mode** of the device
   during each load and the **minimum functional status class** (A: all functions normal during and
   after … E: works only after repair). With a spare unit, **test to failure** instead of stopping at
   pass — it reveals the robustness margin. Plan **vibration and temperature measurements at the
   mounting points** in the first real sessions to confirm or correct the robustness matrix.
3. **Write procedures** (from ISO/IEC/IEEE 29119-3): objective and REQs; configuration under test (HW,
   FW, SW versions); setup and instruments with their accuracy; initial conditions; numbered steps;
   data to record; acceptance criterion. Fix *before* the test how repeatability is ensured and how
   results are analysed: the measurement start instant, statistic (max, mean, percentile), number of
   repetitions, ambient condition — so judging the result needs no interpretation.
4. **Execute by levels** (right branch of the V): a) system on the bench, all modules, simulated
   signals or known physical references — functions, accuracy, rates, latencies, logging;
   b) robustness tests; c) installation in the vehicle — fixing, harness routing, connectors, rule
   items; d) vehicle stopped with engine/propulsion running — interference, real power behaviour;
   e) real sessions with the driver and crew, **including one session as long as the longest DPR
   scenario**. At every level, **fault injection** (unplug a sensor, remove the memory card, cut the
   radio link, cut power briefly) compared with the degraded behaviour specified in the firmware
   state machine. Check **data integrity** of every test: lost samples, timestamps increasing without
   jumps, inter-module time difference within the DPR tolerance.
5. **Record results and NCs.** Each run: date, configuration, instruments, raw data file name,
   result. **Raw files are kept unchanged.** A failed criterion opens an **NC** (template
   `NC.md`): ID; REQ and TST; description and evidence; severity from the criticality ranking (blocks
   the transition or not); probable cause — **starting with repeating the test and checking the
   procedure**, since a failure may come from the item, the integration or the way it was tested;
   action (design fix, requirement change via DEC, or justified acceptance); verification of the
   action (new TST); status and date. An NC on a REQ tied to a critical variable or safety blocks the
   transition until solved. Changing the requirement goes through DPR change control and a DEC.
6. **Validation report.** Summarise the DVP&R per requirement: passed, failed, not tested (with
   justification). Two coverage indicators: **share of requirements verified** and **share of
   critical requirements verified**. Fill the traceability matrix (TST, result, record reference).
   Closed NCs and process lessons feed Phase 7. With the `edf` MCP tools, take the indicators from
   `coverage` instead of counting by hand.

DVP&R columns — *Plan:* TST; REQs verified; method; level; procedure and standard; acceptance
criterion; samples; owner; planned event. *Report:* execution date; configuration tested; measured
result; status (pass/fail); record and data file; associated NC.

## Transition criterion (checklist for `edf-phase-review`)

- [ ] Every requirement has a result or a recorded justification
- [ ] Every critical requirement passed
- [ ] NCs closed, or accepted by a recorded decision (DEC)
- [ ] Traceability matrix complete (allocation, design item, verification, status)
- [ ] Raw data files preserved and referenced from the records

## Safety module

If `safety_module.enabled` is true in `edf.yaml`, also apply `../edf-safety/SKILL.md` for this
phase: every safety requirement verified by test, fault injection for every cause in the hazard log with time to safe state, L3 test to failure, no NC acceptance for L2/L3.
