# TSA 47 setup — GBR South

Status: **screening 10-year spatial-THLB tactical plan complete**. Option C now
includes a spatial THLB reconstruction, not just block geometry. The full
FEMIC/VRI fragment geometry and the FEMIC `thlb_calibrated_checkpoint` are
joined to create a per-block THLB pattern, calibrated to the published
AAC/MAI target. The result remains **screening-only**, not a TSR base case or
an operational plan.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 47 — GBR South |
| Region | Coast |
| AAC | **830,500 m³/yr** |
| Effective date | 2017-01-01 |
| AAC partitions | **none** |
| Apportionment — minister | 608,445 m³/yr |
| Apportionment — timber sales manager | 222,055 m³/yr |
| TSA area | 1,991,787 ha |
| Spatial AFLB | **692,811.906 ha** |
| Spatial THLB target | **182,720.6304 ha** |
| Achieved managed area | **182,720.630 ha** |
| NTHLB | 510,091 ha |
| Compiled blocks | **73,659** |
| THLB blocks (factor > 0) | **23,920** |
| Geometry coverage | **73,659 / 73,659 (100%)** |
| Candidate sample | **23,920 (all)** |

The official FAIB GDB has four active old-TSA vintages totalling **180,577 ha**
THLB, within 1.2% of the target. The official layer is Access Only and is used
only for comparison, not as the plan land base.

## Land-base definitions

| Definition | Area |
|---|---:|
| FEMIC public model managed area | **145,256 ha** |
| Official FAIB GDB total (four vintages) | **180,577 ha** |
| Portal AAC/MAI target used by this plan | **182,721 ha** |

The FEMIC spatial pattern is calibrated up to the portal AAC/MAI target with
iterative redistribution. The official GDB is comparison-only; the plan does
not use the Access Only layer.

## Spatial THLB reconstruction

The previous model universe used a uniform proportional retention factor
(`1 - 182,720/692,824 = 0.736267`) on the synthetic AAC/MAI surface. The
spatial rebuild:

1. Uses the full FEMIC/VRI fragment polygons
   (`fragments_full.geojson`, 73,659 features, EPSG:3005 coordinates
   mislabelled as EPSG:4326).
2. Spatially joins each fragment centroid to the
   `thlb_calibrated_checkpoint.feather` polygons (74,170 rows) to obtain
   `thlb_area / POLYGON_AREA`, `au`, `PROJ_AGE_1` and `OPENING_IND`.
3. Calibrates the raw THLB pattern to the AAC/MAI target. The raw area is
   146,526.1 ha, below the 182,720.6304 target; the first-pass scale is 1.247.
   Because scaling clips factors at 1, the remaining area is redistributed
   iteratively to blocks with `0 < raw_factor < 1`. The final managed area is
   exactly 182,720.630 ha; 6,838 blocks are saturated at 1.
4. Writes per-block `RETENTION = 1 - THLB_FACT` and compiles the dataset with
   `ws4 build` to `compiled-spatial`.

| Reconstruction item | Value |
|---|---:|
| VRI fragments | 73,659 |
| Within-polygon matches | 70,458 |
| Nearest-polygon matches | 3,201 |
| Raw THLB area before calibration | 146,526.1 ha |
| First-pass scale | 1.247017 |
| Saturated blocks | 6,838 |
| Achieved THLB | **182,720.630 ha** |
| Managed fragments | 23,920 |
| Compiled fragments (managed + unmanaged) | 90,741 |
| Geometry coverage | **100%** |

The new model has no missing block geometries: all 73,659 compiled blocks have
a VRI centroid. The old 5,733 missing synthetic blocks are not part of the
spatial universe.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-488** (Harmac), **BC-SAW-1153** (Port Hardy), **BC-SAW-1467** (Quathiaski Cove) |
| Mill targets | 797,329 / 20,274 / 12,897 m³/yr |
| Live/dead | No live/dead partition documented; single sawlog product |
| AAC | **830,500 m³/yr** |
| Partitions | **none** |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | All 23,920 THLB blocks |
| Transport | three-mill route with one spur per block and component bridges |

## Constraint register

