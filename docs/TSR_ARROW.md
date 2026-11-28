# TSA 01 TSR land base reconstruction

Arrow TSA reconstruction from the 2017 AAC rationale base case.

## Official benchmarks

- Total TSA area: **1,285,631 ha**
- Crown forest management land base: **501,246 ha**
- Current timber harvesting land base: **186,466 ha**
- 2016 discussion-paper THLB: 156,509 ha (pre-decision)

## Reconstructed result

- GLB input: **1,285,631 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **501,246 ha**
- Reconstructed current THLB: **186,466 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 784,385 ha to the CFMLB; 314,780 ha to the current THLB.

The 2016 discussion paper showed pre-decision values of 499,018 ha CFMLB and
156,509 ha THLB. The final 2017 rationale values are used. The base case applies
a five percent netdown reduction to the THLB compared with the discussion-paper
analysis.

The model universe is the existing compiled-full Arrow
management-land-base model (862,372.29 ha) with proportional TSR retention:

```text
RETENTION = 1 - 186,466 / 862,372.291 = 0.78378
```

so WS4 reports exactly 186,466 ha managed.

## Rebuilt model universe

- 99,060 stands
- AFLB **862,372.29 ha**
- THLB **186,466 ha**
- NTHLB **675,906.29 ha**
- THLB share **21.62%**
- 51 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **186,466 ha**
- NTHLB: **675,906.29 ha**
- 100-year harvest: **50,011,921.973 m³**
- Harvest target: **500,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2016 AAC rationale (`arrow_tsa_rationale_2017.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-01/metadata/tsa01_thlb_reconstructed.audit.json`
- `tsr/tsa-01/metadata/tsa01_thlb_reconstructed.benchmark.json`
- `tsa-01/provenance/model_universe_summary.json`
