# TSA 20 constraint register — Morice

Source: Morice TSA AAC Rationale, March 2015; Morice TSA Data Package, July 2013; BC TSA page for the 2025 FNWL N2M adjustment.

**Principle:** The official reconstructed THLB (648,956 ha) already embeds the land-base netdowns, including operability, riparian, WTR, caribou, VQO, seral and road exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 20 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 1,395,081 m3/yr from 2025-06-18, after the FNWL N2M adjustment. The 2015 determination set 1,900,000 m3/yr for 2015-2020 (maximum 1,600,000 m3/yr live) and 1,600,000 m3/yr thereafter. | **applied** | tsa20_tactical/summary.json |
| Mill set | BC-SAW-680 (Houston), BC-SAW-352 (Smithers), BC-SAW-384 (Burns Lake). | **applied** | scenarios/industrial/tsa20_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 13,950,810 m3 over 10 years at 1,395,081 m3/yr. | **applied** | tsa20_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 829 component bridges (197.4 km), 10,522.2 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa20_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC from 2025-06-18 | **1,395,081 m³/yr** |
| AAC 2015-2020 | 1,900,000 m³/yr |
| Live maximum 2015-2020 | 1,600,000 m³/yr |
| AAC 2020-2025 | 1,600,000 m³/yr |

No current partitions. The 2015 live maximum applied only to 2015-2020.

## Deferred spatial layers

| Constraint | TSA 20 rule / value | Status | Consequence |
|---|---|---|---|
| Caribou draft WHAs and UWR | Draft WHAs for the Tweedsmuir and Telkwa herds and a draft UWR for the Takla herd are not legally established; they were not in the base case. Telkwa forest cover requirements are modelled. | **deferred** | No draft caribou WHA/UWR constraint is applied. |
| Grizzly bear road density | Road density above 0.6 km/km2 is associated with grizzly population decline; four road-density scenarios were analysed but no limit was applied. | **deferred** | No grizzly road-density cap is applied. |
| Fisher habitat | Fisher is red-listed in the sub-boreal zone; habitat suitability declines with open (logged <12 years) area. | **deferred** | No fisher habitat constraint is applied. |
| Visual quality objectives | Preservation 0%, retention 1.5%, partial retention 7%, modification 18%, maximum modification 30%; 5 m green-up. | **deferred** | No visual quality cap is applied. |
| Old seral and old-growth retention | Old seral targets by landscape unit/BEC zone; low-BEO landscape units were modelled at 33% of target. | **deferred** | No seral/old-growth constraint is applied. |
| Riparian and WTR verification | Riparian buffers and WTR 3% effective are embedded; actual WTR is 15%, equivalent to about 7% after overlap. | **deferred** | The official THLB is used as-is; riparian/WTR are not re-verified spatially. |
| First Nations cultural areas | Lake Babine Nation traditional-use cabin and interim treaty lands, and Wet'suwet'en areas under the Unist'et'en blockade (about 80,000 ha, 43,000 ha in the THLB), are not spatially excluded. | **deferred** | The plan may harvest in areas of cultural concern. |
| MPB dead pine salvage | The base case assumed 67% of first-five-year harvest from dead pine-leading stands, but recent harvest was 18% dead pine; shelf life is 15 years. | **deferred** | No dead pine salvage volume is modelled. |
| Operability and cable systems | No cable harvesting has been demonstrated in 40 years; the 19,877 ha operability exclusion is accepted. No cable-sensitive block attribute is local. | **deferred** | The plan does not enforce the operability/cable profile. |

### Data availability

