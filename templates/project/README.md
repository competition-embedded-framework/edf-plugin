# [System name] — [Team], cycle [YYYY]

What this system is, in two sentences: what it measures or does, and for whom.

**Start here:** read [`edf.yaml`](edf.yaml) for the project's state, then follow the reading path
in [`phase7-documentation/onboarding.md`](phase7-documentation/onboarding.md) (once it exists):
DPR → DAT → technical manual → traceability matrix.

This project follows the **Embedded Design Framework** for student competition teams: seven phases tied
by transition criteria and a traceability matrix. Every requirement, decision, test and
nonconformity has a permanent ID (REQ, FUN, MOD, INT, DEC, TST, NC, LL).

| Folder | Phase | Main artifacts |
|---|---|---|
| `edf/` | — | `profile.yaml` (category hints) |
| `phase1-prerequisites/` | 1 | DPR (Prerequisites Document) |
| `phase2-architecture/` | 2 | DAT (Architecture and Topology Document), interfaces, data dictionary |
| `phase3-hardware-firmware/` | 3 | per module: BOM, schematic, fabrication files, bring-up log, firmware, verification |
| `phase4-software-hmi/` | 4 | scenarios, HMI, receiving software, data format spec, evaluation |
| `phase5-power/` | 5 | load inventory, electrical diagram, wire list, calculation memo |
| `phase6-validation/` | 6 | DVP&R, procedures, test records, validation report |
| `phase7-documentation/` | 7 | technical manual, onboarding guide, baseline, transmissibility test |
| `records/` | all | DEC (decisions), NC (nonconformities), LL (lessons learned) |
| `reviews/` | all | phase review records |
| `trace/` | all | traceability matrix |
| `safety/` | all | only with the safety module: hazard log, FMEA, safety summary |
| `data/` | 3–6 | raw test data — never edited |
| `_history/` | — | obsolete files, kept for the record |

Versions: 0.x drafts; 1.0 approved at the phase review; 1.1, 1.2… later changes recorded in each
document's history.
