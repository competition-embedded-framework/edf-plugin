# Framework base — rules every phase follows

Source: Chapter 5.1 of the thesis *Desenvolvimento e aplicação de um framework de projeto para
sistemas eletrônicos embarcados em veículos de competição* (Poli-USP, 2026). This file is the
condensed version the skills rely on.

## Scope

The framework covers the **low-voltage electronic systems** of what a student competition team
builds to compete (a car, a drone, a rocket, a robot):
instrumentation, data acquisition and logging, telemetry, interfaces with the driver/pilot/operator
and with the support crew, and the power distribution that feeds them.

**Outside the base framework:** high-voltage traction systems, and **functions whose failure can
hurt someone or destroy the vehicle** (ISO 26262 / IEC 61508 territory) — for a drone the flight
controller and failsafes, for a rocket ignition, arming and recovery deployment, for a robot the
motion controller and emergency stop, for a car the shutdown circuit and anything acting on brakes
or throttle. With the base framework alone, document only the *interfaces* with those systems.

**Optional safety module** (`edf-safety`): a team may bring safety-critical low-voltage systems into
scope by enabling it in `edf.yaml`. It adds hazard analysis, integrity levels (L1–L3), safe states,
independence, stricter verification and a recommended safety reviewer to the same seven
phases. It is an extension **not evaluated in the thesis**, not compliance with any safety standard,
and the rulebook prevails. High-voltage traction stays outside in all cases.

## The central requirement: transmissibility

A new member must be able to understand what was done, why each decision was taken and what comes
next **without asking the people who did it**. Every artifact is written for someone who was not in
the room. Documents are the main strategy (codification); person-to-person contact (paired reviews,
overlap between generations, alumni) is the support.

## Seven phases

| # | Phase | Main inputs | Minimum outputs (transition artifacts) |
|---|---|---|---|
| 1 | Prerequisites | Category rules; needs of vehicle and users; existing modules; lessons from previous cycles | **DPR** (Prerequisites Document) v1.0; traceability matrix v0.1 |
| 2 | Architecture and topology | DPR | **DAT** (Architecture and Topology Document) with interface table and data dictionary; DECs |
| 3 | Hardware and firmware | DAT; DPR | BOM; schematics; fabrication files; bring-up log; versioned source; module verification report |
| 4 | Software and HMI | DAT (data dictionary); DPR (interface requirements) | Driver HMI; receiving software and remote dashboard; data format spec; user evaluation report |
| 5 | Power | DAT; DPR; consumption measured in Phase 3; rules | Electrical diagram; wire and connector list; calculation memo; harness verification record |
| 6 | Validation | DPR; traceability matrix; integrated system | **DVP&R** (plan and report); test and NC records; traceability matrix with results |
| 7 | Technical documentation | Artifacts of all phases | Technical manual; onboarding guide; lessons learned; cycle baseline |

Phases 3, 4 and 5 may run in parallel **once the Phase 2 interfaces are approved**. Phases 3 and 4
in parallel specifically require the **data dictionary** approved — it is the contract between
firmware and software.

## Transition criteria (decision gates)

A phase is closed only when its minimum artifacts exist and pass a **phase review**. Work may start
on the next phase under deadline pressure, but decisions taken that way are registered as
**provisional** and revisited once the earlier phase closes.

Requirements discovered in later phases are expected: they enter the DPR through the version rule,
with the phase that revealed them recorded as origin, and the traceability matrix is updated before
the current phase's review.

## Four cross-cutting principles

1. **Traceability** — every requirement has at least one verification criterion and every test
   points back to the requirement that justifies it.
2. **Configuration management** — artifacts are versioned, so you can tell which DPR version goes
   with which schematic and which firmware.
3. **Progressive documentation** — documents are written during the work, short, close to what they
   describe, and updated at **project events** (phase reviews, NCs, decisions), not by calendar.
4. **Transmissibility** — outputs are understandable by someone who did not write them; cite the
   requirements that motivated each decision.

## Identifiers (never changed, never reused, even if the item is deleted)

| Prefix | Item | Created in | Example |
|---|---|---|---|
| REQ | Requirement (derived: suffix) | 1 (derived: 2–5) | REQ-012; REQ-012.1 |
| FUN | Function of the functional architecture | 2 | FUN-03 |
| MOD | Physical module (node) | 2 | MOD-02 |
| INT | Interface between modules or with vehicle/users | 2 | INT-05 |
| DEC | Design decision record | any | DEC-007 |
| TST | Test or test case | 3–6 | TST-021 |
| NC | Nonconformity | 3–6 | NC-004 |
| LL | Lesson learned | any (consolidated in 7) | LL-010 |

