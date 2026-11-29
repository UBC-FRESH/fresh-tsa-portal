# TSA 10 TSR land base reconstruction

Kalum TSA reconstruction from the 2011 AAC rationale.

## Official benchmarks

- Kalum core area: **~522,700 ha**
- Productive Crown forest land: **158,318 ha**
- Current / long-term THLB: **80,820 ha**

The core area excludes TFLs 1 and 41, Nisga'a private land, and the large
protected areas along the outer TSA boundary. The administrative FADM boundary
is 1,760,035 ha.

## Reconstructed result

- GLB input: **522,700 ha** (reviewed core-area GLB)
- Reconstructed productive Crown forest / AFLB: **158,318 ha**
- Reconstructed current THLB: **80,820 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 364,382 ha to the productive Crown forest land base; 77,498 ha to the current THLB.

The 2011 TSR remains the latest completed land-base determination. The 2018
AAC of 329,024 m³/yr is a Part 13 reduction for the Kitsumkalum-Kitselas
Designated Area, not a new TSR land base. The current THLB is 14 percent smaller
than the 1999 analysis, mainly from Nisga'a Final Agreement lands, new protected
areas, WHA/UWR, and a community forest.

The model universe is the existing compiled-full Kalum
management-land-base model (580,815.55 ha) with proportional TSR retention:

```text
RETENTION = 1 - 80,820 / 580,815.549 = 0.86085
```

so WS4 reports exactly 80,820 ha managed.

## Rebuilt model universe

- 52,613 stands
- AFLB **580,815.55 ha**
- THLB **80,820 ha**
- NTHLB **499,995.55 ha**
- THLB share **13.91%**
- 24 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **80,820 ha**
- NTHLB: **499,995.55 ha**
- 100-year harvest: **32,926,119.512 m³**
- Harvest target: **329,024 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2011 AAC rationale (`10ts11ra.pdf`), land base contributing to timber harvesting.
- `tsr/tsa-10/metadata/tsa10_thlb_reconstructed.audit.json`
- `tsr/tsa-10/metadata/tsa10_thlb_reconstructed.benchmark.json`
- `tsa-10/provenance/model_universe_summary.json`
