# TSA 48 TSR land base reconstruction

North Island TSA reconstruction from the 2024 AAC rationale.

## Official benchmarks

- TSA gross land area (after netting ocean): **1,749,460 ha**
- Analysis forest land base: **522,557 ha**
- Current timber harvesting land base: **172,388 ha**

## Reconstructed result

- GLB input: **1,749,460 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **522,557 ha**
- Reconstructed current THLB: **172,388 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 1,226,903 ha to the AFLB; 350,169 ha to the current THLB.

The TSA gross area is 1,749,460 ha after netting 677,289 ha of ocean. The
administrative FADM boundary in this instance is 2,441,931 ha including ocean.
The 2022 discussion-paper Table 5 gives AFLB 522,557 ha; one rationale sentence
shows 522,577 ha, treated as a typo.

The model universe is the existing compiled-full North Island
management-land-base model (1,092,831.62 ha) with proportional TSR retention:

```text
RETENTION = 1 - 172,388 / 1,092,831.619 = 0.84226
```

so WS4 reports exactly 172,388 ha managed.

## Rebuilt model universe

- 143,779 stands
- AFLB **1,092,831.62 ha**
- THLB **172,388 ha**
- NTHLB **920,443.62 ha**
- THLB share **15.77%**
- 21 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **172,388 ha**
- NTHLB: **920,443.62 ha**
- 100-year harvest: **109,622,297.61 m³**
- Harvest target: **1,096,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2024 AAC rationale (`48ts_ra_2024.pdf`), land base contributing to timber harvesting.
- TSR 2022 discussion paper (`48ts_pdp_2022.pdf`), Table 5 land base classification.
- TSR 2020 data package (`48tsdp_2020.pdf`).
- `tsr/tsa-48/metadata/tsa48_thlb_reconstructed.audit.json`
- `tsr/tsa-48/metadata/tsa48_thlb_reconstructed.benchmark.json`
- `tsa-48/provenance/model_universe_summary.json`