In prose, cite content then ID: "the 2 s maximum delay (REQ-018)". In tables, ID plus short title.

## Versions

- **0.x** — drafts.
- **1.0** — baseline approved at the transition criterion.
- **1.1, 1.2…** — later changes, recorded in the document's own history.

## Traceability matrix columns (filled progressively)

| Column | Content | Phase |
|---|---|---|
| Requirement | ID, short statement, version | 1 |
| Origin | DPR section, rule item or user | 1 |
| Planned method | Inspection, analysis, demonstration or test | 1 |
| Allocation | FUN, MOD, INT | 2 |
| Design item | Schematic sheet, component, code file, power branch | 3, 4, 5 |
| Verification | TST, result, evidence reference | 3–6 |
| Status | Passed; failed with open NC; not tested with justification | 6 |

## Decision record (DEC)

Decisions that affect more than one artifact or are hard to reverse get a short record: ID and
title; status (proposed, provisional, approved, superseded by DEC-x — *proposed* when the
assistant drafted it, until a person of the team approves it); question and REQs involved;
alternatives, including discarded ones; criteria and analysis (weights and scores, or the argument
in a judgement call); decision and justification; **premises** (if false, revisit); implications
(artifacts and phases affected); proposed by, approved by, date. Formal, informal and judgement decisions
are all accepted — all of them leave a record, even a few lines long.

## Phase review

Conducted by the team at the end of each phase. The reviewer applies the phase checklist and
inspects each artifact against its minimum structure. Result: approved, approved with pending items
(each with owner and deadline), or not approved. Central question: *can someone who did not do this
work understand it?* **Recommended:** a reviewer who did not produce the artifacts — another member,
another subsystem, the faculty advisor. **When that is not practical**, the authors review their own
work: the record says *self-review*, lists the criteria without evidence, and the choice is noted
in the tailoring DEC. Either way, a person decides — never the assistant.

## Tailoring: formality proportional to reach in time

Artifacts that cross the cycle handover (read by people not yet on the team) are the **core** and
are never omitted, only reduced. Internal elements may be simplified. Every tailoring decision is a
DEC at the opening of the cycle or phase, stating the circumstance (team size, deadline, missing
test equipment).

| Phase | Core (never omit) | Tailorable (record in a DEC) |
|---|---|---|
| 1 | Requirements with origin, justification and verification method; regulatory compliance list; traceability matrix v0.1 | Number of criteria and candidate variables; criticality as high/medium/low instead of pairwise; short mission profile |
| 2 | Requirement allocation; interface table; data dictionary; architecture DEC | Judgement decision when only one alternative is viable; budgets only for resources with small margin |
| 3 | BOM with traceability; versioned schematic and fabrication files; bring-up log; versioned code with README | Commercial module vs own board; extent of unit tests; subset of coding standard |
| 4 | Data format spec; install README; user evaluation | One user only, scope recorded; paper or tool prototype; SUS or observation only |
| 5 | Rule items; calculation memo; wire list | Detail of the electrical diagram; endurance test on bench or track |
| 6 | DVP&R with result or justification per requirement; tests of critical requirements; NC records | Modules validated this cycle; robustness tests chosen by risk; test to failure; sample count |
| 7 | Baseline; onboarding guide; lessons learned; transmissibility test | Extent of the manual; repository layout |

The scope of the cycle itself can be tailored: Phases 1–2 for the whole system, implementation for
only some modules — the opening DEC says which ones go to validation.

## Evaluating the framework (optional, for teams that want evidence)

| Requirement | Question | Indicators | Source |
|---|---|---|---|
| RF1 Transmissibility | Can someone who did not take part find justifications and do tasks with the documents alone? | Share of tasks done without help; time per task; help requests | Transmissibility test (Phase 7) |
| RF2 Reproducibility | Are the templates enough to run the phases? | Share of artifacts approved at first review; pending items per artifact | Phase review records |
| RF3 Completeness | Was the system verified against every requirement, defects found before the track? | Share of requirements verified; critical ones passed; requirements without allocation or test; NCs per level | Traceability matrix; DVP&R; NCs |
| RF4 Simplicity | What does the process cost and where does it delay the project? | Hours per phase and share spent documenting; delay of each transition; requirement changes after baseline | Hours log; schedule; DPR history |
