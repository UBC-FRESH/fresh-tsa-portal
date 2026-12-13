# TSA 43 constraint register — Nass

Source: Nass TSA Data Package, November 2019.

This register ports the TSA 23/29/30/31/38/39/40/41 constraint-stack method to
TSA 43. It separates constraints embedded in the official THLB, constraints
applied in the 10-year tactical build, spatial constraints deferred for
missing local payloads or access, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (189,174 ha) already embeds the land-base netdowns, including OGMA, UWR, riparian, WTR and deciduous-leading exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 43 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and accessible partition | Total AAC 865,000 m3/yr, including a 200,000 m3/yr Upper Nass partition. The Upper Nass partition is deferred (no road access); the plan covers the accessible 665,000 m3/yr. | **applied_accessible_only** | tsa43_tactical/summary.json |
| Deciduous exclusion | Deciduous-leading stands are excluded from the THLB per the DPKG; the tactical pool is conifer-leading only. | **applied** | scenarios/industrial/tsa43_tactical/candidate_blocks.csv |
| Mill set (option A) | BC-SAW-1437 (Kitwanga) and BC-SAW-987 (Terrace). | **applied** | scenarios/industrial/tsa43_tactical/facilities.csv |
| Ten-year tactical plan | 1,676-block conifer pool; FHOPS optimal. 6,650,000 m3 over 10 years at 665,000 m3/yr. | **applied** | tsa43_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 1,676 blocks, 108 component bridges (23.7 km), 2,023 km spurs, 2 mills. | **applied** | scenarios/industrial/tsa43_tactical/route_summary.json |

## AAC partitions

| Item | Value |
|---|---:|
| Total AAC | **865,000 m³/yr** |
| Upper Nass partition | **200,000 m³/yr** |
| Accessible AAC | **665,000 m³/yr** |

The Upper Nass 200,000 m3/yr partition is deferred because there is no road access and the cost of developing access has been prohibitive. The tactical plan covers the accessible 665,000 m3/yr.

## Deferred spatial layers

| Constraint | TSA 43 rule / value | Status | Consequence |
|---|---|---|---|
| Upper Nass partition access | 200,000 m3/yr partition attributable to the Upper Nass portion; no road access and access development has been historically prohibitive. | **deferred** | The 200,000 m3/yr Upper Nass partition is not included in the tactical plan; only the accessible 665,000 m3/yr is covered. |
| Visual quality objectives | Table 29: Preservation 0-1%, Retention 1.1-5%, Partial retention 5.1-15%, Modification 15.1-25% by VAC; visually effective green-up by slope. | **deferred** | No per-visual-polygon cap is applied. |
| Adjacency / patch size | Maximum 35% of THLB below 3 m height within a landscape unit and BEC subzone; three-pass harvest system. | **deferred** | No 35% adjacency cap is applied. |
| Hydrologic stability / ECA | Table 24: maximum ECA thresholds 20-35% for Schedule B watersheds. | **deferred** | No ECA constraint is applied. |
| Ungulate winter range | Mountain goat U-6-002: 71,355 ha no harvest; moose U-6-018: 9,701 ha no harvest forage, 38,144 ha retain 30% mature+old canopy. | **deferred** | The official THLB is used as-is; UWR is not re-verified spatially. |
| Grizzly bear WHA | Grizzly bear WHA 6-282, 60,589 ha. | **deferred** | No grizzly WHA constraint is applied. |
| Old growth / seral | OGMA 34,739 ha excluded; Table 14 seral stage requirements by NDT/BEO. | **deferred** | The official THLB is used as-is; seral/OGMA is not re-verified spatially. |
| Wildlife tree retention | Minimum 3.5% retention per block and 7% of the annual cutblock area; WTR reserve 971 ha. | **deferred** | No within-block WTR haircut is applied. |
| Riparian and ESA spatial verification | Table 18 riparian reserve/management-zone reductions (32,375 ha); ESA reductions are part of the THLB netdown. | **deferred** | The official THLB is used as-is; the netdown is not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 43 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 28,038-row model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR | missing (embedded in THLB) |
| Grizzly | missing |
| Wildlife tree patches | missing |
| Upper Nass partition | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 43 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 29: 6,284 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Mixed deciduous reduction | Proportionate reduction in the volume table for the deciduous component of conifer-leading stands that is not expected to be utilized. | **deferred** | The plan uses conifer-leading blocks only; mixed-wood deciduous volume is not separately reduced. |
| Dead potential volume | Average 9.8% dead potential volume; growth and yield models do not incorporate dead tree volumes. | **deferred** | No dead-potential recovery target or grade adjustment is applied. |

## Not modelled

| Constraint | TSA 43 rule / value | Status | Consequence |
|---|---|---|---|
| Pine mushroom habitat | Pine mushroom habitat areas are tracked; the DPKG notes operational considerations. | **not modelled** | No pine mushroom constraint is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable / no road access |
| Sites with low timber-growing potential |
| Unmerchantable forest types |
| Deciduous-leading stands |
| Roads, trails and landings |
| Cultural heritage / archaeological sites |
| Riparian reserve and management zones (Table 18) |
| Ungulate winter range (mountain goat U-6-002, moose U-6-018) |
| Grizzly bear wildlife habitat area 6-282 |
| Old growth management areas (Table 15) |
| Wildlife tree retention areas |
| Community watershed (Kas Mintl Am Hawak) |
| Growth and yield permanent sample plots |

The official reconstructed THLB is **189,174 ha**;
AFLB is **639,368 ha**.

## Live/dead

**no_dead_partition** — The 2019 DPKG has no live/dead AAC partition; the average dead potential is 9.8% and is not in the growth and yield models.

## Conclusion

The TSA 43 land-base netdowns are embedded in the official THLB. Applied constraints are the accessible AAC, deciduous exclusion, option A mills, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. The Upper Nass partition, visual, adjacency, hydrology/ECA, UWR, grizzly, old growth/seral, WTR and riparian/ESA layers are deferred because the local payloads are missing or access is unavailable. NRL, mixed deciduous and dead potential are deferred aspatial constraints.
