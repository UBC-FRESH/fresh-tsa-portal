# TSA 43 TSR land base reconstruction

Nass TSA reconstruction from the 2002 AAC rationale, still in effect after the
2013 postponement, using raw 2025 VRI stands with the 2001 official THLB layer
and a calibrated outside residual.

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

## 2001 official layer with no AFLB field

The official FAIB TSA 43 layer (`tsa43_thlb.gdb`, project `tsa_43_2001`,
version 46) is fine-grained:

- **6,867 polygons**, one part each
- **191,300.7 ha area**
- **178,402.2 ha THLB**
- **No populated AFLB field**
- Covers only **29.9%** of the published AFLB
- Covers **94.3%** of the published THLB
- Vintage-mismatched (2001 layer against the 2002/2013 land base)

The model uses **72,244 raw 2025 Crown vegetated VRI stands** (**623,401.8 ha**):

| Metric | Value |
|---|---:|
| Raw VRI stands | 72,244 |
| Raw VRI footprint | 623,401.8 ha |
| VRI area shortfall vs AFLB target | 15,966.2 ha (2.56%) |
| Area scale | **1.025611411** |
| VRI stands inside official overlap | 8,776 |
| VRI area inside official overlap | 180,625.5 ha |
| VRI THLB inside official overlap | 168,418.6 ha |
| Outside area after scaling | 454,116.4 ha |
| THLB residual | **16,441.9 ha** |
| Residual share of outside area | **0.036206379** |
| Converted outside stands | 882 |
| Final AFLB | **639,368.0 ha** |
| Final THLB | **189,174.0 ha** |
| NTHLB | **450,194.0 ha** |
| Distinct THLB factors | 43 |
| Saturated stands | 1,294 |
| NTHLB-only stands | 18,380 |
| Maximum THLB factor | 1.0 |

The 2025 VRI footprint is 2.56% short of the AFLB target, so all VRI areas are
scaled by **1.025611**. Inside the official overlap the official factor is used
directly. The **16,441.9-ha THLB residual** is assigned at full factor to the
**882 highest-productivity outside stands**; **18,380 stands are NTHLB-only**.
The 0.036206 figure is the residual share of outside area, not a uniform factor.

This is a **calibrated VRI/official pattern**, not a pure official overlay. It
corrects the previous bridge AFLB from **545,327.05 ha** to **639,368 ha**. The
2001 spatial layer is vintage-mismatched; the missing THLB is calibrated, not
observed.

780 stands use the stratum-median site index. The FAIB THLB dataset is **Access
Only** and may be up to 15 years old; review the licence before redistribution.

## Rebuilt model universe

- 28,038 VRI stands
- AFLB **639,368.0 ha**
- THLB **189,174.0 ha**
- NTHLB **450,194.0 ha**
- THLB share **29.59%**
- 18 AUs; 185 raw strata matched to 6 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **28,038**
- Fragments: **36,402**
- Managed area: **189,174 ha**
- NTHLB: **450,194 ha**
- Standing volume: **236,198,133.268 m³**
- 100-year harvest: **87,281,064.349 m³**
- Harvest target: **865,000 m³/yr**
- Max sustainable at 70% floor: **989,028.471 m³/yr**
- `target_capped`: **false**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The previous bridge could not sustain the current AAC and was capped at
754,992.825 m³/yr. On this stand-level land base the model sustainables
989,028.471 m³/yr, so the full 865,000 m³/yr AAC is scheduled. This is a
model-universe diagnostic, not a land-base error.

The sampled block map uses area-proportional squares centred on the VRI stand
centroids.

## Sources

- TSR 2002 AAC rationale (`43ts02ra_final.pdf`), land base contributing to timber harvesting.
- 2013 Chief Forester postponement order (`43tspp13.pdf`).
- 2019 data package (`43ts_dp_2019.pdf`), proposed update not adopted.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa43_thlb.gdb`
  (`tsa_43_2001`, version 46).
- `tsr/tsa-43/metadata/tsa43_thlb_reconstructed.audit.json`
- `tsr/tsa-43/metadata/tsa43_thlb_reconstructed.benchmark.json`
- `tsa-43/provenance/vri_tsa43_crown_veg_attrs_summary.json`
- `tsa-43/provenance/model_universe_summary.json`
