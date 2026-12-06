---
name: edf-phase-review
description: Run the phase review (transition criterion / decision gate) of the Embedded Design Framework, or audit the traceability matrix. Use when a competition team wants to close a phase, check whether an artifact (DPR, DAT, BOM, DVP&R, manual...) is complete, find requirements without allocation, design item or test, record a review result with pending items, or verify that someone who did not do the work can understand it.
---

# Phase review and traceability audit

The transition criterion of each phase is checked in a **short review**, done by a member **who did
not produce the artifacts**, together with the author. Shared rules:
`../edf-start/references/framework-base.md`.

## Your role

You **prepare** the review: you run the checklist, inspect each artifact against its minimum
structure and list the findings with evidence (file and line/section). The **decision** — approved,
approved with pending items, not approved — belongs to the human reviewer. Say so, and never record a
review as approved on your own.

Ask who the reviewer is. **Recommend** someone who did not write the artifacts (another member,
another subsystem, the advisor): fresh eyes catch what the authors no longer see. It is not
mandatory: if the team prefers or has nobody else, the authors review it themselves — record it as
**self-review**, list the criteria without evidence, and check the choice is in the tailoring DEC.

**Safety artifacts** (when `safety_module.enabled` is true): add the checklist of
`../edf-safety/references/method.md` §7. Ask for the safety reviewer named in `edf.yaml` (if the
team chose self-review, say again what an outside look would add for L2/L3). No pending items on
safety requirements, and no NC on an L2/L3 requirement accepted by DEC.

## Procedure

1. Identify the phase and the artifact versions under review (read `edf.yaml`).
2. Load the phase checklist from its skill:
   - Phase 1: `../edf-phase1-prerequisites/SKILL.md` (DPR table)
   - Phase 2: `../edf-phase2-architecture/SKILL.md` (DAT table)
   - Phase 3: `../edf-phase3-hardware-firmware/references/checklists.md`
   - Phase 4: `../edf-phase4-software-hmi/SKILL.md`
   - Phase 5: `../edf-phase5-power/SKILL.md`
   - Phase 6: `../edf-phase6-validation/SKILL.md`
   - Phase 7: `../edf-phase7-documentation/SKILL.md`
3. Check the **tailoring DEC**: an item missing because it was tailored out is fine *if* the DEC
   says so and it is not a core item. A core item can be reduced, never omitted. List every DEC of
   the phase still **proposed** or **provisional** (especially those drafted by the assistant):
   each one is a pending item until a person approves, changes or supersedes it.
4. Run the **traceability audit** (below).
5. Apply the **transmissibility question** to each artifact: could someone who was not there
   understand why each decision was taken, from the document alone? Point to the passages that fail.
6. Write the review record with the template `../../templates/reviews/phase-review.md`: phase,
   artifacts and versions, reviewer, author, each criterion with evidence or finding, pending items
   **each with owner and deadline**, and an empty result field for the reviewer to fill.
7. After the reviewer's decision: bump the approved documents to v1.0 (or next minor), update
   `edf.yaml`, and turn provisional DECs from this phase into approved or superseded.
8. **Status report:** run `render_report` (in the user's language; without the MCP tools, the
   CLI `python -m edf_mcp.cli report` as in `edf-start` §3) and cite
   `reports/edf-status.html` in the review record, so the reviewer and the team see the phase
   timeline, indicators and matrix at a glance (Ctrl+P saves it as PDF). Without the tool, end the
   review with the visual summary described in `edf-start` §4.

## With the MCP tools

If the `edf` tools are available — or their CLI, `python -m edf_mcp.cli gate|audit` (see
`edf-start` §3) — run `check_transition` (phase) and `trace_audit` first and build
the review record from their output — `ok`/`missing`/`fail` items are facts, `manual` items are the
ones you inspect and the reviewer judges. With the safety module, also `safety_audit`. Never turn a
clean tool result into "approved": the tools do not read for meaning.

## Traceability audit

Read the matrix (`trace/traceability.csv`) and the artifacts. Report, by ID:

- REQs without **origin** or without **planned method** (Phase 1)
- REQs without **allocation** to FUN/MOD/INT; FUNs with no REQ (Phase 2)
- REQs allocated to built modules without **design item** (Phases 3–5)
- REQs without **verification** (TST) or **status** (Phase 6); TSTs that point to no REQ
- IDs that were **reused or renumbered** (never allowed), derived REQs without parent
- References to IDs that do not exist in any artifact
- NCs open on critical requirements (block the transition)
- Documents whose version in the matrix differs from the file's current version

Give counts (e.g. "42 REQs, 3 without test: REQ-014, REQ-027, REQ-031") — the same numbers feed the
RF3 indicators.
