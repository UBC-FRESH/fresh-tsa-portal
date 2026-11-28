# TSA 41 TSR land base reconstruction

Dawson Creek TSA reconstruction from the 2014 AAC rationale aggregate land base.

## Official benchmarks

- Total TSA area: **2,989,932 ha**
- Crown forest land base: **1,598,263 ha**
- Current timber harvesting land base: **758,335 ha**
- Long-term THLB: **634,715 ha**

## Reconstructed result

- GLB input: **2,989,932 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **1,598,263 ha**
- Reconstructed current THLB: **758,335 ha**
- Delta: **0 ha (0.00%)**
- Long-term THLB reference: **634,715 ha**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 1,391,669 ha to the CFLB; 839,928 ha to the current THLB.

The 123,620 ha future ALR/land-use reduction to the 634,715 ha long-term THLB
is retained as a reference target, not applied to the current model.

The model universe is the existing compiled-full Dawson Creek
management-land-base model (1,953,944.8 ha) with proportional TSR retention:

```text
RETENTION = 1 - 758,335 / 1,953,944.795 = 0.61190
```

so WS4 reports exactly 758,335 ha managed.

## Rebuilt model universe

- 199,120 stands
- AFLB **1,953,944.8 ha**
- THLB **758,335 ha**
- NTHLB **1,195,609.8 ha**
- THLB share **38.81%**
- 43 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **758,335 ha**
- NTHLB: **1,195,609.8 ha**
- 100-year harvest: **179,220,961.657 m³**
- Harvest target: **1,791,846 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2011 AAC rationale (`41tsra14.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-41/metadata/tsa41_thlb_reconstructed.audit.json`
- `tsr/tsa-41/metadata/tsa41_thlb_reconstructed.benchmark.json`
- `tsa-41/provenance/model_universe_summary.json`
