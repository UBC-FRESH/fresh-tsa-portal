# TSA 12 TSR land base reconstruction

Kispiox TSA reconstruction from the 2026 AAC rationale, using a raw 2025 VRI
stand universe with the partial 2007/2009 official THLB surface.

## Official benchmarks

- Total TSA area: **1,301,337 ha**
- Analysis forest land base: **762,961 ha**
- Current THLB: **265,619 ha**
- Future THLB: **249,556 ha** (reference only)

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
published base case is retained. The TSA includes approximately 76,000 ha added
when the Cranberry TSA was consolidated in 2009.

## Partial 2007/2009 official THLB surface and VRI stand universe

The official FAIB TSA 12 layer (`tsa12_thlb.gdb`, projects `tsa_12_2007` and
`tsa_12_2009`, versions 10/41) is a **2007/2009 THLB-factor surface**:

- **142,092 tiny polygons** (median 0.28 ha)
- **374,116.7 ha** gross
- **360,841.8 ha THLB**
- No `aflb_ha` field
- Covers only **49%** of the published 762,961 ha AFLB
- THLB is **35.9% above** the 2026 target of 265,619 ha

It is a partial and vintage-mismatched updateto the 2026 determination, so it
cannot be used as a complete spatial overlay.

The model uses the **44,559 raw 2025 Crown vegetated VRI stands** inside the
reviewed TSA boundary (**817,435.9 ha**) as the stand universe:

| Metric | Value |
|---|---:|
| Raw VRI stands | 44,559 |
| Raw VRI footprint | 817,435.9 ha |
| VRI stands inside official surface | 20,540 |
| VRI area inside official surface | 390,758.2 ha |
| VRI THLB inside official surface | 378,065.3 ha |
| Official factor scale | **0.70257443** |
| VRI stands outside official surface | 20,241 |
| Outside area after trim | 372,202.8 ha |
| Lowest-productivity area trimmed | **54,501.4 ha** |
| Final AFLB | **762,961.0 ha** |
| Final THLB | **265,619.0 ha** |
| NTHLB | **497,342.0 ha** |
| Distinct THLB factors | 869 |
| Saturated stands | 0 |

Inside the official footprint the 2007/2009 factor is used directly and scaled
by 0.702574 to the 2026 target. Outside the footprint all stands are NTHLB. The
published AFLB is reached by trimming 54,501.4 ha of the lowest-productivity
outside stands (non-productive codes, non-tree BCLCS4 classes, then lowest site
index).

This is a **partial/vintage-mismatched official overlay with calibrated
scaling**, not a complete current official spatial THLB.

No THLB factors saturate (maximum 0.7026). 447 stands use the stratum-median
site index.

This corrects the previous bridge AFLB of **769,623.434 ha**; the published TSR
AFLB is **762,961 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 40,781 VRI stands
- AFLB **762,961.0 ha**
- THLB **265,619.0 ha**
- NTHLB **497,342.0 ha**
- THLB share **34.81%**
- 33 AUs; 80 raw strata matched to 11 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **40,781**
- Fragments: **61,321**
- Managed area: **265,619 ha**
- NTHLB: **497,342 ha**
- Standing volume: **296,158,179.322 m³**
- 100-year harvest: **50,529,244.412 m³**
- Harvest target: **496,000 m³/yr**
- Max sustainable at 70% floor: **1,333,652.657 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

The sampled block map uses area-proportional squares centred on the VRI stand
centroids. The model universe stores the stand area and attributes.

## Sources

- TSR 2026 AAC rationale (`12ts26ra.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa12_thlb.gdb`
  (`tsa_12_2007` / `tsa_12_2009`, versions 10/41, partial THLB surface).
- `tsr/tsa-12/metadata/tsa12_thlb_reconstructed.audit.json`
- `tsr/tsa-12/metadata/tsa12_thlb_reconstructed.benchmark.json`
- `tsa-12/provenance/vri_tsa12_crown_veg_attrs_summary.json`
- `tsa-12/provenance/model_universe_summary.json`
