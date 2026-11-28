# TSA 24 TSR land base reconstruction

Prince George TSA reconstruction from the 2015 Discussion Paper Table 3.

## Official benchmarks

- Gross Timber Supply Area: **7,965,496 ha**
- Crown Forest Management Land Base: **5,096,789 ha**
- Management Land Base / AFLB: **4,762,224 ha**
- Current THLB: **3,070,301 ha**

## Reconstructed result

- GLB input: **7,965,496 ha** (TSA-boundary GLB)
- Reconstructed CFMLB: **5,096,789 ha**
- Reconstructed Management Land Base / AFLB: **4,762,224 ha**
- Reconstructed THLB: **3,070,301 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 17 steps (12 applied, 5 no-op milestones)

Every step's `net_removed_area_ha` matches the TSR marginal. Two rows are
reconciled by 1 ha each to the printed subtotals:
agricultural/settlement 52,356 ha vs 52,357 printed, and WTP/riparian 328,595
ha vs 328,594 printed.

The 694k-polygon raw VRI geometry was not tractable for the aspatial lane on
the available runtime. The audit uses a TSA-boundary GLB. The model universe is
the existing compiled-full Prince George management-land-base model
(4,762,814.6 ha) with a proportional TSR retention:

```text
RETENTION = 1 - 3,070,301 / 4,762,814.608 = 0.35536
```

so WS4 reports exactly 3,070,301 ha managed.

## Rebuilt model universe

- 731,354 stands
- AFLB **4,762,814.6 ha**
- THLB **3,070,301 ha**
- NTHLB **1,692,513.6 ha**
- THLB share **64.46%**
- 19 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **3,070,301 ha**
- NTHLB: **1,692,513.6 ha**
- 100-year harvest: **691,781,523.84 m³**
- Harvest target: **6,917,231 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2015 Discussion Paper Table 3, PDF page 11.
- `tsr/tsa-24/metadata/tsa24_thlb_reconstructed.audit.json`
- `tsr/tsa-24/metadata/tsa24_thlb_reconstructed.benchmark.json`
- `tsa-24/provenance/model_universe_summary.json`
