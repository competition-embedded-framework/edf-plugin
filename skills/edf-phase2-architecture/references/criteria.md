# Suggested criteria for architecture alternatives (thesis Quadro 18)

The team may change criteria and scales — record the change in the DEC. Weights by pairwise
comparison, as in Phase 1. Procedure follows NASA technical decision analysis: define criteria,
identify alternatives, analyse, select.

| Criterion | 3 (high) | 2 (medium) | 1 (low) |
|---|---|---|---|
| Performance | Meets rate, latency and storage requirements with margin | Meets without margin | Meets partially |
| Robustness | Modules in milder sectors, few exposed connections, one module's failure does not lose the other functions | Intermediate | Modules in severe sectors, many exposed connections, one failure stops several functions |
| Integration | Few nodes and interfaces; debugging with available tools | Moderate | Many nodes and interfaces; hard to debug |
| Maintenance and transmissibility | Technologies known to the team or well documented | Partial documentation | Poorly documented or depends on one member |
| Cost | Within budget with slack | Within budget, no slack | Over budget |
| Schedule and supply | Parts available and compatible with schedule | Tight | Supply delay risk |

After scoring, repeat with **equal weights**. If the ranking changes, the decision depends on the
weights and the DEC must explain why the adopted weights represent the team's priorities.

Smaller later decisions (e.g. two protocols for one interface) may be judgement calls recorded in
the short DEC format.
