# TSA 18 TSR land base reconstruction

Merritt TSA reconstruction from the 2016 AAC rationale and 2015 discussion-paper netdown.

## Official benchmarks

- Total TSA area: **1,131,178 ha**
- Crown forest land base: **805,857 ha**
- Current timber harvesting land base: **592,687 ha**
- Future THLB: **546,194 ha** (reference only)

## Reconstructed result

- GLB input: **1,131,178 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **805,857 ha**
- Reconstructed current THLB: **592,687 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 325,321 ha to the CFLB; 213,170 ha to the current THLB.

The 2016 determination set a two-tier AAC: 1,500,000 m³/yr for 2016-2021 and
1,200,000 m³/yr from March 30, 2021. The rationale notes several small THLB
overestimates/underestimates (culturally sensitive areas, WHA, roads, OGMA) but
retains the published base case.

The model universe is the existing compiled-full Merritt
management-land-base model (681,453.37 ha) with proportional TSR retention:

```text
RETENTION = 1 - 592,687 / 681,453.367 = 0.13026
```

so WS4 reports exactly 592,687 ha managed.

## Rebuilt model universe

- 137,928 stands
- AFLB **681,453.37 ha**
- THLB **592,687 ha**
- NTHLB **88,766.37 ha**
- THLB share **86.97%**
- 24 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **592,687 ha**
- NTHLB: **88,766.37 ha**
- 100-year harvest: **120,052,778.968 m³**
- Harvest target: **1,200,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2016 AAC rationale (`merritt_tsa_rationale.pdf`), land base contributing to timber harvesting.
- TSR 2015 discussion paper (`18tspdp_2015.pdf`), Table 1 netdown.
- `tsr/tsa-18/metadata/tsa18_thlb_reconstructed.audit.json`
- `tsr/tsa-18/metadata/tsa18_thlb_reconstructed.benchmark.json`
- `tsa-18/provenance/model_universe_summary.json`
