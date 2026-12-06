# Technical budgets (thesis section 5.3.5)

Each budget starts from a DPR requirement, is split among the blocks that consume the resource, and
records the remaining margin.

| Budget | How | Compared with |
|---|---|---|
| Energy | Estimated current of each module | Limit set for Phase 5 (DPR power section) |
| Data | Bit rate of each bus and of the telemetry link, from the data dictionary, with room for future messages | Capacity of the medium (e.g. CAN bit rate incl. stuffing and overhead) |
| Storage | M = (Σ_i b_i · f_i) · T_max · (1 + m) | Memory on board |
| Time | Max latency measurement → driver or crew, split into acquisition, processing, transmission, display | DPR latency requirement |
| Radio range | Link budget: Tx power + antenna gains − propagation losses vs receiver sensitivity; confirm in a field test. Cellular: replace by measured coverage along the track | DPR range requirement |

Storage equation: b_i = bytes per sample of variable i in the logging format; f_i = its sampling
rate; T_max = longest session; m = margin for headers, timestamps and future scope. Without data on
the format, start with **m = 50 %** (an arbitrary value with no normative basis), replaced by the
real overhead as soon as it is known.

**Margins.** A merely positive margin accepts estimates that can still grow when parts are chosen
and measured. At the end of Phase 2 use **about 20 %** for estimated values (NASA flight-system
design standard, 2025, Table 1.06-1); the required margin shrinks as Phases 3 and 5 replace
estimates by measurements.

Values allocated to each module become **derived requirements** with the parent's ID plus a suffix
(e.g. REQ-020.1 = max current of the telemetry module), verified in Phases 3–6.
