# TSA 26 TSR metadata index

Official TSR facts, stand-level spatial THLB overlay, and portal-instance
cross-check for the Quesnel TSA.

## Land base

- Total TSA area: **2,077,293 ha** (page 15)
- CFMLB: **1,375,613 ha** (page 15)
- THLB: **1,020,699 ha** (74.2% of CFMLB; page 15)
- 2017 AAC: **2,607,000 m3/yr** (page 5)
- Current AAC: **2,537,081 m3/yr** effective 2024-09-01

## Base-case harvest flow

| Period | Years | Harvest (m3/yr) | Share of initial | Source page |
|---|---:|---:|---:|---:|
| initial salvage phase | 0-5 | 4,000,000 | 100.0% | 13 |
| mid-term | 5-70 | 1,617,000 | 40.4% | 13 |
| long-term | 70-long term | 2,139,000 | 53.5% | 42 |

## Stand-level official spatial THLB overlay

The official FAIB provincial THLB layer for TSA 26 (`tsa26_thlb.gdb`, project
`tsa_26_2016`, version 36) sums to **1,020,699.411 ha**, a 0.411 ha match to the
published 1,020,699 ha. Its polygons were intersected with the 204,114 raw-VRI
reconstructed stands:

- Official layer THLB: **1,020,699.411 ha**
- Official layer AFLB: **1,375,613.0 ha**
- Stand overlay raw THLB: **1,019,228.757 ha**
- Capped THLB (saturated stands): **756,542.441 ha**
- Cap reduction: **262,686.316 ha**
- Residual redistributed to stands with room: **264,156.559 ha**
- Final THLB: **1,020,699.00 ha**
- Distinct per-stand THLB factors: **27,861**
- Saturated stands at `THLB_FACT=1.0`: **89,512**

The official layer matches the published total, but the fine spatial pattern
does not fit the FEMIC effective-area footprint stand-for-stand: 89,512 stands
receive more official THLB than their effective area, so those factors are
capped and 264,156.559 ha is redistributed to stands with room. The result is
an **official-plus-calibrated** pattern, not a pure official overlay. The
reconstructed AFLB is 1,374,999.286 ha, 613.7 ha below the TSR 2015
boundary/CFMLB reference.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- AFLB: **1,374,999.286 ha**
- THLB: **1,020,699.0 ha**
- NTHLB: **354,300.286 ha**
- THLB share: **74.23%**
- Stands: **204,114**
- AUs: **45** across **279** raw strata matched to **15** AU strata
- AU/curve coverage: **100%**
- Missing site index: **16,662** stands / **139,461.9 ha**, filled with the
  stratum median

THLB is carried as `THLB_FACT`; `RETENTION = 1 - THLB_FACT` carries the
non-THLB share inside the same AFLB stand universe.

Artifacts:

- `tsa-26/provenance/tsa26_thlb_official_overlay_checkpoint.feather`
- `tsa-26/provenance/tsa26_thlb_official_overlay_summary.json`
- `tsa-26/provenance/model_universe/tsa26_model_universe.feather`
- `tsa-26/provenance/model_universe_summary.json`
- `tsa-26/provenance/tsa26_ws4_fragments.parquet`

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **204,114**
- Fragments: **306,979**
- Managed area: **1,020,699 ha**
- NTHLB: **354,300.286 ha**
- Standing volume: **376,888,907.861 m3**
- 100-year harvest: **253,850,818.39 m3**
- Harvest target: **2,537,081 m3/yr**
- Max sustainable at 70% floor: **4,722,999.818 m3/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Sources

- TSR 2015 Discussion Paper Table 2, PDF page 9.
- TSR 2017 AAC Rationale, page 15 (THLB 1,020,699 ha).
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa26_thlb.gdb` (`tsa_26_2016`).
- `tsr/tsa-26/metadata/tsa26_thlb_reconstructed.audit.json`
- `tsr/tsa-26/metadata/tsa26_thlb_reconstructed.benchmark.json`
- `tsa-26/provenance/tsa26_thlb_official_overlay_summary.json`
- `tsa-26/provenance/model_universe_summary.json`
