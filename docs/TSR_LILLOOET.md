# TSA 15 TSR land base reconstruction

Lillooet TSA reconstruction from the 2023 AAC rationale.

## Official benchmarks

- Total TSA area: **1,125,019 ha**
- Analysis forest land base: **513,859 ha**
- Current timber harvesting land base: **163,040 ha**
- Long-term THLB: **155,246 ha** (reference only)

## Reconstructed result

- GLB input: **1,125,019 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **513,859 ha**
- Reconstructed current THLB: **163,040 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 611,160 ha to the AFLB; 350,819 ha to the current THLB.

The current THLB is 31 percent smaller than the previous Lillooet TSR, mainly
from OGMA and culturally significant area exclusions, new protected areas, and
updated information. The rationale notes the THLB may be underestimated by
1,205 ha (0.7 percent) from road/landing assumptions; the published base case is
retained.

The model universe is the existing compiled-full Lillooet
management-land-base model (546,496.03 ha) with proportional TSR retention:

```text
RETENTION = 1 - 163,040 / 546,496.026 = 0.70166
```

so WS4 reports exactly 163,040 ha managed.

## Rebuilt model universe

- 126,699 stands
- AFLB **546,496.03 ha**
- THLB **163,040 ha**
- NTHLB **383,456.03 ha**
- THLB share **29.83%**
- 27 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **163,040 ha**
- NTHLB: **383,456.03 ha**
- 100-year harvest: **37,507,104.59 m³**
- Harvest target: **375,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2023 AAC rationale (`15ts_ra_2023_final3.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-15/metadata/tsa15_thlb_reconstructed.audit.json`
- `tsr/tsa-15/metadata/tsa15_thlb_reconstructed.benchmark.json`
- `tsa-15/provenance/model_universe_summary.json`