| Layer | Status |
|---|---|
| TSA 20 2015 AAC rationale | present (20ts15ra.pdf and extracted text, March 2015) |
| TSA 20 2013 data package | present (20tsdp13.pdf and extracted text, July 2013) |
| TSA 20 2008 data package | present (Morice_DPackage_AB2.pdf and extracted text) |
| TSA 20 2025 FNWL adjustment | documented on the BC TSA page; no separate rationale fetched |
| TSA 20 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2014 THLB layer, 648,956 ha) |
| Visual quality objectives | missing |
| OGMA / seral | missing (seral/old-growth targets not spatial) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing |
| Wildlife tree patches | missing (3% reduction embedded) |
| Caribou | missing |
| Grizzly | missing |
| Fisher | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 20 rule / value | Status | Consequence |
|---|---|---|---|
| Dead potential volume | Not accounting for dead potential (grade 3/5) understated short/mid-term supply by 5.5%. | **deferred** | The live tactical plan does not add dead potential. |
| Wildlife tree retention | Actual WTR is 15% vs the 3% effective assumption; the correction reduces mid-term supply about 1% and long-term about 4%. | **deferred** | The AAC already reflects the WTR adjustment. |
| Inventory and existing-stand volume uncertainty | The VRI and existing-stand volumes have uncertainty; a re-inventory was expected in 2017. | **deferred** | The tactical plan uses the compiled TSR curves. |
| FNWL N2M adjustment | The 2025 FNWL N2M adjustment reduced the AAC to 1,395,081 m3/yr; the adjustment rationale was not fetched. | **deferred** | The plan uses the post-FNWL total AAC. |
| MPB shelf life | Beetle-killed trees are assumed usable for 15 years; the base case and AAC depend on that shelf life. | **deferred** | No shelf-life decay is modelled in the live plan. |

## Not modelled

| Constraint | TSA 20 rule / value | Status | Consequence |
|---|---|---|---|
| Climate change | Climate change is expected to affect growth, fire and pests; no adjustment was made. | **not modelled** | No climate adjustment is applied. |
| Partial harvesting / alternative silviculture | The base case assumes clearcuts with reserves; partial harvesting is not modelled. | **not modelled** | No partial-cutting system is modelled. |
| Future forest health | Future MPB, spruce beetle and other disturbance are not modelled beyond the existing dead pine. | **not modelled** | No future forest-health adjustment is applied. |
| Community watershed ECA | No designated community watersheds are identified in the local data package; no ECA constraint was modelled. | **not modelled** | No community-watershed ECA cap is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Area-based tenures (woodlots, community forest agreements, First Nations woodland licences) |
| Economic and physical operability (19,877 ha excluded above 1,360 m, unstable terrain or slopes >40%) |
| Riparian reserve and management zones (buffer widths by stream/wetland/lake class) |
| Wildlife tree retention (21,456 ha net; effective 3% of THLB) |
| Tweedsmuir caribou natal areas (260 ha net) and Takla mountain caribou winter range (480 ha net) |
| Scenic areas and visual quality objectives |
| Cutblock adjacency (maximum 25% of THLB below 3 m) |
| Old seral/old-growth retention targets by landscape unit and BEC zone |
| Roads, trails and landings (highway/mainline/operational/in-block widths) |
| Low-site and problem forest types |
| Cultural heritage resources (largely captured through riparian/WTP overlaps) |
| MPB dead pine (outside the live AAC) |

The official reconstructed THLB is **648,956 ha**;
AFLB is **932,612 ha**.

## Live/dead

**no_current_live_dead_partition** — The 2015-2020 AAC had a 1,600,000 m3/yr live maximum; the post-2020 AAC has no live/dead partition. The current 1,395,081 m3/yr is treated as live.

## Conclusion

The TSA 20 land-base netdowns are embedded in the official THLB. Applied constraints are the 1,395,081 m3/yr AAC, the three-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. Caribou draft WHA/UWR, grizzly road density, fisher, VQO, seral/old growth, riparian/WTR, First Nations cultural areas, MPB dead pine and operability are deferred because the local payloads are missing. Dead potential, WTR, inventory, FNWL N2M and MPB shelf life are deferred aspatial constraints; climate, partial harvesting, future forest health and community-watershed ECA are not modelled.
