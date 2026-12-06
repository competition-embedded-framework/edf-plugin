---
name: edf-phase1-prerequisites
description: Phase 1 of the Embedded Design Framework — characterise the electronic system before any design decision and write the Prerequisites Document (DPR) and traceability matrix v0.1. Use when a competition team (Baja, Formula, drone, rocket, robot...) needs to choose what to measure, define accuracy and sampling rates, rank criticality, set robustness (environmental) requirements, transmission/storage, power and user-interface requirements, check rulebook compliance, or write verifiable requirements.
---

# Phase 1 — Prerequisites (DPR)

Phase 1 decides **what the system must do and under which conditions**, before any hardware,
microcontroller or protocol is chosen. Its output is the **DPR v1.0** and the **traceability matrix
v0.1**. Rules shared by all phases: `../edf-start/references/framework-base.md`. Detailed methods,
scales and formulas: [references/methods.md](references/methods.md).

Answer in the user's language. Work in the team's repository, folder `phase1-prerequisites/`.
Templates: `../../templates/phase1/` and `../../templates/trace/`.

**Inputs:** current rulebook of the category; needs stated by the users (driver/pilot/operator,
other subsystems, support crew); modules already in the vehicle, with interfaces and loads given by
their owners; data and lessons from previous cycles. Read the team's profile (`edf/profile.yaml`)
for category-specific hints — but every value still needs a source.

**Do not** propose components, architectures or protocols here. If the team already has a solution
in mind, record it as a *premise* in a DEC so it is not read later as a constraint.

## Steps

Do them in order; each produces a section of the DPR. Ask the team for the judgements (weights,
scores, rankings): you facilitate, compute and record — you do not decide for them.

1. **Select and prioritise variables** (methods §1). Five criteria (SD safety/performance, AP
   post-analysis, VI instrumentation feasibility, DE real-time decisions, CO cost), weights by
   pairwise comparison with a circularity check, candidates per subsystem using the three axes
   (vehicle vital functions, driver activity, physical chassis parameters), scores 1–3, weighted
   score, threshold with justification, **sensitivity check** on threshold and weights. Images and
   other non-scalar information are candidates too.
2. **Accuracy and sampling rate** per selected variable (methods §2): one of the four methods
   (use sensitivity, standard/spec, historical data, engineering estimate), Nyquist with margin and
   anti-aliasing, the interpolation-error criterion for smooth quantities, event time for step
   quantities. Estimated values are *preliminary* with an explicit revision condition.
3. **Criticality ranking** (methods §3): pairwise "which loss hurts safety/performance more". The
   ranking is reused for HMI priority (Phase 4) and NC severity (Phase 6).
4. **Robustness requirements** (methods §4): mission profile from the competition calendar;
   functional-load tree; vehicle sectors mapped to the environmental standard of the profile
   (ISO 16750 for ground vehicles — the profile says what to use for drones, rockets, robots); one
   row per sector now, per module after Phase 2.
5. **Transmission and storage** (methods §5): local logging for the longest session without loss;
   real-time variables with update interval, range, latency; power-cut behaviour, data access after
   the session, max message loss, stale-data indication, absolute time, synchronism tolerance; data
   retention and where the data lives after the cycle.
6. **Power** (methods §6): current per sector/element (normal and peak), voltage and acceptable
   range, autonomy for the longest scenario without recharge, battery over its life, protections
   with *non-operation* and *operation* thresholds. Not the design — that is Phase 5.
7. **User interface** (methods §7): what the driver/pilot/operator and the support crew see, in what
   form, how often; refresh, character size by angular height, one defined response per alert.
   Validate with the actual users.
8. **Regulatory compliance** (methods §8): sources (rulebook with version read and current version,
   standards, team limits, local law such as radio rules), systematic reading **including sections
   of other systems** (fuel tank, brakes, recovery bay, airframe...), list with rule → derived REQ →
   how it is met; conflicts resolved in a DEC. Never quote a rule item you have not seen: ask for
   the document. **The team supplies the rulebook in force; read that one.** Item numbers in the
   profile only record where a rule was in the edition the profile was built from: use them as
   topics to look for, find each rule in the team's document, cite the number it has there, and
   note in the profile what moved, changed or disappeared.
9. **Write the requirements** (methods §9): one condition each; quantity, value and unit; objective,
   not solution; justification and source. Attributes: ID, title and family, statement with
   "shall", type, origin, justification, priority, verification method (for tests: start instant,
   statistic, repetitions, ambient condition), status and version.
10. **Consolidate** the DPR (template `DPR.md`) and create the traceability matrix v0.1
    (`traceability.csv`) with every REQ, its origin and planned method.

## Transition criterion (checklist for `edf-phase-review`)

| DPR section | Reviewer checks |
|---|---|
| 1 Selected variables | Weights and scores recorded; threshold justified; sensitivity done |
| 2 Variable parameters | Every value with source; preliminary ones with revision condition |
| 3 Mission profile | Consistent with the team's calendar |
| 4 Robustness matrix | Every sector with codes; per-module designation completed in Phase 2 |
| 5 Transmission and storage | Every value traced to mission profile or users |
| 6 Power | Origin of every value |
| 7 User interface | Validated with the users |
| 8 Regulatory compliance | Current versions; conflicts resolved; re-checked after each new REQ |
| 9 Requirements | Four writing rules met; verification method defined |
| 10 Version history | v1.0 recorded at approval |

No architecture decision is taken before the DPR is approved. On approval: DPR → v1.0, matrix →
v0.1, update `edf.yaml`.

## Safety module

If `safety_module.enabled` is true in `edf.yaml`, also apply `../edf-safety/SKILL.md` for this
phase: item definition, hazard identification and risk rating (method §1–§3), safety goals, safe states and safety requirements with `safety: L1|L2|L3`. Rule safety items are at least L2.
