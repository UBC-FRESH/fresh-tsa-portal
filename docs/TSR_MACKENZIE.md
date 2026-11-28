# TSA 16 TSR land base reconstruction

Mackenzie TSA reconstruction from the 2014 AAC rationale aggregate land base.

## Official benchmarks

- TSA boundary: **6,410,665 ha**
- Crown forest land base / AFLB: **3,312,997 ha**
- Timber harvesting land base: **1,500,726 ha**

## Reconstructed result

- GLB input: **6,410,665 ha** (reviewed TSA-boundary GLB)
- Reconstructed Crown forest / AFLB: **3,312,997 ha**
- Reconstructed THLB: **1,500,726 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 3,097,668 ha to the Crown forest land base; 1,812,271 ha to THLB.

The 2012 TSR does not publish a net-area table for each factor. The rationale
gives the Crown forest and THLB aggregates, so the recipe uses two explicit
aggregate deductions.

The raw VRI geometry is not tractable in the aspatial lane. The audit uses a
reviewed TSA-boundary GLB. The model universe is the existing compiled-full
Mackenzie management-land-base model (2,807,261.15 ha) with proportional TSR
retention:

```text
RETENTION = 1 - 1,500,726 / 2,807,261.152 = 0.46541
```

so WS4 reports exactly 1,500,726 ha managed.

## Rebuilt model universe

- 364,834 stands
- AFLB **2,807,261.15 ha**
- THLB **1,500,726 ha**
- NTHLB **1,306,535.15 ha**
- THLB share **53.46%**
- 45 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **1,500,726 ha**
- NTHLB: **1,306,535.15 ha**
- 100-year harvest: **232,526,168.194 m³**
- Harvest target: **2,321,476 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2012 AAC rationale (`16tsra14.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-16/metadata/tsa16_thlb_reconstructed.audit.json`
- `tsr/tsa-16/metadata/tsa16_thlb_reconstructed.benchmark.json`
- `tsa-16/provenance/model_universe_summary.json`
