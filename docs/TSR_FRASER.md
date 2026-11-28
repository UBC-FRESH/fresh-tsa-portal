# TSA 30 TSR land base reconstruction

Fraser TSA reconstruction from the 2015 discussion-paper netdown table.

## Official benchmarks

- TSA gross area: **1,423,038 ha**
- Crown forest land base: **816,847 ha**
- Managed forest land base: **631,310 ha**
- Current timber harvesting land base: **250,405 ha**

## Reconstructed result

- GLB input: **1,423,038 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **816,847 ha**
- Reconstructed managed forest land base / LHLB: **631,310 ha**
- Reconstructed current THLB: **250,405 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (3 applied, 4 no-op milestones)
- Aggregate deductions: 606,191 ha to the CFLB; 185,537 ha to the managed forest land base; 380,905 ha to the current THLB.

The published parks removal is 185,536 ha but the published cumulative managed
forest land base is 631,310 ha; the recipe uses the 1 ha derived difference so
all milestones match the table's cumulative values.

The administrative FADM boundary in this instance is larger (1,648,748 ha)
because it includes the post-TSR Chilliwack-Yale Supply Block. The audit uses
the TSR gross area of 1,423,038 ha.

The model universe is the existing compiled-full Fraser
management-land-base model (868,302.65 ha) with proportional TSR retention:

```text
RETENTION = 1 - 250,405 / 868,302.653 = 0.71162
```

so WS4 reports exactly 250,405 ha managed.

## Rebuilt model universe

- 130,741 stands
- AFLB **868,302.65 ha**
- THLB **250,405 ha**
- NTHLB **617,897.65 ha**
- THLB share **28.84%**
- 48 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **250,405 ha**
- NTHLB: **617,897.65 ha**
- 100-year harvest: **122,113,643.548 m³**
- Harvest target: **1,220,808 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2013 discussion paper (`30ts15pdp.pdf`), Table 1 Fraser TSA land base netdown table.
- TSR 2013 AAC rationale (`30tsra2016.pdf`), base-case THLB 250,405 ha.
- `tsr/tsa-30/metadata/tsa30_thlb_reconstructed.audit.json`
- `tsr/tsa-30/metadata/tsa30_thlb_reconstructed.benchmark.json`
- `tsa-30/provenance/model_universe_summary.json`
