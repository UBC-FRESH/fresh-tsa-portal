# TSA 44 TSR land base reconstruction

Pacific TSA reconstruction from the 2016 full-TSA analysis, with the 2017 non-GBR determination.

## Official benchmarks

- Total Pacific TSA area: **698,041 ha**
- Crown forested land base: **393,559 ha**
- Full-TSA analysis THLB: **102,187 ha**
- Future THLB: **101,218 ha** (reference only)
- 2017 final non-GBR THLB: **90,622 ha** (subset)

## Reconstructed result

- GLB input: **698,041 ha** (reviewed TSA-boundary GLB)
- Reconstructed CFLB / AFLB: **393,559 ha**
- Reconstructed full-TSA THLB: **102,187 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 7 steps (2 applied, 5 no-op/reference)
- Aggregate deductions: 304,482 ha to the CFLB; 291,372 ha to the full-TSA THLB.

The 2017 final rationale determined only the non-GBR part of the Pacific TSA:
total 641,436 ha, THLB 90,622 ha. The GBR part has its AAC set by regulation and
no published TSR THLB. The full-TSA 2016 analysis value of 102,187 ha is used so
the reconstruction matches the full instance scope; the 90,622 ha non-GBR final
subset is flagged.

The model universe is the existing compiled-full Pacific
management-land-base model (382,500.27 ha) with proportional TSR retention:

```text
RETENTION = 1 - 102,187 / 382,500.266 = 0.73284
```

so WS4 reports exactly 102,187 ha managed.

## Rebuilt model universe

- 57,479 stands
- AFLB **382,500.27 ha**
- THLB **102,187 ha**
- NTHLB **280,313.27 ha**
- THLB share **26.72%**
- 24 AUs
- Existing compiled-full AU/curve/age/origin tracks

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Managed area: **102,187 ha**
- NTHLB: **280,313.27 ha**
- 100-year harvest: **75,854,339.922 m³**
- Harvest target: **757,997.551 m³/yr** (capped at the model sustainable yield)
- Max sustainable: **773,466.889 m³/yr**
- Schedule: feasible greedy even flow, capped below the current AAC by the 70% inventory floor

The current AAC of 845,286 m³/yr covers both GBR and non-GBR portions and
exceeds the volume-paced sustainable yield of this reconstructed full-TSA model
universe. QA flags `AAC capped at the 70% inventory floor`; this is a
model-universe diagnostic, not a land-base error.

## Sources

- TSR 2016 Pacific data package (`Pacific_TSA_Info_Package_Final.pdf`), Table 9 full-TSA netdown.
- TSR 2017 AAC rationale (`44tsra_2017.pdf`), non-GBR final THLB 90,622 ha.
- `tsr/tsa-44/metadata/tsa44_thlb_reconstructed.audit.json`
- `tsr/tsa-44/metadata/tsa44_thlb_reconstructed.benchmark.json`
- `tsa-44/provenance/model_universe_summary.json`
