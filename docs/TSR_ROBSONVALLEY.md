# TSA 17 TSR land base reconstruction

Robson Valley TSA reconstruction from the 2014 AAC rationale base case.

## Official benchmarks

- Total TSA area: **1,458,588 ha**
- Crown forest management land base: **462,280 ha**
- Current base-case THLB: **132,497 ha**
- 2013 discussion-paper THLB: 139,154 ha (pre-decision)

## Reconstructed result

- GLB input: **1,458,588 ha** (reviewed TSA-boundary GLB)
- Reconstructed CMFLB / AFLB: **462,280 ha**
- Reconstructed current THLB: **132,497 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 996,308 ha to the CMFLB; 329,783 ha to the current THLB.

The final AAC rationale base case is 132,497 ha. The earlier 2013 discussion
paper showed 139,154 ha before the decision. The rationale notes the base case
may underestimate THLB by about four percent after considering stand-level
retention and other factors; the published base case is applied.

The model universe is the existing compiled-full Robson Valley
management-land-base model (528,378.44 ha) with proportional TSR retention:

```text
RETENTION = 1 - 132,497 / 528,378.436 = 0.74924
```

so WS4 reports exactly 132,497 ha managed.

## Rebuilt model universe

- 53,375 stands
- AFLB **528,378.44 ha**
- THLB **132,497 ha**
- NTHLB **395,881.44 ha**
- THLB share **25.08%**
- 24 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **132,497 ha**
- NTHLB: **395,881.44 ha**
- 100-year harvest: **33,859,526.829 m³**
- Harvest target: **337,574 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2012 AAC rationale (`17tsra14.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-17/metadata/tsa17_thlb_reconstructed.audit.json`
- `tsr/tsa-17/metadata/tsa17_thlb_reconstructed.benchmark.json`
- `tsa-17/provenance/model_universe_summary.json`