`docs/TSA47_CONSTRAINTS.md` and
`runtime/industrial/tsa47_setup/constraint_register.json` record the GBR South
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the spatial proxy; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 9 | GBR zoning/EBM, OGMA/old growth, riparian/fish, wildlife, VQO, cultural, watersheds, species/cedar supply, adjacency |
| Deferred aspatial constraints | 7 | EBM seral targets, VRI uncertainty, species proxies, dead volume/forest health, grade 4/waste, climate/cumulative effects, harvest performance |
| Not modelled | 4 | partial harvesting, future forest health, carbon, community-watershed ECA |

The GBR zoning, OGMA, riparian, wildlife, VQO, cultural and watershed layers
are missing. GBR South has **no AAC partition**, but species composition and
cedar supply are not enforced.

## Route and 10-year plan

| KPI | Value |
|---|---:|
| Candidate blocks | **23,920** |
| Candidate live volume | **112.38M m³** |
| Candidate area | **182,720.6 ha** |
| Component bridges | **804** |
| Bridge length | **440.8 km** (max 4.76 km) |
| Spur length | **18,355.8 km** |
| Road components | 807 |
| Mills | 3 |
| Transport share of objective | **63.7%** |
| 10-year production | **8,305,000 m³** |
| Annual production | **830,500 m³/yr** (exact every year) |
| `BC-SAW-488` | 7,973,290 m³ total |
| `BC-SAW-1153` | 202,740 m³ total |
| `BC-SAW-1467` | 128,970 m³ total |
| Objective | **386,189,462 CAD** |
| Termination | **optimal** |
| Solve / build | 16.5 s / 404.8 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **Screening-only.** The plan is not a TSR base case, an AAC determination or
  an operational plan.
- **The THLB pattern is calibrated to the AAC/MAI target.** It is derived from
  the FEMIC `thlb_calibrated_checkpoint` and scaled/redistributed to 182,721 ha;
  it is not an official TSR THLB.
- **3,201 fragments use the nearest checkpoint polygon** because their centroid
  did not fall inside a checkpoint polygon. The spatial assignment for those
  slivers is approximate.
- **6,838 blocks are saturated at THLB factor 1** after redistribution; this
  preserves zero-THLB blocks but may overstate the managed share of those
  blocks relative to the raw checkpoint pattern.
- **Origin and silv-state are approximated** from `OPENING_IND` (4,509 planted
  fragments); the FEMIC full model may use a different opening history.
- **Transport dominates the objective (63.7%).** Harmac is 253 km from the TSA
  centroid and the local mills are small; the 18,356 km of spurs and 440.8 km
  of component bridges are severe. The objective is not a market result.
- GBR zoning/EBM, OGMA, riparian, wildlife, VQO, cultural, watershed and
  adjacency layers are **deferred**, not satisfied.
- Mill set A (Harmac + two local mills) was adopted; the all-10-mill market
  model remains an alternative.

## Evidence

- `runtime/industrial/tsa47_setup/verification.json`
- `runtime/industrial/tsa47_setup/constraint_register.json`
- `runtime/industrial/tsa47_setup/spatial_thlb_reconstruction.json`
- `docs/TSA47_CONSTRAINTS.md`
- `docs/TSR_GBR_SOUTH.md`
- `tsa-instances-consistent/tsa-47/ws4/build/compiled-spatial/`
- `tsa-instances-consistent/tsa-47/ws4/geometry/blocks.geojson`
- `tsa47-tsr-instance/output/tsa47_fragments_thlb.parquet`
- `femic/external/femic-tsa47-instance/runtime/tsa47_full_vdyp_20261023/fragments_full.geojson`
- `femic/external/femic-tsa47-instance/runtime/tsa47_full_vdyp_20261023/thlb_calibrated_checkpoint.feather`
- `scenarios/industrial/tsa47_spatial_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-47/ws4/build/tsa47_spatial_tactical/summary.json`
- `data/tsr_reference/tsa-47/327_2016_gbr_regulation.pdf`

## Next steps

1. Fetch the GBR zoning/EBM, OGMA, riparian, wildlife, VQO, cultural, watershed
   and adjacency layers from open BC sources.
2. Add species composition and cedar supply to the model universe.
3. Validate the spatial THLB pattern against the official FAIB GDB and the
   FEMIC model land base; document the 3,201 nearest-polygon assignments and
   the 6,838 saturated blocks.
4. Run a full strategic/NDY analysis before using the plan for any decision.
