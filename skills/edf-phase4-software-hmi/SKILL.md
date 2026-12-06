---
name: edf-phase4-software-hmi
description: Phase 4 of the Embedded Design Framework — design the parts people interact with, the driver/pilot/operator interface on the vehicle and the support-crew software (receiving, logging, live dashboard, post-session analysis), with user-centred design. Use when a competition team needs use scenarios, screen organisation and alert priority, prototypes, a data file format specification, software verification (reference files, corrupted packets, latency), or a usability evaluation (SUS) with the users.
---

# Phase 4 — Software and HMI

The driver/pilot/operator interface and the support-crew software. Two users with different
constraints, one method: **user-centred design (ISO 9241-210)** — understand the context of use,
specify user requirements, produce design solutions, evaluate with users; Step 4 is the technical
verification. Shared rules: `../edf-start/references/framework-base.md`.

Work in the team's `phase4-software-hmi/`. Templates: `../../templates/phase4/`.

**Inputs:** DPR interface requirements, criticality ranking, DAT data dictionary (must be approved —
it is the firmware/software contract). **Outputs:** driver HMI; receiving software and remote
dashboard; data format specification; post-session analysis routine; verification and user
evaluation report.

If the cycle covers only one user, record the scope in a DEC; the other user's requirements stay in
the DPR for the next cycle.

## Steps

1. **Context of use and scenarios.** Per user, situations and conditions, from conversations and
   observation of real sessions. Driver: practice and races, vibration, direct sun, helmet, attention
   on driving. Crew: live monitoring and post-session analysis, usually a laptop in the pit. Write
   short scenarios linked to the REQs that motivate them, e.g. *"during the race the engine
   temperature exceeds the limit; the driver sees the alert on the dash and the crew gets the same
   alert at the station"*.
2. **Information requirements and screen organisation.** Priority follows the criticality ranking:
   limit alerts first, then the most critical values, then secondary info. On existing screens,
   check whether the order follows the ranking or just the order functions were built. Driver:
   **economy of attention** — few items, large characters, high contrast, alerts combining colour
   with position, shape or blinking (never colour alone); ISO 15008 as legibility reference. Crew:
   form and refresh are in the DPR; add screen organisation and analysis functions (overlay laps,
   compare sessions).
3. **Prototype and implementation.** Paper or drawing-tool prototype **shown to users before
   coding**. Crew software in four blocks: **receive** (decode by the data dictionary, drop corrupted
   packets), **log** (store received data unchanged), **present** (values, plots, alerts), **analyse**
   (import on-board logger files, compute derived quantities). Alert limits, scales and channel
   names in a **configuration file**, not code. When possible, the transmitted format is the stored
   format — receiving becomes forwarding. Same version-control rules as firmware.
   **Data format specification** (its own document — it is the interface between firmware, software
   and any future tool): header with session ID independent of the clock, start date/time ISO 8601
   with time zone, vehicle and event, hardware/firmware/software versions, channel list (name, unit,
   rate, resolution, source module), time base (UTC, timestamp unit, source of time: RTC, GNSS,
   network), free-text notes. Delimited text fits most teams; ASAM MDF when commercial tools must
   read it.
4. **Software verification** (Sommerville stages): unit tests of decoding and calculations; full
   system tests with known data; release tests incl. performance. Keep a **set of reference files and
   packets** (recorded or synthetic) to rerun on every version, **including invalid cases** —
   corrupted, out-of-order, missing packets: the software must keep running and *flag* the fault
   instead of showing wrong values. Measure **latency** on-board measurement → crew display against
   the DAT time budget, and continuous operation for the longest session in the DPR.
5. **Evaluation with users**, first with the vehicle stopped, then in real sessions. Driver HMI: does
   the driver identify each item and alert in the time available? Record difficulties. Crew software:
   task observation and optionally the **System Usability Scale** (10 items, 5-point scale, score
   0–100) to compare versions and cycles. Problems → fixes → another loop if needed. Report:
   participants, tasks, results, changes.

**Traceability:** each scenario points to its interface REQs; the matrix gets, for those REQs, the
code or config file that implements them and the test or user evaluation that verifies them.

## Transition criterion (checklist for `edf-phase-review`)

| Artifact | Minimum content | Reviewer checks |
|---|---|---|
| Context of use and scenarios | Users, situations, conditions, scenarios linked to REQs | Every DPR interface REQ covered by a scenario |
| Driver HMI | Screens, alerts, dash firmware or configuration | Approved by the driver in a recorded evaluation |
| Receiving software and remote dashboard | Versioned code, config file, install README | **Installed and run by a member who did not develop it, using only the README** |
| Data format specification | Header and channels | Consistent with the current DAT data dictionary |
| Post-session analysis routine | Import, synchronisation, derived quantities | Processes the reference files without error |
| Verification and evaluation report | Tests, latency, SUS or observation, fixes | Latency and refresh within requirements; critical problems solved |

## Safety module

If `safety_module.enabled` is true in `edf.yaml`, also apply `../edf-safety/SKILL.md` for this
phase: safety alerts each with a defined operator response; no safety decision may depend on the HMI or the telemetry link.
