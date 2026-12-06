---
name: edf-safety
description: Optional safety module of the Embedded Design Framework, for the safety-critical systems of a student competition team — flight controllers and failsafes, rocket recovery deployment and arming, ignition, emergency stops, shutdown circuits, brake or throttle related electronics. Use when a team enables the safety module, needs a hazard analysis (hazard log, FMEA), safety requirements with an integrity level, a safe state, independence or redundancy decisions, stricter verification, or a safety summary for an independent reviewer or the competition's inspectors.
---

# Safety module (optional extension)

The base framework covers low-voltage electronics whose failure loses data or a function. This
module extends it to systems **whose failure can hurt someone or destroy the vehicle**. It keeps the
seven phases and adds steps to them; it does not replace the category's rules or a qualified
engineer. Method details: [references/method.md](references/method.md). Templates:
`../../templates/safety/`.

> **Read this to the team when the module is enabled.** This module is an extension that was **not
> evaluated** in the thesis that proposed the framework. It is inspired by functional-safety
> standards (ISO 26262, IEC 61508) but is **not** compliance with them and certifies nothing. The
> category's rulebook always prevails. **A person signs off safety** — faculty advisor, the team's
> technical lead, the competition's inspectors. You (the AI) organise the analysis, find gaps and
> keep the records; you never approve a safety artifact and never present a system as safe.

## Enabling

In `edf.yaml`, set `safety_module.enabled: true`, list the safety-critical systems in scope and name
the **safety reviewer**. Recommended: someone qualified who did not design the system (advisor,
another subsystem, an experienced former member). Record the decision in a DEC: which systems, why
the team designs them instead of buying a certified/commercial unit, and who reviews. If the team
has no such person, it may review its own work: write `self-review` as the reviewer, say plainly in
the DEC what that leaves uncovered, and for L2/L3 systems recommend a commercial unit the rules
accept or an outside look before competition.

Copy `../../templates/safety/` into the team's `safety/` folder.

## Hard rules while the module is on

1. **Hazard analysis comes before safety requirements**, and safety requirements before design.
2. Every safety requirement has the attribute `safety: L1|L2|L3`, a **safe state**, and a
   verification by **test** (inspection or analysis alone are not enough for L2/L3).
3. **Hierarchy of controls** when choosing measures: eliminate the hazard → hardware interlock /
   physical separation → software measure → procedure or warning. A procedure alone never covers
   an L2/L3 hazard.
4. **Independence:** a safety function must not share a failure mode (power source, protection,
   connector, processor, software) with non-safety functions such as telemetry — unless an analysis
   recorded in a DEC shows the shared part cannot defeat it.
5. **Review by a person.** Safety artifacts are reviewed by the safety reviewer named in
   `edf.yaml` — ideally not their author; self-review only when recorded in the DEC. You never
   sign off.
6. **No open NC on a safety requirement** at any phase transition — no acceptance by DEC for L2/L3.
7. The rulebook's safety items (redundancy, arming, kill switches, shutdown circuits) become
   requirements with origin = rule item and level ≥ L2, even when the analysis would rate lower.
8. When in doubt about a level, take the higher one and record why.

## What it adds to each phase

| Phase | Added steps (details in method §) | Added artifacts |
|---|---|---|
| 1 | Item definition; hazard identification per operating phase; risk rating (S, E, C) → level; safety goals and safe states; safety requirements | Hazard log; safety requirements in the DPR |
| 2 | Allocation of safety requirements to independent elements; redundancy/interlock decisions; FMEA of the architecture; diagnostic coverage plan | Architecture FMEA; safety DEC |
| 3 | Component FMEA for L2/L3 boards; watchdog, brown-out, defined power-up/down state; full coding standard + static analysis for safety code; second-person code review; safe-state behaviour in the state machine | FMEA (design); review records |
| 4 | Safety alerts with defined operator response; no safety decision depends on the HMI or telemetry link | — |
| 5 | Separate protected branch (or separate source) for safety loads; behaviour on brown-out; switch and interlock wiring per rules | Safety branches in the calc memo |
| 6 | Every safety requirement tested; fault injection for each hazard's causes; L3 test to failure; tests repeated on every release touching safety code | Safety test records |
| 7 | Safety summary (light safety case); operating and inspection procedures; safety lessons | Safety summary |

## Tools

With the `edf` MCP server: `safety_level` computes the level from the team's S/E/C judgements;
`safety_audit` lists hazard-log gaps (missing goal, safe state, requirements, tests, levels below
the table, safety requirements without test or hazard, missing reviewer). A clean audit means *no
gaps found by counting* — never "safe".

## Workflow with the team

1. Run method §1–§3 with the people who know the system (operators, pilots, the subsystem owner).
   Ask, do not assume: severity and controllability are judgements the team must own.
2. Keep the **hazard log** as the single list; every hazard ends with a measure, a requirement and a
   test — or an explicit, reviewed justification.
3. At each phase review, add the safety checklist from method §7 and ask for the safety reviewer.
4. Before the competition, produce the **safety summary** for the reviewer and the inspectors.
