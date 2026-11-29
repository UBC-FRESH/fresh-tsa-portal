# TSA 43 TSR land base reconstruction

Nass TSA reconstruction from the 2002 AAC rationale, still in effect after the 2013 postponement.

## Official benchmarks

- Total TSA area: **1,633,029 ha**
- Crown productive forest land: **639,368 ha**
- Current timber harvesting land base: **189,174 ha**

## Reconstructed result

- GLB input: **1,633,029 ha** (reviewed TSA-boundary GLB)
- Reconstructed Crown productive forest / AFLB: **639,368 ha**
- Reconstructed current THLB: **189,174 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 993,661 ha to the Crown productive forest land base; 450,194 ha to the current THLB.

The 2013 Chief Forester order postponed the next determination; the 2002 AAC
of 865,000 m³/yr remains in effect. The 2019 data package proposes a THLB of
217,571 ha, but no completed AAC rationale adopted it, so the 2002/2013 official
land base is used. The Upper Nass (156,773 ha of productive forest) was excluded
from the 2002 THLB.

The model universe is the existing compiled-full Nass
management-land-base model (545,327.05 ha) with proportional TSR retention:

```text
RETENTION = 1 - 189,174 / 545,327.054 = 0.65310
```

so WS4 reports exactly 189,174 ha managed.

## Rebuilt model universe

- 37,596 stands
- AFLB **545,327.05 ha**
- THLB **189,174 ha**
- NTHLB **356,153.05 ha**
- THLB share **34.69%**
- 18 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **189,174 ha**
- NTHLB: **356,153.05 ha**
- 100-year harvest: **75,727,149.679 m³**
- Harvest target: **754,992.825 m³/yr** (capped at the model sustainable yield)
- Max sustainable: **770,400.841 m³/yr**
- Schedule: feasible greedy even flow, capped below the current AAC by the 70% inventory floor

The current AAC of 865,000 m³/yr exceeds the volume-paced sustainable yield of
this reconstructed model universe; QA flags `AAC capped at the 70% inventory
floor`. This is a model-universe diagnostic, not a land-base error.

## Sources

- TSR 2002 AAC rationale (`43ts02ra_final.pdf`), land base contributing to timber harvesting.
- 2013 Chief Forester postponement order (`43tspp13.pdf`).
- 2019 data package (`43ts_dp_2019.pdf`), proposed update not adopted.
- `tsr/tsa-43/metadata/tsa43_thlb_reconstructed.audit.json`
- `tsr/tsa-43/metadata/tsa43_thlb_reconstructed.benchmark.json`
- `tsa-43/provenance/model_universe_summary.json`
