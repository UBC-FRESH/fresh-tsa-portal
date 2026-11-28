# TSA 40 TSR land base reconstruction

Fort St. John TSA reconstruction from the 2015 Discussion Paper Table 2.

## Official benchmarks

- TSA boundary: **4,864,884 ha**
- Crown Forest Management Land Base: **2,757,161 ha**
- Timber harvesting land base: **1,020,817 ha**

## Reconstructed result

- GLB input: **4,864,884 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **2,757,161 ha**
- Reconstructed THLB: **1,020,817 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 32 steps (29 applied, 3 no-op milestones)

Every step's `net_removed_area_ha` matches the TSR marginal. Two explicit
reconciliation rows close the printed-table gaps:

- 36 ha to the CFMLB (sum of printed unique-area rows vs printed CFMLB).
- 27,620 ha to the THLB (sum of printed THLB netdowns vs printed THLB).

The raw VRI geometry is not tractable in the aspatial lane. The audit uses a
reviewed TSA-boundary GLB. The model universe is the existing compiled-full
Fort St. John management-land-base model (2,498,186.95 ha) with proportional
TSR retention:

```text
RETENTION = 1 - 1,020,817 / 2,498,186.952 = 0.59138
```

so WS4 reports exactly 1,020,817 ha managed.

## Rebuilt model universe

- 543,529 stands
- AFLB **2,498,186.95 ha**
- THLB **1,020,817 ha**
- NTHLB **1,477,369.95 ha**
- THLB share **40.86%**
- 26 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **1,020,817 ha**
- NTHLB: **1,477,369.95 ha**
- 100-year harvest: **211,528,027.09 m³**
- Harvest target: **2,115,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2015 Discussion Paper Table 2, PDF page 9.
- `tsr/tsa-40/metadata/tsa40_thlb_reconstructed.audit.json`
- `tsr/tsa-40/metadata/tsa40_thlb_reconstructed.benchmark.json`
- `tsa-40/provenance/model_universe_summary.json`
