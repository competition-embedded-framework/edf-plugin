---
name: edf-phase7-documentation
description: Phase 7 of the Embedded Design Framework — close the development cycle and prepare the next one. Use when a competition team needs an artifact inventory and configuration audits, a cycle baseline (tagged release), repository organisation, a task-oriented technical manual, an onboarding guide for new members, lessons learned, a handover between generations, or a transmissibility test to check whether someone new can work from the documents alone.
---

# Phase 7 — Technical documentation and cycle handover

Most content already exists (progressive documentation). This phase **checks, organises and
completes** it for two audiences: whoever operates and maintains the system, and whoever continues
its development next cycle. Documents carry explicit knowledge; the onboarding guide and handover
activities pass on part of the tacit knowledge. Shared rules:
`../edf-start/references/framework-base.md`.

Work in the team's `phase7-documentation/`. Templates: `../../templates/phase7/` and
`../../templates/records/LL.md`.

**Inputs:** artifacts of all phases, traceability matrix with results, NC and DEC records.
**Outputs:** cycle baseline; organised repository; technical manual; onboarding guide; lessons
learned; documentation evaluation (transmissibility test) report.

## Steps

1. **Inventory and baseline.** List every artifact: ID, version, status, location, owner, type
   (specification, description, plan, procedure, report, record — ISO/IEC/IEEE 15289) and main
   audience. Then two **configuration audits**: *functional* — verification results match the
   specifications (traceability matrix vs validation report); *physical* — the built system matches
   its drawings, BOM, code and manuals (vehicle vs schematic, BOM, wire list, flashed firmware version).
   Fix divergences, then define the **baseline**: the set of versions describing the delivered
   system, with a unique name (e.g. "System 2026 v1.0"), **tagged in the repository**.
2. **Repository.** Folders that mirror the phases; a root README saying what the system is, where
   each artifact is and **where to start**; each document editable + PDF; obsolete files marked or
   moved to a history folder; prefer standard exchange formats.
3. **Technical manual** (ISO/IEC/IEEE 26514), organised by **tasks** the reader must perform, for
   people who install, operate, maintain and diagnose without knowing the design: 1 overview (purpose,
   summary architecture, module positions — from DAT); 2 specifications (**verified** values — DPR +
   validation report); 3 installation (fixing, connections, harness routing, with figures — DAT, wire
   list); 4 operation (power on, check, start/stop a session, download data — Phase 4); 5 maintenance
   and calibration (Phases 3, 6); 6 **troubleshooting** as symptom → probable cause → action (NC
   records, fault-injection tests); 7 references (artifact list with ID and version). Numbered steps,
   **checked by a member who did not write them, executing them on the real system**.
4. **Onboarding guide**, from first contact to contributing, by Bauer's four levels: *compliance* —
   repo and tool access, lab and rulebook safety, folder layout; *clarification* — the newcomer's role,
   project state (baseline, open NCs, next steps), reading path DPR → DAT → manual → traceability
   matrix; *culture* — phases, transition criteria, phase review, coding standard, decision records;
   *connection* — current owners, **alumni willing to help**, advisor, suppliers, other subsystems.
   Include **hands-on activities** (build and flash the firmware, open the schematic, find a requirement
   in the matrix, repeat a bench test from its procedure) — they turn reading into experience and test
   the documentation.
5. **Lessons learned and handover.** LL records (template `LL.md`): ID; context (phase, artifact,
   date); what happened; cause; recommendation; where to apply (phase, artifact or REQ to change);
   origin (NC, DEC with false premise, closing meeting). Sources: NCs, DECs whose premises proved
   false, process difficulties (delays, rework). Lessons and **measured data** (vibration and
   temperature at mounting points, real consumption, radio performance) become **Phase 1 inputs of the
   next cycle**. Plan the handover **before people leave**: a handover meeting using the onboarding
   guide and baseline as script, and an **overlap period** where the newcomer does a real task
   alongside the leaver.
6. **Transmissibility test.** A member who did not take part performs tasks **with the documents
   only** — find the justification of a requirement, identify the firmware version used in a test,
   locate a circuit in the vehicle by the wire list, repeat a bench test. Record tasks completed, time,
   and questions that needed help; each question points to a passage to improve. These are the RF1
   indicators.

## Closing criterion (checklist for `edf-phase-review`)

- [ ] Baseline defined and tagged in the repository
- [ ] Technical manual and onboarding guide reviewed **and tested** by members who did not write them
- [ ] Lessons learned recorded, each with where to apply it
- [ ] Final traceability matrix complete
- [ ] Transmissibility test done and its findings fed back into the documents
- [ ] `edf.yaml` updated with the baseline and the inputs for the next cycle

## Safety module

If `safety_module.enabled` is true in `edf.yaml`, also apply `../edf-safety/SKILL.md` for this
phase: safety summary (method §8) for the safety reviewer and the inspectors, operating and arming procedures in the manual, safety lessons learned.
