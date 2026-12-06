---
name: edf-phase5-power
description: Phase 5 of the Embedded Design Framework — design the low-voltage power distribution to the electronic modules. Use when a competition team needs a load inventory, a distribution and protection architecture (single-line diagram, kill/master switches), fuse and wire sizing (coordination IB ≤ In ≤ IZ, derating, selectivity, voltage drop), connector choice, battery capacity and autonomy, an electrical diagram, a wire and connector list, a calculation memo for technical inspection, or harness verification.
---

# Phase 5 — Power

Where the energy comes from, how it is distributed and protected, which wires and connectors, and
for how long the system runs — always on the low-voltage network feeding the electronics. Shared
rules: `../edf-start/references/framework-base.md`.

Work in the team's `phase5-power/`. Templates: `../../templates/phase5/`.

The phase leans heavily on the **rulebook** (kill/master switches, mandatory protections, battery
limits). Whether there is an **alternator/generator** changes the focus: without on-board generation
all energy comes from the battery and autonomy is central; with it, add charge balance and the
associated transients. Check the profile and the DPR compliance list.

**Inputs:** DPR power requirements and compliance list; ISO 16750-2 electrical code (or the
profile's equivalent); DAT power topology and energy budget; **consumption measured in Phase 3**.
**Outputs:** electrical diagram; wire and connector list; calculation memo; harness verification
record.

## Steps

1. **Load inventory** — every load on the same source, including ones outside the electronics that
   share the battery (e.g. a mandatory brake light). Columns: load and MOD/INT; voltage; normal
   current; peak and its duration; time in the reference scenario; energy (V·I·t, Wh); **origin of the
   value** (datasheet, estimate, measurement); protection branch. Phase 1 estimates are replaced by
   Phase 3 measurements — the origin column shows how much is confirmed. Ask other subsystems for
   their loads early.
2. **Distribution and protection architecture** — single-line diagram: source, main protection,
   kill switches, bus, protected branches, local regulators. Rules fix part of it (e.g. Baja SAE
   Brasil: overcurrent protection on the ungrounded battery pole within 150 mm of conductor; brake
   light not switched off by the master switches — check *your* rulebook). Ground return with a
   defined reference point so power currents do not flow in sensor references. Electrical events
   (dips, overvoltage, reverse polarity) handled **jointly** by distribution and each module's input.
3. **Protections and conductors** per branch — design current I_B (inventory), protection rating
   I_n, conductor ampacity I_Z at the temperature of the sector it crosses: **I_B ≤ I_n ≤ I_Z**. For
   fuses (manufacturer guidance): continuous current ≤ 75 % of rating at 25 °C with extra
   **temperature derating** for the sector's temperature code (may push the rating up); fuse voltage
   rating above the circuit's; breaking capacity above the largest fault current. **Selectivity:** a
   fault inside a module must blow the module's input protection, not the branch fuse — choose them
   together from time–current curves. Outputs feeding external loads (sensors, displays) checked for
   overload (ISO 16750-2:2023 §4.10.3). Wire section by **ampacity** (ambient + insulation class, e.g.
   ISO 6722-1) and **voltage drop**: ΔV = 2·ρ·L·I_B / S (ρ ≈ 0.0172 Ω·mm²/m for copper at 20 °C);
   the farthest load at end of discharge must stay above the regulators' minimum input. Connectors by
   current per contact, number of ways (interface table), IP of the sector, mechanical lock — plus
   any rulebook harness requirements.
4. **Source and autonomy** — without generation: C_min = Σ(I_i·t_i)·(1+m) / f_u, where f_u is the
   usable fraction of nominal capacity (without damage or dropping below minimum voltage) and m the
   margin for ageing and temperature, both from the battery datasheet (capacity falls with high
   discharge rate and low temperature, chemistry-dependent). Respect rule limits on chemistry and
   capacity (e.g. Baja SAE Brasil: 240 Wh per battery, 360 Wh total, lithium enclosure rules). With
   generation: charge balance in real use and transient protection. Finally compare the battery's
   **discharge voltage curve** with the modules' minimum operating voltage until the end of the
   scenario.
5. **Documentation** — electrical diagram (source, protections, switches, branches, loads, standard
   symbols); **wire list** (wire ID marked at both ends e.g. W-012; origin and destination connector
   and pin; signal/function; section mm² and colour; length mm; protection branch and INT); **calc
   memo** (inventory, coordination, sizing, autonomy, premises). If the rulebook requires an
   electrical memo for technical inspection, organise this one to serve that purpose.
6. **Verification** — before installation: harness inspection against the wire list, continuity and
   insulation between conductors. Installed: branch currents in normal operation and peaks, voltage at
   the farthest load at max current, battery endurance on the bench with a representative load.
   Results go to Phase 6 as tests of the power requirements.

**Traceability:** each load → MOD or INT; each wire → protection branch and INT; power and electrical
regulatory REQs get the branch that implements them and the test or memo item that verifies them.

## Transition criterion (checklist for `edf-phase-review`)

| Artifact | Minimum content | Reviewer checks |
|---|---|---|
| Load inventory | Columns above | Every load with origin of value; measured consumption for built modules |
| Electrical diagram | Source, protections, switches, branches, loads | Rule items met per the compliance list |
| Wire and connector list | Columns above | Matches the harness as built |
| Calculation memo | Coordination, voltage drop, autonomy, premises | All branches coordinated; autonomy above the reference scenario with margin |
| Harness verification record | Inspection, continuity, insulation, currents, voltages | No pending item affecting safety |

## Safety module

If `safety_module.enabled` is true in `edf.yaml`, also apply `../edf-safety/SKILL.md` for this
phase: separate protected branch or source for safety loads, brown-out behaviour, interlock and switch wiring per the rules.
