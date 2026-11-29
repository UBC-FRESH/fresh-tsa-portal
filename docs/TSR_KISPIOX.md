# TSA 12 TSR land base reconstruction

Kispiox TSA reconstruction from the 2026 AAC rationale.

## Official benchmarks

- Total TSA area: **1,301,337 ha**
- Analysis forest land base: **762,961 ha**
- Current timber harvesting land base: **265,619 ha**
- Future THLB: 249,556 ha (reference only)

The TSA includes approximately 76,000 ha added when the Cranberry TSA was
consolidated into the Kispiox TSA in 2009.

## Reconstructed result

- GLB input: **1,301,337 ha** (reviewed TSA-boundary GLB)
- Reconstructed AFLB: **762,961 ha**
- Reconstructed current THLB: **265,619 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 538,376 ha to the AFLB; 497,342 ha to the current THLB.

The 2024 discussion paper shows THLB 265,622 ha; the final 2026 rationale value
of 265,619 ha is used (3 ha table rounding). The rationale notes the THLB may be
overestimated by about 2 percent from steep-slope operability assumptions; the
published base case is retained.

The model universe is the existing compiled-full Kispiox
management-land-base model (769,623.43 ha) with proportional TSR retention:

```text
RETENTION = 1 - 265,619 / 769,623.434 = 0.65487
```

so WS4 reports exactly 265,619 ha managed.

## Rebuilt model universe

- 62,359 stands
- AFLB **769,623.43 ha**
- THLB **265,619 ha**
- NTHLB **504,004.43 ha**
- THLB share **34.51%**
- 33 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **265,619 ha**
- NTHLB: **504,004.43 ha**
- 100-year harvest: **49,781,245.275 m³**
- Harvest target: **496,000 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2026 AAC rationale (`kispiox_aac_rationale.pdf`), land base contributing to timber harvesting.
- TSR 2024 discussion paper (`12ts_pdp_2024.pdf`), Table 1 land base classification.
- `tsr/tsa-12/metadata/tsa12_thlb_reconstructed.audit.json`
- `tsr/tsa-12/metadata/tsa12_thlb_reconstructed.benchmark.json`
- `tsa-12/provenance/model_universe_summary.json`
