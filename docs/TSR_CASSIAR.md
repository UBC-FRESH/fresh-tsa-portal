# TSA 04 TSR land base reconstruction

Cassiar TSA reconstruction from the 2015 AAC rationale revised base case.

## Official benchmarks

- Total TSA area: **13,131,876 ha**
- Crown forest land base: **2,504,089 ha**
- Current timber harvesting land base: **207,581 ha**
- Long-term THLB: **195,061 ha** (reference only)

## Reconstructed result

- GLB input: **13,131,876 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **2,504,089 ha**
- Reconstructed current THLB: **207,581 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 10,627,787 ha to the CFLB; 2,296,508 ha to the current THLB.

The data package reports 210,681 ha current THLB; the rationale revised base case
is 207,581 ha after the Kaska Dene Interim Treaty Agreement Area update (about
3,100 ha). The rationale also excludes the Iskut "B" operable block at the
determination stage, but does not publish an area for that exclusion. The revised
base-case 207,581 ha is used with that caveat.

The model universe is the existing compiled-full Cassiar
management-land-base model (4,977,203.56 ha) with proportional TSR retention:

```text
RETENTION = 1 - 207,581 / 4,977,203.558 = 0.95829
```

so WS4 reports exactly 207,581 ha managed.

## Rebuilt model universe

- 283,798 stands
- AFLB **4,977,203.56 ha**
- THLB **207,581 ha**
- NTHLB **4,769,622.56 ha**
- THLB share **4.17%**
- 33 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **207,581 ha**
- NTHLB: **4,769,622.56 ha**
- 100-year harvest: **11,982,817.632 m³**
- Harvest target: **119,791 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2013 AAC rationale (`04tsra15.pdf`), land base contributing to timber harvesting.
- TSR 2013 data package (`04tsdp13.pdf`), Table 1 netdown.
- `tsr/tsa-04/metadata/tsa04_thlb_reconstructed.audit.json`
- `tsr/tsa-04/metadata/tsa04_thlb_reconstructed.benchmark.json`
- `tsa-04/provenance/model_universe_summary.json`
