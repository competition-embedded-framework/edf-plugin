# DPR — Prerequisites Document — [system name]

Version 0.1 · [date] · Author: [ ] · Reviewer: [ ]

Purpose: characterise the system **before any design decision** — what it must do, how well, under
which conditions. Contract between Phase 1 and the following phases: every architecture and design
decision must be justified against this document. No component, architecture or protocol is chosen
here; intended solutions go to a DEC as premises.

**Inputs used:** rulebook [name, version read, version current]; users consulted [driver, subsystem
owners, crew]; existing modules [list]; previous cycle material [list or "none"].

## 1. Selected variables

### 1.1 Criteria weights (pairwise; row total +1; circularity checked)

| | SD | AP | VI | DE | CO | Total (+1) | Weight % |
|---|---|---|---|---|---|---|---|
| SD | – | | | | | | |
| AP | | – | | | | | |
| VI | | | – | | | | |
| DE | | | | – | | | |
| CO | | | | | – | | |

Who judged, when, and pairs revisited for circularity:

### 1.2 Candidates and scores (scale defined beforehand)

| Variable | Subsystem | Unit | Preliminary justification | SD | AP | VI | DE | CO | Weighted score |
|---|---|---|---|---|---|---|---|---|---|

### 1.3 Threshold and sensitivity

Threshold adopted: __ — justification: __ . Variables that enter/leave with nearby thresholds: __ .
Recomputed with equal weights — variables that change side: __ .

## 2. Variable parameters

| Variable and subsystem | Method (1–4) | Source or reasoning | Min. accuracy | Min. sampling rate (Hz, highest frequency used) | Status and revision condition |
|---|---|---|---|---|---|

### 2.1 Criticality ranking (pairwise: whose loss hurts more)

| | V1 | V2 | V3 | … | Total |
|---|---|---|---|---|---|

Ranking: 1. __ 2. __ …

## 3. Mission profile

| Item | Value | Source / status |
|---|---|---|
| Seasons the system must last | | |
| Events per season; sessions per event | | |
| Hours of racing / testing per season | | |
| Longest session T_max | | |
| Power cycles per event | | |
| Storage and transport | | |

Functional loads (mechanical operation, electrical, emitted radiation, usage): each branch → REQ or
"not applicable" with reason.

## 4. Robustness matrix

| Sector / module | Electrical | Mechanical | Temperature | Climatic | Chemical | IP | Mass class | Designation |
|---|---|---|---|---|---|---|---|---|

Reference standard and edition: __ . Team-defined (Z) levels and how they will be confirmed: __ .

## 5. Transmission and storage

Local logging (all variables, rates, T_max, no loss); real-time variables with update interval;
range; latency; power-cut behaviour; data access after session; max message loss; stale-data
indication; absolute time; synchronism tolerance; data destination, session context, copy rule and
retention.

## 6. Power

| Sector / element | Normal current | Peak (and duration) | Source / status |
|---|---|---|---|

Nominal voltage and range: __ . Autonomy (longest scenario without recharge): __ . Battery over its
life (capacity, end-of-life state of health, cycles, storage): __ . Protections with non-operation
and operation thresholds: __ .

## 7. User interface

Driver/pilot/operator: variables shown, presentation, refresh, character angular height, panel
position and area, alerts (each with its defined response). Crew: variables, update interval of each
critical one, visualisation. **Validated with:** [users, date].

## 8. Regulatory compliance

| Source (document, version read/current, item) | Rule (summary) | Derived requirement | How met / verified | Status |
|---|---|---|---|---|

Conflicts found and DECs: __ . Last re-check after a new REQ: [date].

## 9. Requirements

Index by family: acquisition (REQ-…), logging (…), telemetry (…), interface (…), power (…),
robustness (…), regulatory (…).

| ID | Title (≤ 5 words) | Family | Safety level (QM, L1–L3, only with the safety module) | Statement ("shall", quantity, value, unit) | Type | Origin | Justification | Priority | Verification method (for tests: start instant, statistic, repetitions, ambient) | Status | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|

## 10. Version history

| Version | Date | Author | Reviewer | Changes |
|---|---|---|---|---|
| 0.1 | | | | First draft |
