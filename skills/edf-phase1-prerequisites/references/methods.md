# Phase 1 methods (thesis section 5.2)

## §1 Variable selection

**Criteria.**

- **SD** — contribution to safety and performance during sessions and races.
- **AP** — value for post-session analysis (failure causes, setup changes).
- **VI** — instrumentation feasibility: sensors available, ease of integration, robustness. Not cost.
- **DE** — support for real-time decisions by the driver/pilot or the pit crew.
- **CO** — instrumentation cost: sensor, conditioning, mechanical adaptation, calibration. Higher
  cost → lower score. Cost as a criterion, not a cut-off, so the team decides scope with more
  information.

**Weights by pairwise comparison.** For each pair of criteria, 1 to the more important, 0 to the
other (10 pairs for 5 criteria). Row sum **+ 1** (so no weight is zero), then normalise to %.
Check for circular judgements (SD > AP, AP > VI, VI > SD) and have the group revisit those pairs.
Judgements are made together and recorded.

| | SD | AP | VI | DE | CO | Total (+1) | Weight % |
|---|---|---|---|---|---|---|---|
| SD | – | | | | | | |
| AP | | – | | | | | |
| VI | | | – | | | | |
| DE | | | | – | | | |
| CO | | | | | – | | |

Cell (i, j) = 1 if row criterion is more important than column; cell (j, i) gets the complement.

