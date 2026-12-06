# Safety module — method

Inspired by ISO 26262 (hazard analysis and risk assessment, safety goals, ASIL-dependent measures)
and IEC 61508, scaled down for student teams. The levels L1–L3 below are **this framework's own**
and are not equivalent to ASIL or SIL.

## §1 Item definition

What the safety-related system is, its boundary, its functions, the operating phases of the vehicle
(from the mission profile: e.g. pit, inspection, race; or pad, boost, coast, apogee, descent,
landing; or pre-flight, takeoff, mission, landing), its interfaces, and the rule items that apply.

## §2 Hazard identification

For each function × operating phase, ask how it can fail: **omission** (does not act when needed),
**commission** (acts when not needed), **too early / too late**, **wrong value**, **stuck**. For
each failure, what happens to people and to the vehicle? Also consider foreseeable misuse
(assembly errors, connector swapped, battery charged wrongly) and the environment (vibration,
water, heat, RF). Each hazard gets an ID `HAZ-nnn` (never reused).

## §3 Risk rating and level

Rate each hazardous event:

| Parameter | 1 | 2 | 3 |
|---|---|---|---|
| **S** severity | No injury; loss of function or data | Light injury, or damage to the vehicle | Serious or fatal injury, or loss of the vehicle with risk to people (crew, spectators, public) |
| **E** exposure | Rare operating situation | Happens in some sessions | Happens in every session / every flight |
| **C** controllability | Easily controlled by the operator or naturally harmless | Controllable by a trained operator | Hard or impossible to control (no time, no means) |

Level:

| Severity | Base level | Raise one level if | Lower one level if |
|---|---|---|---|
| S3 | **L2** | E3 **and** C3 → **L3** | E1 **and** C1 → **L1** |
| S2 | **L1** | E3 **and** C3 → **L2** | E1 **and** C1 → QM |
| S1 | QM (normal framework) | — | — |

QM = quality management only: the base framework is enough. Any hazard covered by a **rulebook
safety item** is at least L2. When the team disagrees, take the higher level and record why.

Each hazard rated L1+ gets a **safety goal** (top-level objective, e.g. "the main parachute shall
not be deployed during powered ascent") and a **safe state** (e.g. "deployment outputs disarmed and
de-energised"). Safety goals are refined into **safety requirements** (REQ with `safety: Lx`).

## §4 Measures by level

| Measure | L1 | L2 | L3 |
|---|---|---|---|
| Safety requirements with safe state and test | ● | ● | ● |
| Fault injection for each hazard's causes | ● | ● | ● |
| Second-person review of design and code | ● | ● | ● |
| Watchdog, brown-out detection, defined power-up/down state | ● | ● | ● |
| Independence from non-safety functions (power, protection, connector, processor) | recommended | ● | ● |
| Full coding standard (e.g. MISRA C) + static analysis on safety code | subset | ● | ● |
| Every safety requirement re-tested on every release touching safety code | recommended | ● | ● |
| Component-level FMEA of the safety boards | — | ● | ● |
| Redundancy or hardware interlock not depending on software | — | recommended | ● |
| Test to failure (with a spare unit) | — | recommended | ● |
| Reviewer (recommended) | safety reviewer | safety reviewer who is not an author | safety reviewer + faculty/competition expert |
| Prefer a certified/commercial unit accepted by the rules | consider | consider strongly | **default choice** unless justified in a DEC |

Hierarchy of controls when choosing a measure: eliminate → hardware/physical → software →
procedure/warning.

## §5 FMEA

Architecture FMEA (Phase 2) per element; design FMEA (Phase 3) per component for L2/L3 boards.
Columns: item; function; failure mode; local effect; system effect; HAZ affected; cause; current
detection/prevention; severity (S), occurrence (1–3), detection (1–3); action; owner; status.
Every failure mode that reaches a HAZ of L1+ needs a measure or a reviewed justification.

## §6 Verification

- Every safety requirement verified by **test** (L2/L3), with acceptance criterion fixed beforehand.
- **Fault injection** for each cause in the hazard log: the system must reach the safe state within
  the specified time. Record the time to safe state.
- Power: brown-out, slow ramp, interruptions, reverse polarity on the safety supply — the safety
  function must not misfire.
- Software: unit tests of the safety logic with full branch coverage of the decision code; tests
  repeated at every release touching it.
- Integration: the safety function works with telemetry/logging **failed or removed**.
- Raw data of every safety test kept unchanged and referenced.

## §7 Phase-review checklist (added to each phase's own)

- [ ] Hazard log current; every L1+ hazard has goal, safe state, requirements, measures
- [ ] Levels justified; rule safety items rated ≥ L2
- [ ] Measures of §4 present for each level (or a reviewed justification)
- [ ] Independence analysis for L2/L3 recorded in a DEC
- [ ] FMEA actions closed or justified
- [ ] Every safety requirement tested (Phase 6) and fault-injection results recorded
- [ ] No open NC on a safety requirement
- [ ] Review signed by the safety reviewer named in `edf.yaml` (self-review only if recorded in a DEC)

## §8 Safety summary (Phase 7, and before every competition)

A short argument for the reviewer and the inspectors: the system and its boundary; the hazard log
summary (hazards, levels, measures); the evidence (tests, fault injection, FMEA, reviews) per safety
goal; known limitations and residual risks; operating restrictions (procedures, checklists, arming
sequence); configuration (board revision, firmware version) the evidence applies to; who reviewed and
when. If any evidence is missing, the summary says so — it never claims more than the records show.
