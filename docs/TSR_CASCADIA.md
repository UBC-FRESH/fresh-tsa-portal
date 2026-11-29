# TSA 45 TSR land base reconstruction

Cascadia TSA reconstruction from the 2020 AAC rationale.

## Official benchmarks

- Total TSA area: **316,630 ha**
- Crown forest land base: **215,437 ha**
- Current timber harvesting land base: **86,258 ha**

## Reconstructed result

- GLB input: **316,630 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **215,437 ha**
- Reconstructed current THLB: **86,258 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 101,193 ha to the CFLB; 129,179 ha to the current THLB.

The CFLB is confirmed by the 2019 analysis report (215,437 ha total; the
sub-unit CFLBs sum to the same). The 2020 AAC was adjusted from 356,230 to
346,920 m³/yr by the Section 173 order for the Kitsumkalum-Kitselas Designated
Area.

The model universe is the existing compiled-full Cascadia
management-land-base model (198,171.62 ha) with proportional TSR retention:

```text
RETENTION = 1 - 86,258 / 198,171.617 = 0.56473
```

so WS4 reports exactly 86,258 ha managed.

## Rebuilt model universe

- 27,992 stands
- AFLB **198,171.62 ha**
- THLB **86,258 ha**
- NTHLB **111,913.62 ha**
- THLB share **43.53%**
- 21 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **86,258 ha**
- NTHLB: **111,913.62 ha**
- 100-year harvest: **34,767,833.507 m³**
- Harvest target: **346,920 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2020 AAC rationale (`45tsra_2020.pdf`), land base contributing to timber harvesting.
- TSR 2019 analysis report, CFLB confirmation.
- `tsr/tsa-45/metadata/tsa45_thlb_reconstructed.audit.json`
- `tsr/tsa-45/metadata/tsa45_thlb_reconstructed.benchmark.json`
- `tsa-45/provenance/model_universe_summary.json`