**Candidates.** Per subsystem (powertrain, suspension and steering, brakes, overall performance —
or the profile's own subsystems), from functional analysis and interviews with each subsystem's
owner. Use the three monitoring axes as an omission checklist: **vehicle vital functions**,
**driver/operator activity**, **physical parameters of the structure**. Record name, subsystem,
preliminary justification and unit. Non-scalar information (camera image) is a candidate too.

**Scale (defined before scoring).**

| Criterion | 3 (high) | 2 (medium) | 1 (low) |
|---|---|---|---|
| SD | Direct impact on safety or performance | Moderate impact | Little or none |
| AP | Essential for detailed analysis | Useful, not essential | Low relevance |
| VI | Commercial sensors, simple integration | Technical or integration challenges | Complex or unfeasible here |
| DE | Needed for real-time decisions | Useful, not decisive | Post-analysis only |
| CO | Low cost: common sensor, simple conditioning | Moderate | High: special sensor, dedicated conditioning or periodic calibration |

**Weighted score:** N_v = Σ_i n_v,i · p_i.

**Threshold.** Team-defined, from resources (channels, sensor cost, processing). A possible start
is 2.5 on the 1–3 scale. Record the threshold, its justification and the variables that would enter
or leave with nearby thresholds. **Sensitivity on weights:** recompute with alternative weights
(e.g. equal) and record which variables cross the threshold — those depend on the judgement.

## §2 Accuracy and sampling rate

Accuracy = closeness of the measured value to the true value (VIM). Minimum accuracy = the
smallest change that matters for the intended use. Four methods, alone or combined:

1. **Use sensitivity** — smallest change that, undetected, leads to a wrong decision. E.g. a part
   with a 20 °C operating window: 1 °C is enough; 0.1 °C is rigour without use.
2. **Standard or reference spec** — the rulebook, a standard or another subsystem's spec; record
   document and item.
3. **Historical or experimental data** — previous sessions of this or similar vehicles; literature
   only if the context matches, with source.
4. **Engineering estimate** — physical model or knowledge of the phenomenon; e.g. 1–5 % of the
   operating range. Mark *preliminary*; revise with data.

**Minimum sampling rate.** Nyquist: at least twice the highest relevant frequency, with margin
because real anti-aliasing filters are not brick-wall. Analog channels get an anti-aliasing
filter. Highest frequency from recorded signals (method 3) or estimated.

The ratio *max rate of change / accuracy* is only an estimate (it assumes the value holds between
samples) and overshoots in two cases:

- **Step quantities** (switch state): rate set by the fastest event that must be captured.
- **Smooth quantities reconstructed by interpolation** (speed, rpm): linear-interpolation error
  ≈ a·Δt²/8 (a = max second derivative), or ≈ Δr·Δt/4 at an abrupt change of slope Δr. Choose Δt
  keeping this below the accuracy.

Non-scalar information uses its own units (image: smallest detail as angular resolution; rate in
frames per second).

**Record per variable:** variable and subsystem; method (1–4); source or reasoning; minimum
accuracy (value, unit); minimum sampling rate (Hz, with the highest frequency used); status
(confirmed/preliminary) and revision condition (e.g. "revise after the first track sessions").

## §3 Criticality ranking

Pairwise matrix of the selected variables: 1 to the variable whose **loss of acquisition** hurts
safety/performance more. Row sums → descending ranking. Uses: what to drop first if resources are
short; where to add protection (redundant local logging, signal-integrity monitoring); HMI priority
(Phase 4); NC severity (Phase 6).

## §4 Robustness requirements

Reference for ground vehicles: **ISO 16750** family (parts 1–5) plus the ZVEI *Handbook for
Robustness Validation of Automotive E/E Modules*. Other categories: see the profile's
`environment` section — and say plainly when no standard fits and values are team-defined.

**Step 1 — mission profile.** From the competition calendar: seasons the system should last,
events and sessions per season, hours of racing and testing, power cycles, storage and transport.
Estimated values are *preliminary*; the system itself can count hours and power cycles to confirm
them later. Then the **functional loads** tree (ZVEI): mechanical loads from operation, electrical
loads, emitted radiation, usage profiles — each applicable branch yields a requirement or a recorded
"not applicable".

**Step 2 — sectors.** Split the vehicle into sectors and map each to the equivalent mounting
location of the standard. Open vehicles (off-road, single-seaters, drones, rockets): use the most
severe requirement among the applicable locations. Since modules only exist after Phase 2, fill per
sector; each module inherits its sector's codes.

Typical ground-vehicle sectors and ISO 16750 codes (adapted from ISO 16750-1:2023, -3:2012 Tab.
B.1, -4:2010 Tab. A.1, -5:2023 Tab. 2):

| Sector | Equivalent location | Mechanical | Temperature | Climatic | IP | Chemical |
|---|---|---|---|---|---|---|
| Engine and transmission | Engine compartment: on engine; on transmission | A, B, J (engine); U, V (transmission) | O, Q (engine); Q (transmission) | A, D | IP6K9K | A |
| Exposed chassis | Exterior: on chassis | K | E | D | IP5K4K or IP6K9K | D |
| Exposed driver area | Passenger compartment exposed to direct sun | D, E, K, L | H | G | IP5K0 | B |
| Unsprung masses | Exterior: wheels and suspension | H, I, O, T | H | E | IP6K9K | D |
| Special compartments | Exterior: battery, tank | D, E, K, L | Z | Z | not specified | Z |

**Z** = requirement agreed and defined by the team, keeping the standard's test methods. Example
temperature codes: E = −40 to +75 °C, H = −40 to +90 °C (ISO 16750-4:2023, Table 1). The 2023
edition adds a hot-after-shutdown suffix a/b/c (+15/30/50 °C), e.g. Hb. ISO 16750 values are the
best estimate **until measured on the vehicle** — plan to measure vibration and temperature at the
mounting points in the first track sessions and revise.

**Step 3 — per module designation.** `ISO 16750-<electrical>-<mechanical>-<temperature>-<climatic>-<chemical>-<IP>`,
e.g. `ISO 16750-C-K-E-D-D-IP5K4K`. Electrical letter from the supply voltage range
(ISO 16750-2 Table 3; 12 V systems: A = 6–16 V … D = 10.5–16 V) using the **lowest expected
voltage** (end of discharge on battery-only vehicles; cranking on vehicles with a starter).
Load dump applies **only with an alternator** — check the rulebook (e.g. Baja SAE Brasil forbids
the alternator, the 2026 North American rules allow approved ones). ISO 16750-1:2023 distinguishes
network states UA (with generator) and UB (battery only); battery-only vehicles are always UB. The
2023 edition of ISO 16750-2 adds an 18 V / 400 ms switching transient that applies even without an
alternator when inductive loads (coils) are switched. Record the **mass class** (small/light up to
about 2 kg vs large/heavy). The standard does **not** apply directly to harnesses, cables,
connectors and internal parts — those need their own source in Phase 5. Teams using older editions
must check codes against the current one.

Robustness matrix columns: sector and module; electrical (code, voltage range); mechanical;
temperature (code, range); climatic; chemical; IP; mass class; designation.

## §5 Transmission and storage

Memory and bit rate are computed in Phase 2 (format and protocol still open). Here:

- **Local logging:** all selected variables, at their rates, without sample loss, for the longest
  session T_max from the mission profile.
- **Telemetry:** variables needed in real time (usually the most critical) with max update
  interval; minimum range (largest vehicle–receiver distance); max latency (seconds for strategy,
  less for safety alerts). Radio use is subject to the rulebook and local law.
- **Operational requirements:** behaviour on power cut without losing the file being written;
  access to data after the session; max message loss on the link; stale-data indication on the crew
  screen; absolute time of each sample.
- **Time synchronism:** tolerance below the inverse of the highest sampling rate is a first cut,
  but comparing two interpolated channels needs tolerance ≈ accuracy / max rate of change of the
  quantity, valid for the whole session including clock drift.
- **After the session:** repository, recorded context of each session (vehicle, driver,
  configuration, conditions, incidents), copy rule (3-2-1), retention ≥ system life + one cycle.

## §6 Power

Not the design (Phase 5). Raise: (a) current per sector/element, normal and peak, assigned to
modules in Phase 2; (b) nominal voltage and acceptable range, from the most restrictive components
and the electrical code of §4; (c) minimum autonomy = longest scenario without recharge when there
is no on-board generation. Battery specified **over its life**: capacity, minimum end-of-life state
of health, charge cycles, storage periods — compare energy needed with rule limits using
**end-of-life** capacity. Each protection gets two thresholds: **non-operation** (from the load
profile) and **operation** (from the condition it must prevent). Typical values from similar
systems are *preliminary* until measured in Phase 3.

## §7 User interface

Two profiles: driver/pilot/operator (real time) and support crew (remote or after the session).
For the driver: which variables are visible (usually the most critical), presentation (number,
coloured band, limit alert), reading conditions (vibration, direct sun, helmet). Three parameters
by reference, not taste: **numeric values change at most about once per second** (trend bars may
update faster) (US DoD human-engineering design criteria, 1999); **character size by angular height** at the reading
distance (ISO 15008:2017); **each alert has a defined response** — information that needs no
action is not an alert. Position and area of the display (NHTSA 2013 guidance), checked against
available display technology. For the crew: variables, max update interval of each critical one,
visualisation form. Validate with the people who will use it.

## §8 Regulatory compliance

Three steps: (1) identify sources — rulebook (technical and administrative, **current** version),
standards, team requirements (mass, cost, compatibility), local law (radio, airspace, explosives,
batteries in transport); (2) read each document systematically and transcribe every item affecting
the electronics; (3) confront external with internal requirements; resolve conflicts before Phase 2
in a DEC.

Three precautions: read the rulebook **by quantities measured and by installation places**, not only
the electronics section (fuel tank, brakes, recovery bay rules may restrict sensors there); record
**how each rule is met** — a rule met by a design document (memo, form) is a deliverable with an
owner, not a requirement to test; record **version read, version current and transition rule**,
and when only a preview of a standard was available, what depends on the full text.

| Source (document, version read/current, item) | Rule (summary) | Derived requirement | How met / verified | Status |
|---|---|---|---|---|
| e.g. Baja SAE Brasil rules, amendment 7, item B3.3.3 | Instrumentation, telemetry and logger must be switchable off by their own switch or the master switch | REQ-nnn: the system shall be switched off entirely by an accessible switch without switching off the brake light | Inspection and demonstration | Open |

Re-check the list whenever a new rule version is published **and whenever a new REQ enters the
DPR**.

## §9 Writing requirements

Four rules (from ISO/IEC/IEEE 29148): (a) one condition per requirement; (b) verifiable quantity,
value and unit — no "fast", "adequate", "if possible"; (c) state the objective, not a solution
("shall not cause errors in other modules' communication", not "shall only listen to the bus"),
intended solutions go to a DEC as premises; (d) include justification and source.

Bad: "the system shall transmit the data quickly". Good: "the system shall show the engine
temperature at the support station with a maximum delay of 2 s from the measurement".

Each requirement also gets a **short title** (≤ 5 words) and a **family** (acquisition, logging,
telemetry, interface, power, robustness, regulatory…). The DPR has an index by family.

Attributes: ID (REQ-nnn); title and family; statement with "shall", quantity, value and unit;
type (functional, performance, interface, robustness, power, regulatory); origin; justification
with reference; priority (ranking position or high/medium/low); verification method (inspection,
analysis, demonstration, test — for tests, the measurement start instant, statistic, number of
repetitions and ambient condition); status (preliminary/confirmed) and version.
