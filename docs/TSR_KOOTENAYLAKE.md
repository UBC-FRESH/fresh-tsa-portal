# TSA 13 TSR land base reconstruction

Kootenay Lake TSA reconstruction from the 2024 AAC rationale.

## Official benchmarks

- Total TSA area: **1,240,878 ha**
- Analysis forest land base: **675,024 ha**
- Current timber harvesting land base: **168,501 ha**

## Reconstructed result

- GLB input: **1,240,878 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **675,024 ha**
- Reconstructed current THLB: **168,501 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 565,854 ha to the AFLB; 506,523 ha to the current THLB.

At-risk old-growth deferral areas cover 6,404 ha of THLB; the published base case
is retained. A KESS management scenario using a 37 percent smaller THLB is a
sensitivity, not the base case.

The model universe is the existing compiled-full Kootenay Lake
management-land-base model (767,851.78 ha) with proportional TSR retention:

```text
RETENTION = 1 - 168,501 / 767,851.777 = 0.78056
```

so WS4 reports exactly 168,501 ha managed.

## Rebuilt model universe

- 91,419 stands
- AFLB **767,851.78 ha**
- THLB **168,501 ha**
- NTHLB **599,350.78 ha**
- THLB share **21.94%**
- 30 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **168,501 ha**
- NTHLB: **599,350.78 ha**
- 100-year harvest: **55,040,557.246 m³**
- Harvest target: **550,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2024 AAC rationale (`13ts_ra_2024.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-13/metadata/tsa13_thlb_reconstructed.audit.json`
- `tsr/tsa-13/metadata/tsa13_thlb_reconstructed.benchmark.json`
- `tsa-13/provenance/model_universe_summary.json`
