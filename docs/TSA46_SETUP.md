# TSA 46 setup — GBR North

Status: **screening 10-year spatial-THLB tactical plan complete**. Option C now
includes a spatial THLB reconstruction, not just block geometry. The full
FEMIC/VRI fragment geometry and the FEMIC `thlb_calibrated_checkpoint` are
joined to create a per-block THLB pattern, calibrated to the published
AAC/MAI target. The result remains **screening-only**, not a TSR base case or
an operational plan.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 46 — GBR North |
| Region | Coast |
| AAC | **803,000 m³/yr** |
| Effective date | 2017-01-01 |
| AAC partition — Crown land, North Island Central Coast, outside Owikeno Lake | 468,600 m³/yr |
| AAC partition — western redcedar/yellow cedar, Coast Mountain | 113,200 m³/yr |
| Unpartitioned | 221,200 m³/yr |
| TSA area | 8,699,673 ha |
| Spatial AFLB | **2,375,677 ha** |
| Spatial THLB target | **176,670.2784 ha** |
| Achieved managed area | **176,670.278 ha** |
| NTHLB | 2,199,007 ha |
| Compiled blocks | **169,554** |
| THLB blocks (factor > 0) | **27,672** |
| Geometry coverage | **169,554 / 169,554 (100%)** |
| Candidate sample | **20,000** |

The official FAIB GDB has three active old-TSA vintages totalling **207,622 ha**
THLB; the latest single version (2010 v24) is 113,294 ha. The official layer is
Access Only and is used only for comparison, not as the plan land base.

## Land-base definitions

| Definition | Area |
|---|---:|
| FEMIC public model (predecessor TSR sum) | **268,970 ha** |
| Official FAIB GDB total (three vintages) | **207,622 ha** |
| Portal AAC/MAI target used by this plan | **176,670 ha** |

The FEMIC spatial pattern is calibrated down to the portal AAC/MAI target. The
official GDB is comparison-only; the plan does not use the Access Only layer.

## Spatial THLB reconstruction

The previous model universe used a uniform proportional retention factor
(`1 - 176,670/2,376,233 = 0.925651`) on the synthetic AAC/MAI surface. The
spatial rebuild:

1. Uses the full FEMIC/VRI fragment polygons
   (`fragments_full.geojson`, 169,554 features, EPSG:3005 coordinates
   mislabelled as EPSG:4326).
2. Spatially joins each fragment centroid to the
   `thlb_calibrated_checkpoint.feather` polygons (171,826 rows) to obtain
   `thlb_area / POLYGON_AREA`, `au`, `PROJ_AGE_1` and `OPENING_IND`.
3. Calibrates the raw THLB pattern to the AAC/MAI target:
   `scale = 176,670.2784 / 237,279.0 = 0.744568`; the final managed area is
   176,670.278 ha.
4. Writes per-block `RETENTION = 1 - THLB_FACT` and compiles the dataset with
   `ws4 build` to `compiled-spatial`.

| Reconstruction item | Value |
|---|---:|
| VRI fragments | 169,554 |
| Within-polygon matches | 160,816 |
| Nearest-polygon matches | 8,738 |
| Raw THLB area before calibration | 237,279.0 ha |
| Calibration scale | 0.744568 |
| Achieved THLB | **176,670.278 ha** |
| Managed fragments | 27,672 |
| Compiled fragments (managed + unmanaged) | 197,226 |
| Geometry coverage | **100%** |

The new model has no missing block geometries: all 169,554 compiled blocks have
a VRI centroid. The old 9,041 missing synthetic blocks are not part of the
spatial universe.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-488** (Harmac), **BC-SAW-1153** (Port Hardy), **BC-SAW-711** (Port Hardy) |
| Mill targets | 779,008 / 19,808 / 4,184 m³/yr |
| Live/dead | No live/dead partition documented; single sawlog product |
| AAC | **803,000 m³/yr** |
| Partitions | 468,600 Crown-land + 113,200 cedar; **documented but not enforced spatially** |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of 27,672 THLB blocks |
| Transport | three-mill route with one spur per block and component bridges |

## Constraint register

