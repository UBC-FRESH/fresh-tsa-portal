# TSA 45 constraint register — Cascadia

Source: Cascadia TSA Rationale for AAC Determination, January 23, 2020.

This register ports the TSA 23/29/30/31/38/39/40/41/43/44 constraint-stack
method to TSA 45. It separates constraints embedded in the official THLB,
constraints applied in the 10-year tactical build, spatial constraints
deferred for missing local payloads, and aspatial constraints not modelled.

**Principle:** The official reconstructed THLB (86,258 ha) already embeds the land-base netdowns, including OGMA, riparian, WTR, recreation and wildlife reductions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 45 rule / value | Status | Evidence |
|---|---|---|---|
| AAC and aggregate partition | Current AAC 346,920 m3/yr. The 2020 rationale partitions 356,230 m3/yr across four BCTS business areas; the aggregate is modelled here. | **applied_aggregate** | tsa45_tactical/summary.json |
| Dead potential exclusion | Dead potential volume is excluded, consistent with the 2020 rationale. | **applied** | tsa45_tactical/summary.json |
| Mill set | BC-SAW-810, BC-SAW-697, BC-SAW-506, BC-SAW-1009. | **applied** | scenarios/industrial/tsa45_tactical/facilities.csv |
| Ten-year tactical plan | 2,796-block conifer pool; FHOPS optimal. 3,469,200 m3 over 10 years at 346,920 m3/yr. | **applied** | tsa45_tactical/summary.json |
| Native TSR harvest ages and utilization | Use the compiled-tsr TSR curves and native treatment ages; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 2,796 blocks, 182 component bridges (158.5 km), 955.7 km spurs, 4 mills. | **applied** | scenarios/industrial/tsa45_tactical/route_summary.json |

## AAC partitions

| Item | Value |
|---|---:|
| Current AAC | **346,920 m³/yr** |
| 2020 rationale AAC | 356,230 m³/yr |
| TKO Kootenay | 98,769 m³/yr |
| TOC Okanagan-Columbia | 61,354 m³/yr |
| TCC Cariboo-Chilcotin | 64,022 m³/yr |
| TSK Skeena | 122,775 m³/yr |

The tactical plan meets the aggregate 346,920 m3/yr; the four business-area partitions are documented but not spatially enforced.

## Deferred spatial layers

| Constraint | TSA 45 rule / value | Status | Consequence |
|---|---|---|---|
| Four business-area partitions | 2020 AAC partitions: TKO 101,420; TOC 63,000; TCC 65,740; TSK 126,070 m3/yr. Scaled to the current 346,920 AAC: TKO 98,769; TOC 61,354; TCC 64,022; TSK 122,775 m3/yr. | **deferred** | The tactical plan meets the aggregate AAC but does not spatially enforce the four business-area partitions. |
| Old growth / OGMA | OGMA removals: TCC 3,945 ha; TSK 5,716 ha; TKO 26,974 ha; TOC 6,849 ha; seral-stage retention constraints in the business-area base cases. | **deferred** | The official THLB is used as-is; OGMA/seral is not re-verified spatially. |
| Visual quality objectives | Objectives for visual resources; VQO polygons tracked in the business-area base cases. | **deferred** | No per-visual-polygon cap is applied. |
| Adjacency / green-up | Objectives for cutblock adjacency and green-up in the business-area base cases. | **deferred** | No adjacency/green-up cap is applied. |
| Riparian and WTR | Riparian reserves/management zones and wildlife tree retention are part of the THLB netdown. | **deferred** | The official THLB is used as-is; riparian/WTR is not re-verified spatially. |
| Ungulate winter range / caribou / moose / grizzly | Wildlife habitat areas and UWR for mountain caribou, moose, mule deer and grizzly; cumulative effects framework for moose. | **deferred** | No species-specific habitat constraint is applied. |
| Community watersheds | Community watershed objectives in the business-area base cases. | **deferred** | No community watershed constraint is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 45 AAC rationale | present (45tsra_2020.pdf and extracted text) |
| TSA 45 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 57,080-row model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / wildlife | missing |
| Wildlife tree patches | missing |
| Business-area membership | missing |
| Community watershed | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 45 rule / value | Status | Consequence |
|---|---|---|---|
| Unsalvaged losses | Unsalvaged losses were considered in the business-area base cases; the rationale does not report a single TSA-wide NRL number. | **deferred** | The tactical plan does not deduct a TSA-wide NRL. |
| Variable retention / partial cutting | Stand-level retention is applied operationally; the rationale references WTR and riparian retention rather than a single TSA-wide percentage. | **deferred** | No retention volume adjustment is applied. |

## Not modelled

| Constraint | TSA 45 rule / value | Status | Consequence |
|---|---|---|---|
| Business-area spatial partition enforcement | The AAC is apportioned across the four BCTS business areas. | **not modelled** | The tactical model enforces the aggregate AAC only; business-area membership is not assigned. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the Forest Service for timber supply |
| Non-forest types |
| Environmentally sensitive areas (ESA) |
| Areas considered inoperable / unstable terrain |
| Sites with low timber-growing potential |
| Unmerchantable forest types |
| Roads, trails and landings |
| Recreation areas and mapped trails (666 ha) |
| Riparian reserves and management zones |
| Wildlife tree retention areas |
| Ungulate winter range / mountain caribou and moose habitat |
| Old growth management areas: TCC 3,945 ha; TSK 5,716 ha; TKO 26,974 ha; TOC 6,849 ha |
| Seral-stage retention constraints in the business-area base cases |

The official reconstructed THLB is **86,258 ha**;
AFLB is **215,437 ha**.

## Live/dead

**no_dead_partition** — Dead potential volume is excluded, consistent with the 2020 AAC rationale.

## Conclusion

The TSA 45 land-base netdowns are embedded in the official THLB. Applied constraints are the aggregate AAC, dead-potential exclusion, the four-mill set, native TSR ages, the multi-mill route, and the 10-year FHOPS tactical plan. The four business-area partitions, OGMA/seral, VQO, adjacency/green-up, riparian/WTR, UWR/wildlife and community watershed layers are deferred because the local payloads or business-area membership are missing. Unsalvaged losses and variable retention are deferred aspatial constraints.
