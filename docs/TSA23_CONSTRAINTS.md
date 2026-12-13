# TSA 23 constraint register — 100 Mile House

Source: 100 Mile House TSA AAC Rationale, November 2013; 100 Mile House TSA Data Package, 2012; BC TSA page for the 2018 AAC and 2014 Clinton CFA adjustment.

**Principle:** The official reconstructed THLB (670,372 ha) already embeds the land-base netdowns, including OGMA, riparian, UWR, VQO, seral, non-commercial cover and road exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 23 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 967,805 m3/yr from 2018-11-07, of which no more than 477,707 m3/yr is attributable to live trees. The 2013 determination set 2,000,000 m3/yr for 2013-2018 (live max 500,000) and 1,000,000 m3/yr thereafter (live max 500,000); the Clinton CFA reduced it to 967,805. | **applied** | tsa23_tactical/summary.json |
| Live partition | Maximum 477,707 m3/yr live; the live plan uses exactly 477,707 m3/yr. | **applied** | tsa23_tactical/summary.json |
| Mill set | BC-SAW-697 (100 Mile House), BC-SAW-810 (100 Mile House). | **applied** | scenarios/industrial/tsa23_tactical/facilities.csv |
| Ten-year live tactical plan | 20,000-block sample; FHOPS optimal. 4,777,070 m3 live over 10 years at 477,707 m3/yr. | **applied** | tsa23_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 1,188 component bridges (291.6 km), 7,782.5 km spurs, 2 mills. | **applied** | scenarios/industrial/tsa23_tactical/route_summary.json |

## AAC and live/dead partition

| Item | Value |
|---|---:|
| AAC from 2018-11-07 | **967,805 m³/yr** |
| AAC 2013-2018 | 2,000,000 m³/yr |
| Live maximum | 477,707 m³/yr |
| Dead component | 490,098 m³/yr |

The 2013 two-tier AAC was 2.0M (live max 500k) for 2013-2018 and 1.0M (live max 500k) thereafter; the Clinton CFA reduced it to 967,805 with a 477,707 live maximum.

## Deferred spatial layers

| Constraint | TSA 23 rule / value | Status | Consequence |
|---|---|---|---|
| Dead-volume component | The AAC is 967,805 m3/yr with a 477,707 m3/yr live maximum; the remaining 490,098 m3/yr is dead volume. Dead pine has a 15-year shelf life and 41 million m3 was killed. | **deferred** | The tactical plan covers only the 477,707 m3/yr live partition; the 490,098 m3/yr dead component is not modelled. |
| OGMA verification | Permanent/rotating OGMAs are excluded; 7,859 ha of OGMA were included in the THLB in the base case, a 1% overestimate. | **deferred** | The plan may harvest in OGMA; the AAC already reflects the 1% reduction. |
| Riparian and lakeshore verification | Riparian 1.3% and lakeshore management zones 0.7% were applied as area reductions without comprehensive riparian mapping. | **deferred** | The plan does not re-verify riparian/lakeshore retention. |
| UWR U-5-003 | GAR Order U-5-003 (2004, amended 2007) establishes ungulate winter range and general wildlife measures. | **deferred** | No UWR constraint is applied beyond the THLB netdown. |
| Visual quality objectives | Scenic areas and VQOs are established under the Cariboo-Chilcotin LUP; accepted as modelled in the base case. | **deferred** | No visual quality cap is applied. |
| Community watershed | One designated community watershed is managed through FSP commitments; accepted as modelled in the base case. | **deferred** | No community-watershed ECA cap is applied. |
| Seral and old-growth targets | Cariboo-Chilcotin LUP old-seral and landscape-level biodiversity targets; transitional OGMAs expire in 2030. | **deferred** | No seral/old-growth constraint is applied. |
| First Nations cultural areas | Canim Lake Band requested four watersheds closed and wider riparian buffers; Skeetchestn requested wider buffers in the Deadman River watershed. | **deferred** | No cultural-area closure is applied. |
| MPB dead pine salvage | The base case assumed dead pine remains commercial for 15 years; salvage focus was central to the 2.0M/1.0M two-tier AAC. | **deferred** | No dead pine salvage volume is modelled. |
| Marginally economic forest types | Problem forest types are included in the THLB and contribute significantly to the mid-term supply. | **deferred** | The plan does not enforce the marginally economic harvest profile. |

### Data availability

