# TSA 05 TSR land base reconstruction

Cranbrook TSA reconstruction from the 2017 AAC rationale base case.

## Official benchmarks

- Total TSA area: **1,484,998 ha**
- Crown forest management land base: **782,474 ha**
- Current timber harvesting land base: **351,773 ha**
- Long-term THLB: **328,329 ha** (reference only)

## Reconstructed result

- GLB input: **1,484,998 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **782,474 ha**
- Reconstructed current THLB: **351,773 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 702,524 ha to the CFMLB; 430,701 ha to the current THLB.

The current THLB is 13 percent smaller than the 2005 review (416,196 ha),
mainly due to operability, terrain, and problem forest type assumptions. The
rationale notes about 0.4 percent of the THLB was incorrectly included non-Crown
area; the published base case is retained with that caveat.

The model universe is the existing compiled-full Cranbrook
management-land-base model (958,787.49 ha) with proportional TSR retention:

```text
RETENTION = 1 - 351,773 / 958,787.49 = 0.63311
```

so WS4 reports exactly 351,773 ha managed.

## Rebuilt model universe

- 155,103 stands
- AFLB **958,787.49 ha**
- THLB **351,773 ha**
- NTHLB **607,014.49 ha**
- THLB share **36.69%**
- 39 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **351,773 ha**
- NTHLB: **607,014.49 ha**
- 100-year harvest: **80,812,970.309 m³**
- Harvest target: **808,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2015 AAC rationale (`05tsra_2017.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-05/metadata/tsa05_thlb_reconstructed.audit.json`
- `tsr/tsa-05/metadata/tsa05_thlb_reconstructed.benchmark.json`
- `tsa-05/provenance/model_universe_summary.json`
