# TSA 45 TSR land base reconstruction

Cascadia TSA reconstruction from the 2020 AAC rationale, using the 57,080
official 2020 THLB polygons as the stand universe with nearest-centroid VRI
attributes and a calibrated THLB scaling.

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

## Official 2020 THLB polygons as the stand universe

The official FAIB TSA 45 layer (`tsa45_thlb.gdb`, project `tsa_45_2020`,
version 39) is fine-grained:

- **57,080 polygons**, one part each
- **215,437.4 ha AFLB**
- **87,284.7 ha THLB**
- Essentially exact on AFLB
- **1.19%** above the published THLB

The official polygons are used directly as the stand universe:

| Metric | Value |
|---|---:|
| Official polygons / stands | 57,080 |
| Source AFLB | 215,437.4 ha |
| Source THLB | 87,284.7 ha |
| AFLB scale | **0.999998074** |
| THLB scale | **0.988237236** |
| Final AFLB | **215,437.0 ha** |
| Final THLB | **86,258.0 ha** |
| NTHLB | **129,179.0 ha** |
| Distinct THLB factors | 23,009 |
| Saturated polygons | 0 |
| NTHLB-only polygons | 3,389 |
| Maximum THLB factor | **0.988239** |
| VRI stands available | 17,809 |
| VRI footprint | 214,918.3 ha |
| Polygons using stratum-median site index | 457 |

AFLB is scaled by **0.999998** and THLB by **0.988237**, giving exact
215,437/86,258-ha targets. No polygons saturate (maximum 0.98824); 3,389 are
NTHLB-only.

This is a **calibrated official-polygon overlay**, not a pure official layer.
It corrects the previous bridge AFLB from **198,171.62 ha** to **215,437 ha**.
The official 2020 layer is 1.19% above the published THLB; the THLB is
calibrated down, not observed at the target total.

VRI attributes come from 17,809 Crown vegetated stands by nearest centroid.
This is an attribute assignment, not a per-polygon VRI overlay. The FAIB THLB
dataset is **Access Only** and may be up to 15 years old; review the licence
before redistribution.

## Rebuilt model universe

- 57,080 official polygons
- AFLB **215,437.0 ha**
- THLB **86,258.0 ha**
- NTHLB **129,179.0 ha**
- THLB share **40.04%**
- 21 AUs; 60 raw strata matched to 7 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **57,080**
- Fragments: **110,771**
- Managed area: **86,258 ha**
- NTHLB: **129,179 ha**
- Standing volume: **69,330,162.224 m³**
- 100-year harvest: **34,904,608.686 m³**
- Harvest target: **346,920 m³/yr**
- Max sustainable at 70% floor: **490,648.447 m³/yr**
- `target_capped`: **false**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the official
polygon centroids.

## Sources

- TSR 2020 AAC rationale (`45tsra_2020.pdf`), land base contributing to timber harvesting.
- TSR 2019 analysis report, CFLB confirmation.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa45_thlb.gdb`
  (`tsa_45_2020`, version 39).
- `tsr/tsa-45/metadata/tsa45_thlb_reconstructed.audit.json`
- `tsr/tsa-45/metadata/tsa45_thlb_reconstructed.benchmark.json`
- `tsa-45/provenance/vri_tsa45_crown_veg_attrs_summary.json`
- `tsa-45/provenance/model_universe_summary.json`