| Layer | Status |
|---|---|
| TSA 23 2013 AAC rationale | present (23ts13ra.pdf and extracted text, November 2013) |
| TSA 23 2012 data package | present (23tsdp12.pdf and extracted text) |
| TSA 23 2018 AAC adjustment | documented on the BC TSA page; no separate rationale fetched |
| TSA 23 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2014 THLB layer, 670,372 ha) |
| Dead volume | missing (compiled dataset has live volume only) |
| Visual quality objectives | missing |
| OGMA | missing |
| Riparian | missing (aspatial reduction embedded) |
| UWR / WHA | missing |
| Wildlife tree patches | missing |
| Community watersheds | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 23 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | NRL was underestimated by 15,000 m3/yr because small-scale salvage did not occur; this is 0.8% short-, 1.7% mid- and 0.9% long-term. | **deferred** | The AAC already reflects the NRL adjustment; the tactical plan uses live curves. |
| Area-based tenures | Excluding the unissued 65,446 ha CFA and 1,200 ha woodlot understated the base case by 22,000 m3/yr (1-2%). | **deferred** | The AAC already reflects the +22,000 m3/yr adjustment. |
| MPB mortality estimates | Not using the revised MPB mortality estimates understated the mid-term by 20,000 m3/yr (about 2%). | **deferred** | The AAC already reflects the +20,000 m3/yr adjustment. |
| Log grade / dead potential | Not accounting for dead potential understated short/mid-term supply by about 5%. | **deferred** | The live plan does not add dead potential. |
| Future road density | Road density has increased up to twice the historic level; the 1% future road reduction underestimates long-term alienation. | **deferred** | No additional future-road reduction is applied. |
| Site productivity and natural regeneration | New provincial site productivity mapping and natural regeneration of unsalvaged dead pine stands are not in the base case; both are unquantified positive pressures. | **deferred** | No productivity/regeneration adjustment is applied. |

## Not modelled

| Constraint | TSA 23 rule / value | Status | Consequence |
|---|---|---|---|
| Spatial harvest block patterns | The base case model did not simulate harvest block patterns or spatial constraints, likely overestimating flexibility. | **not modelled** | The tactical plan is a volume/route screen, not a spatial schedule. |
| Climate change | Climate change is expected to affect growth, fire and pests; no adjustment was made. | **not modelled** | No climate adjustment is applied. |
| Partial harvesting / alternative silviculture | The base case assumes clearcuts with reserves; partial harvesting is not modelled. | **not modelled** | No partial-cutting system is modelled. |
| Future forest health | Spruce bark beetle and other pests continue to cause mortality; future losses are not modelled. | **not modelled** | No future forest-health adjustment is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Area-based tenures (Clinton CFA and woodlot; the unissued 65,446 ha CFA + 1,200 ha woodlot were excluded in error) |
| Existing and future roads, trails and landings (2.25% existing CFLB reduction; 1% future reduction) |
| Non-commercial cover (aspen/birch included; juniper, whitebark pine and cottonwood excluded) |
| Old growth management areas (permanent/rotating excluded; transitional not excluded; 7,859 ha of OGMA in THLB) |
| Riparian reserves (1.3%) and lakeshore management zones (0.7%) |
| Ungulate winter range U-5-003 |
| Scenic areas and visual quality objectives |
| Designated community watershed |
| Old seral and landscape-level biodiversity targets (Cariboo-Chilcotin LUP) |
| Wildlife tree retention and stand-level biodiversity |
| MPB dead pine (41 million m3 killed; 15-year shelf life; outside the live AAC) |
| Marginally economic forest types (included in the THLB) |

The official reconstructed THLB is **670,372 ha**;
AFLB is **839,789 ha**.

## Live/dead

**dead_component_deferred** — The AAC has a 477,707 m3/yr live maximum and a 490,098 m3/yr dead component; the compiled dataset is live-only, so the tactical plan covers the live partition.

## Conclusion

The TSA 23 land-base netdowns are embedded in the official THLB. Applied constraints are the 967,805 m3/yr AAC, the 477,707 m3/yr live maximum, the two-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS live tactical plan. The 490,098 m3/yr dead component is deferred because the compiled dataset has live volume only. OGMA, riparian/lakeshore, UWR, VQO, community watershed, seral, First Nations cultural areas, MPB dead pine and marginally economic types are deferred because the local payloads are missing. NRL, area-based tenures, MPB mortality, log grade, future roads and site productivity are deferred aspatial constraints; spatial block patterns, climate, partial harvesting and future forest health are not modelled.
