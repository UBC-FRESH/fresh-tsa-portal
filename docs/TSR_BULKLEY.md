# TSA 03 TSR land base reconstruction

Bulkley TSA reconstruction from the 2014 AAC rationale aggregate land base.

## Official benchmarks

- Total TSA area: **762,734 ha**
- Crown forest land base: **500,034 ha**
- Current timber harvesting land base: **283,510 ha**
- Long-term THLB: **274,970 ha**

## Reconstructed result

- GLB input: **762,734 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **500,034 ha**
- Reconstructed current THLB: **283,510 ha**
- Delta: **0 ha (0.00%)**
- Long-term THLB reference: **274,970 ha**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 262,700 ha to the CFLB; 216,524 ha to the current THLB.

The 8,540 ha future reduction to the 274,970 ha long-term THLB is retained as
a reference target, not applied to the current model.

The model universe is the existing compiled-full Bulkley
management-land-base model (493,930.44 ha) with proportional TSR retention:

```text
RETENTION = 1 - 283,510 / 493,930.441 = 0.42601
```

so WS4 reports exactly 283,510 ha managed.

## Rebuilt model universe

- 73,355 stands
- AFLB **493,930.44 ha**
- THLB **283,510 ha**
- NTHLB **210,420.44 ha**
- THLB share **57.40%**
- 20 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **283,510 ha**
- NTHLB: **210,420.44 ha**
- 100-year harvest: **83,402,094.148 m³**
- Harvest target: **833,268 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2011 AAC rationale (`03tsra14.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-03/metadata/tsa03_thlb_reconstructed.audit.json`
- `tsr/tsa-03/metadata/tsa03_thlb_reconstructed.benchmark.json`
- `tsa-03/provenance/model_universe_summary.json`
