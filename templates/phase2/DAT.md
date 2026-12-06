# DAT — Architecture and Topology Document — [system name]

Version 0.1 · [date] · Author: [ ] · Reviewer: [ ] · Based on DPR v[ ]

Each section answers a different concern; together they describe the system without needing
schematics or code.

## 1. Context and boundary

Energy source decision (own / shared / from another system) and why: __ .
Context diagram: [figure]. External elements:

| Element | Exchanges (energy, signal, information) | Interface(s) |
|---|---|---|

Equipment imposed by the organisers: __ .

## 2. Functional architecture

| FUN | Function (what, not how) | Inputs / outputs (flows) | REQs allocated |
|---|---|---|---|

Requirements without function: none / list. Functions without requirement: none / justified.

## 3. Alternatives and decision

Morphological matrix (rows = functions, columns = solutions); rows defining alternatives vs rows
decided separately (short DECs).

| Alternative | Description | Modules and sectors | Eliminated by mandatory REQ? |
|---|---|---|---|

Weighted matrix (criteria, pairwise weights, scores 1–3) and equal-weights check → **DEC-…**.

## 4. Physical architecture and topology

| MOD | Functions | Sector | Inherited robustness designation | Distances / harness notes |
|---|---|---|---|---|

Topology diagram: [figure]. Power architecture (source, main protection, switches, branches, local
regulation): [block diagram].

## 5. Interfaces

Interface table: `interfaces.csv`. Data dictionary (per quantity): `data-dictionary.csv` (or a DBC
for CAN). Time base: reference module, sync method, tolerance met, absolute time source at boot.

## 6. Technical budgets

| Budget | Requirement | Allocation per module | Total | Capacity | Margin | Maturity (estimate / datasheet / measured) |
|---|---|---|---|---|---|---|
| Energy | | | | | | |
| Data (per bus / link) | | | | | | |
| Storage M = (Σ b·f)·T_max·(1+m) | | | | | | |
| Latency | | | | | | |
| Radio range / coverage | | | | | | |

Derived requirements created: REQ-…​.1 …

## 7. Risks and pending items

| Item | Type (risk / provisional decision) | Owner | Deadline |
|---|---|---|---|

## 8. Traceability

Matrix updated with FUN, MOD, INT for every REQ: [link to `trace/traceability.csv`].

## Version history

| Version | Date | Author | Reviewer | Changes |
|---|---|---|---|---|
