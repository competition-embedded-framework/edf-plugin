---
name: edf-profile
description: Create or adapt a competition profile for the Embedded Design Framework, for any category — Baja SAE, Formula SAE/Student, drones/UAV, rocketry, robotics, solar or electric cars, aerodesign, boats, rovers or anything else. Use when a team's category has no profile yet, when the rulebook changed, or when they need to know which environmental standard, mounting sectors, power constraints, radio rules and out-of-scope safety systems apply to their vehicle.
---

# Competition profiles — open by design

A profile tells the phase skills what is **specific to a category**: the rulebooks to read, the
environmental reference, how to split the vehicle into sectors, power and radio constraints, typical
variables and which systems are safety-critical (outside the base framework, inside with the safety module). The framework's process is the same
for every category; only the profile changes.

The plugin ships examples in `../../profiles/` — Baja SAE, Formula SAE/Student, drones, rocketry.
**They are examples, not a closed list.** Any category gets a profile with this skill. Format:
`../../profiles/_template.yaml`.

## Rules for writing a profile

- **Nothing invented.** Rule items, limits and standard clauses come from documents the team gives
  you (or you read with them). Anything not yet checked goes in with `status: to-confirm` and the
  question to ask. A profile with honest gaps is better than one with plausible fiction.
- Record **document, version and date read** for every rulebook. Rulebooks change every season.
- Profiles are **hints for Phase 1**, never requirements themselves. Every value used in the DPR
  still needs its own source line.
- List the category's **safety-critical systems** explicitly (`safety_critical_systems`: flight
  controller, ignition, arming and recovery deployment, e-stop, shutdown circuit…), with the
  interfaces the electronics have with them, the **rulebook safety items**, typical hazards and
  whether the rules favour a certified/commercial unit. They are outside the base framework and enter
  only with the safety module (`edf-safety`). HV traction stays outside in every case.

## Procedure

1. Ask: category, competition and organiser, country (radio and transport law), vehicle type and
   propulsion, how electronics are powered (own battery, shared battery, alternator/generator),
   where the crew is during operation (pit, ground station, launch control), typical session length.
2. Ask for the **current rulebook** (and any design/test guidelines of the competition). Read it by
   electronics section **and** by places and quantities (tanks, brakes, recovery bay, airframe,
   batteries, radio, kill switches, data loggers imposed by the organisers).
3. Pick the **environmental reference**:
   - Ground vehicles: ISO 16750 family (electrical, mechanical, climatic, chemical) + ISO 20653 (IP).
   - Aircraft/drones: no single standard fits small UAV competitions; RTCA DO-160 categories or
     MIL-STD-810 methods can give *structure and severity ideas*; most levels end up team-defined
     (letter **Z** in the framework's notation) and confirmed by measurement.
   - Rockets: launch vibration and shock, acceleration, pressure/altitude; NASA GSFC-STD-7000
     (GEVS) or MIL-STD-810 methods as structure; the motor's thrust curve and the competition's
     guidelines for levels.
   - Robots, boats, others: start from the closest family and mark what is team-defined.
   State clearly that these standards are a **reference for structure and severity, not a
   certification**, and that measurements on the real vehicle override them.
4. Define the **sectors** (mounting zones) with their expected exposures and the nearest standard
   location or a team-defined level.
5. List **power** facts (battery limits, chemistry rules, generation, mandatory switches and fuses),
   **radio** facts (allowed bands, licences, interference with the organisers), **imposed equipment**
   (official loggers, transponders, trackers) and typical **mission phases** for the mission profile.
6. Suggest typical **candidate variables** per subsystem, as a checklist for Phase 1 — not a
   selection.
7. Save as `edf/profile.yaml` in the team's repo. If it could help other teams, suggest contributing
   it back to the plugin's `profiles/` folder.
