# TSA 31 TSR land base reconstruction

Soo TSA reconstruction from the 2011 AAC rationale base case, using the
official THLB polygons as the stand universe.

## Official benchmarks

- Total TSA area: **909,519 ha**
- Productive Crown forest land: **266,646 ha**
- Current timber harvesting land base: **93,152 ha**
- 2010 discussion-paper THLB: about 98,000 ha (pre-decision)

## Reconstructed result

- GLB input: **909,519 ha** (reviewed TSA-boundary GLB)
- Reconstructed productive Crown forest / AFLB: **266,646 ha**
- Reconstructed current THLB: **93,152 ha**
- Delta: **0 ha (0.00%)**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op milestones)
- Aggregate deductions: 642,873 ha to the productive Crown forest land base; 173,494 ha to the current THLB.

The 2010 discussion paper showed pre-decision values of about 254,000 ha CFLB
and 98,000 ha THLB. The final 2011 rationale values are used. The TSR analysis
area is 909,519 ha; the administrative FADM boundary is larger because it
includes the post-TSR Soo supply blocks 31B and 31D.

## Official THLB polygon stand universe

The official FAIB TSA 31 THLB layer (`tsa31_thlb.gdb`, project `tsa_31_2011`,
version 21) covers the TSR analysis area with **15,130 polygons**:

- Official polygon gross/AFLB: **266,517.055 ha**
- Official polygon THLB: **93,144.017 ha**
- Area scale to published AFLB: **1.000483816**
- THLB scale to published THLB: **1.000085707**
- Final AFLB: **266,646.0 ha**
- Final THLB: **93,152.0 ha**
- NTHLB: **173,494.0 ha**
- Distinct per-polygon THLB factors: **7,765**
- Saturated polygons: **0**

The official polygons are used directly as the spatial stand universe, so the
THLB pattern is the official layer with only a 0.0086% THLB calibration. VRI
attributes (BEC zone, species, site index, age, opening indicator) come from
the 2025 Crown vegetated VRI checkpoint by official-polygon centroid, with a
nearest-centroid fallback. **2,879 polygons** use the stratum-median site index.

This is a much cleaner fit than the previous bridge, whose AFLB was
**420,818.334 ha**; the published TSR AFLB is **266,646 ha**.

The FAIB THLB dataset is **Access Only** and may be up to 15 years old; review
the licence before redistribution.

## Rebuilt model universe

- 15,130 polygons
- AFLB **266,646.0 ha**
- THLB **93,152.0 ha**
- NTHLB **173,494.0 ha**
- THLB share **34.93%**
- 32 AUs; 72 raw strata matched to 11 AU strata
- 100% AU/curve coverage

## Rebuilt WS4 instance

- Dataset: `ws4/build/compiled-reconstructed`
- Run: `ws4/runs/reconstructed_harvest`
- Schedule: `ws4/schedules/reconstructed_greedy.csv`
- Blocks: **15,130**
- Fragments: **26,911**
- Managed area: **93,152 ha**
- NTHLB: **173,494 ha**
- Standing volume: **73,788,145.723 m³**
- 100-year harvest: **37,509,243.374 m³**
- Harvest target: **368,276 m³/yr**
- Max sustainable at 70% floor: **756,235.3 m³/yr**
- Schedule: feasible greedy even flow, not metaheuristic-optimized

## Revised base-case scenario

The final revised base case is on rationale page 31:

| Period | Harvest level |
|---|---:|
| Years 0–59 | 503,000 m³/yr |
| Years 60–74 | 555,000 m³/yr |
| Years 75–129 | 585,000 m³/yr |
| Years 130–199 | 612,000 m³/yr |

The original profile on page 12 (503k/591k/676k/726k/801k) is the pre-revision
base case and is not used. The 200-year total is **113,520,000 m³**.

WS4 uses 20 ten-year minimum-only level targets, a dominant non-declining
(`flow: ndy`) target, and a 90% final managed-stock floor. The state-watch run
from the constructed seed reports a verified objective of **0.0**.

The base-case land-base and spatial assumptions — OGMAs (19,170 ha), WHAs
(1,893 ha), ungulate winter range (4,778 ha), spotted-owl management
(11,911 ha), visual/community-watershed/riparian/cultural constraints — are
already embedded in the THLB netdown, not period targets. The species-profile
observation (64% Douglas-fir/cedar, 34% hemlock/amabilis fir) is documented but
not forced as a target because the compiled dataset has no aggregate species
group account.

## 300-year extension

The 200-year baseline is preserved. A separate 300-year scenario extends the
final revised base case at 612,000 m³/yr after year 130:

- 30 ten-year minimum-only level targets
- one non-declining (`flow: ndy`) target
- constructed oldest-first seed
- seeded state-watch run: **592,631 iterations, verified objective 0.0**
- 30/30 level targets met; final stock **1.34081×** initial

Run: `tsa-31/ws4/runs/base_case_state_seeded_300`.
This is a seeded refinement, not an empty-start optimization.

## Sources

- TSR 2011 AAC rationale (`31tsra11.pdf`), land base contributing to timber harvesting.
- 2025 provincial VRI: `VEG_COMP_LYR_R1_POLY_2025.gdb`.
- FAIB Provincial THLB TSR Compilation, BC Data Catalogue dataset
  `8a87abbd-7623-426a-94c4-12e9dfea7cb0`; `tsa31_thlb.gdb` (`tsa_31_2011`).
- `tsr/tsa-31/metadata/tsa31_thlb_reconstructed.audit.json`
- `tsr/tsa-31/metadata/tsa31_thlb_reconstructed.benchmark.json`
- `tsa-31/provenance/vri_tsa31_crown_veg_summary.json`
- `tsa-31/provenance/model_universe_summary.json`