`docs/TSA46_CONSTRAINTS.md` and
`runtime/industrial/tsa46_setup/constraint_register.json` record the GBR North
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the spatial proxy; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 9 | GBR zoning/EBM, OGMA/old growth, riparian/fish, wildlife, VQO, cultural, watersheds, AAC partition attributes, adjacency |
| Deferred aspatial constraints | 7 | EBM seral targets, VRI uncertainty, species proxies, dead volume/forest health, grade 4/waste, climate/cumulative effects, harvest performance |
| Not modelled | 4 | partial harvesting, future forest health, carbon, community-watershed ECA |

The **published AAC partitions are not enforced** because the model universe
has no district, Owikeno Lake basin or cedar-species attribute. The GBR zoning,
OGMA, riparian, wildlife, VQO, cultural and watershed layers are also missing.

## Route and 10-year plan

| KPI | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **62.27M m³** |
| Candidate area | **128,185.3 ha** |
| Component bridges | **414** |
| Bridge length | **331.9 km** (max 5.91 km) |
| Spur length | **36,502.6 km** |
| Road components | 417 |
| Mills | 3 |
| Transport share of objective | **75.0%** |
| 10-year production | **8,030,000 m³** |
| Annual production | **803,000 m³/yr** (exact every year) |
| `BC-SAW-488` | 7,790,080 m³ total |
| `BC-SAW-1153` | 198,080 m³ total |
| `BC-SAW-711` | 41,840 m³ total |
| Objective | **541,419,977 CAD** |
| Termination | **optimal** |
| Solve / build | 14.0 s / 275.5 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **Screening-only.** The plan is not a TSR base case, an AAC determination or
  an operational plan.
- **The THLB pattern is calibrated to the AAC/MAI target.** It is derived from
  the FEMIC `thlb_calibrated_checkpoint` and scaled to 176,670 ha; it is not an
  official TSR THLB.
- **8,738 fragments use the nearest checkpoint polygon** because their centroid
  did not fall inside a checkpoint polygon. The spatial assignment for those
  slivers is approximate.
- **Origin and silv-state are approximated** from `OPENING_IND` (4,599 planted
  fragments); the FEMIC full model may use a different opening history.
- **The published GBR partitions are not enforced.** The 468,600 Crown-land
  partition (North Island Central Coast, outside Owikeno Lake) and the 113,200
  cedar partition (Coast Mountain) cannot be applied without district, basin
  and species attributes.
- **Transport dominates the objective (75.0%).** Harmac is 507 km from the TSA
  centroid and the local mills are small; the 36,503 km of spurs and 331.9 km
  of component bridges are severe. The objective is not a market result.
- GBR zoning/EBM, OGMA, riparian, wildlife, VQO, cultural, watershed and
  adjacency layers are **deferred**, not satisfied.
- Mill set A (Harmac + two Port Hardy mills) was adopted; the all-10-mill market
  model and the two-mill analogue remain alternatives.

## Evidence

- `runtime/industrial/tsa46_setup/verification.json`
- `runtime/industrial/tsa46_setup/constraint_register.json`
- `runtime/industrial/tsa46_setup/spatial_thlb_reconstruction.json`
- `docs/TSA46_CONSTRAINTS.md`
- `tsa-instances-consistent/tsa-46/ws4/build/compiled-spatial/`
- `tsa-instances-consistent/tsa-46/ws4/geometry/blocks.geojson`
- `tsa46-tsr-instance/output/tsa46_fragments_thlb.parquet`
- `femic/external/femic-tsa46-instance/runtime/tsa46_full_vdyp_20261023/fragments_full.geojson`
- `femic/external/femic-tsa46-instance/runtime/tsa46_full_vdyp_20261023/thlb_calibrated_checkpoint.feather`
- `scenarios/industrial/tsa46_spatial_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-46/ws4/build/tsa46_spatial_tactical/summary.json`
- `data/tsr_reference/tsa-46/327_2016_gbr_regulation.pdf`

## Next steps

1. Fetch the GBR zoning/EBM, OGMA, riparian, wildlife, VQO, cultural, watershed
   and adjacency layers from open BC sources.
2. Add species composition and the Crown-land/Owikeno and cedar partitions.
3. Validate the spatial THLB pattern against the official FAIB GDB and the
   FEMIC model land base; document the 8,738 nearest-polygon assignments.
4. Run a full strategic/NDY analysis before using the plan for any decision.
