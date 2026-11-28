# TSA 38 TSR land base reconstruction

Arrowsmith TSA reconstruction from the 2018 AAC rationale effective land base.

## Official benchmarks

- Total TSA land area: **840,356 ha**
- Productive Crown forest management land base: **114,940 ha**
- Base-case THLB: **59,721 ha**
- Effective THLB after FNWL N2L exclusion: **54,444 ha**

## Reconstructed result

- GLB input: **840,356 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFMLB / AFLB: **114,940 ha**
- Reconstructed base-case THLB: **59,721 ha**
- Reconstructed effective THLB: **54,444 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (3 applied, 4 no-op milestones)
- Deductions: 725,416 ha to the CFMLB; 55,219 ha to the base-case THLB; 5,277 ha FNWL N2L exclusion to the effective THLB.

The base-case THLB was 59,721 ha. The post-data-package First Nations
Woodlot Licence N2L exclusion at Rosewall Creek (5,277 ha) yields the effective
THLB of 54,444 ha used here. The rationale notes a six percent overestimate in
base-case timber supply from area-based tenure timing; that is a harvest-level
consideration, not an area adjustment.

The model universe is the existing compiled-full Arrowsmith
management-land-base model (768,408.37 ha) with proportional TSR retention:

```text
RETENTION = 1 - 54,444 / 768,408.37 = 0.92915
```

so WS4 reports exactly 54,444 ha managed.

## Rebuilt model universe

- 92,953 stands
- AFLB **768,408.37 ha**
- THLB **54,444 ha**
- NTHLB **713,964.37 ha**
- THLB share **7.09%**
- 21 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **54,444 ha**
- NTHLB: **713,964.37 ha**
- 100-year harvest: **27,307,125.049 m³**
- Harvest target: **272,911 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2015 AAC rationale (`38tsra2018_signed.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-38/metadata/tsa38_thlb_reconstructed.audit.json`
- `tsr/tsa-38/metadata/tsa38_thlb_reconstructed.benchmark.json`
- `tsa-38/provenance/model_universe_summary.json`
