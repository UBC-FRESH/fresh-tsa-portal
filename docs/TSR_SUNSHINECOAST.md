# TSA 39 TSR land base reconstruction

Sunshine Coast TSA reconstruction from the 2012 AAC rationale long-term land base.

## Official benchmarks

- Total TSA area: **1,560,926 ha**
- Productive Crown forest land base: **425,863 ha**
- Long-term timber harvesting land base: **222,894 ha**

## Reconstructed result

- GLB input: **1,560,926 ha** (reviewed TSA-boundary GLB)
- Reconstructed productive Crown forest / AFLB: **425,863 ha**
- Reconstructed long-term THLB: **222,894 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 1,135,063 ha to the productive Crown forest land base; 202,969 ha to the long-term THLB.

The TSR analysis area is 1,560,926 ha. The administrative FADM boundary in this
instance is larger because the layer includes multiple boundary versions.

The model universe is the existing compiled-full Sunshine Coast
management-land-base model (640,429.86 ha) with proportional TSR retention:

```text
RETENTION = 1 - 222,894 / 640,429.86 = 0.65196
```

so WS4 reports exactly 222,894 ha managed.

## Rebuilt model universe

- 91,119 stands
- AFLB **640,429.86 ha**
- THLB **222,894 ha**
- NTHLB **417,535.86 ha**
- THLB share **34.80%**
- 30 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **222,894 ha**
- NTHLB: **417,535.86 ha**
- 100-year harvest: **105,040,992.32 m³**
- Harvest target: **1,050,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2012 AAC rationale (`39tsra12.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-39/metadata/tsa39_thlb_reconstructed.audit.json`
- `tsr/tsa-39/metadata/tsa39_thlb_reconstructed.benchmark.json`
- `tsa-39/provenance/model_universe_summary.json`
