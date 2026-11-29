# TSA 22 TSR land base reconstruction

Okanagan TSA reconstruction from the 2022 AAC rationale.

## Official benchmarks

- Total TSA area: **2,449,135 ha**
- Crown managed forest land base: **1,505,437 ha**
- Current timber harvesting land base: **760,781 ha**

## Reconstructed result

- GLB input: **2,449,135 ha** (reviewed TSA-boundary GLB)
- Reconstructed CMFLB / AFLB: **1,505,437 ha**
- Reconstructed current THLB: **760,781 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 943,698 ha to the CMFLB; 744,656 ha to the current THLB.

The THLB represents about 31 percent of the total area and about 51 percent of
the CMFLB. The rationale notes small base-case THLB biases (roads, ESAs,
retention) but retains the published base case of 760,781 ha.

The model universe is the existing compiled-full Okanagan
management-land-base model (1,491,060.77 ha) with proportional TSR retention:

```text
RETENTION = 1 - 760,781 / 1,491,060.768 = 0.48977
```

so WS4 reports exactly 760,781 ha managed.

## Rebuilt model universe

- 299,215 stands
- AFLB **1,491,060.77 ha**
- THLB **760,781 ha**
- NTHLB **730,279.77 ha**
- THLB share **51.02%**
- 69 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **760,781 ha**
- NTHLB: **730,279.77 ha**
- 100-year harvest: **246,345,545.079 m³**
- Harvest target: **2,462,800 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2022 AAC rationale (`22tsra_2022.pdf`), land base contributing to timber harvesting.
- TSR 2021 discussion paper (`22ts_tsrdp_2021_Jan.pdf`), land-base classification.
- `tsr/tsa-22/metadata/tsa22_thlb_reconstructed.audit.json`
- `tsr/tsa-22/metadata/tsa22_thlb_reconstructed.benchmark.json`
- `tsa-22/provenance/model_universe_summary.json`
