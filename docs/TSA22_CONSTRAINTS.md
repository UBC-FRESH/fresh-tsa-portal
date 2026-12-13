# TSA 22 constraint register — Okanagan

Source: Okanagan TSA AAC Rationale, January 2022; Okanagan TSA Data Package, December 2017.

**Principle:** The official reconstructed THLB (760,781 ha) already embeds the land-base netdowns, including parks, terrain stability, OGMA, WHA/UWR, very dry sites, riparian/WTR, community watersheds and the national park reserve. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 22 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 2,462,800 m3/yr effective 2022-01-27; 20% below the current 3,078,405 m3/yr and 7% below the 2006 pre-MPB AAC. No partitions. | **applied** | tsa22_tactical/summary.json |
| Mill set | BC-SAW-74 (Coldstream), BC-SAW-178 (Armstrong), BC-PLY-1434 (Armstrong), BC-PLY-473 (Lumby). | **applied** | scenarios/industrial/tsa22_tactical/facilities.csv |
| Ten-year tactical plan | 22,989-block pool; FHOPS optimal. 24,628,000 m3 over 10 years at 2,462,800 m3/yr. | **applied** | tsa22_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 22,989 blocks, 2,486 component bridges (492.2 km), 11,291.8 km spurs, 4 mills. | **applied** | scenarios/industrial/tsa22_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC from 2022-01-27 | **2,462,800 m³/yr** |
| Current AAC before determination | 3,078,405 m³/yr |
| 2006 pre-MPB AAC | 2,650,000 m³/yr |
| Partitions | None |

No partitions in the 2022 determination. The AAC is 20% below the current AAC and 7% below the 2006 pre-MPB AAC.

## Deferred spatial layers

| Constraint | TSA 22 rule / value | Status | Consequence |
|---|---|---|---|
| Old growth management areas | OGMAs are spatially established but not legal; licensees have not harvested them and they are excluded from the THLB. No additional adjustment was made. | **deferred** | The plan may harvest in areas proposed for old-growth retention. |
| WHA and UWR verification | 126 WHAs and 5 UWRs; Syilx additional WHA/UWR concerns would reduce the THLB 2.91% and 2.81%, respectively. | **deferred** | The plan does not verify the WHA/UWR netdown or the additional First Nations proposals. |
| Mountain caribou and grizzly habitat | Caribou WHAs 8-226 to 8-230 and UWR u-3-005 are excluded; UWR u-8-004 has 21,366 ha THLB unconstrained; 12 grizzly WHAs (4,965 ha) prohibit harvest. Syilx requested a 2% caribou reduction and 500 m grizzly road buffers. | **deferred** | No additional caribou or grizzly constraint is applied. |
| Community watersheds | 57 community watersheds (358,371 ha; 153,252 ha THLB). The base case modelled 30% <6 m; the regional hydrologist's recovery curves reduce the AAC about 2%. | **deferred** | No watershed ECA cap is applied to the tactical plan; the AAC already reflects the 2% reduction. |
| Peachland community watershed | 12,470 ha watershed with 6,769 ha THLB (0.9%); joint planning with Syilx is underway. | **deferred** | No Peachland-specific harvest constraint is applied. |
| Birch Creek Syilx forestry practices | Modelling Syilx standards in Birch Creek reduces timber supply about 0.46%. | **deferred** | No Birch Creek alternative-silviculture constraint is applied; the AAC already reflects the 0.46% reduction. |
| Cultural heritage resources | Additional cultural heritage sites may reduce timber supply by more than 2.27%. | **deferred** | No additional cultural-heritage exclusion is applied; the AAC already reflects the 2.27% reduction. |
| Williamson's sapsucker habitat | Provincial best management practices reduce the base case about 0.03%. | **deferred** | No sapsucker constraint is applied. |
| National park reserve | Proposed South Okanagan-Similkameen NPR: 27,322 ha draft area, 945 ha THLB (0.1%). Licensees are directed not to apply for cutting permits. | **deferred** | No NPR exclusion is applied; the AAC already reflects the 0.1% reduction. |
| Very dry sites and dry-belt management | Very dry Bunchgrass/IDF/PP sites are excluded from the THLB, but some harvesting occurs for wildfire risk; the Interior Douglas-fir strategy is in development. | **deferred** | The plan does not enforce the very-dry/dry-belt harvest profile. |

### Data availability

| Layer | Status |
|---|---|
| TSA 22 2022 AAC rationale | present (22tsra_2022.pdf and extracted text, January 2022) |
| TSA 22 2017 data package | present (22ts_dp_2017_Dec_22.pdf and extracted text) |
| TSA 22 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2023 THLB layer, 760,781 ha) |
| Visual quality objectives | missing |
| OGMA | missing |
| Riparian | missing (13% aspatial reduction embedded) |
| UWR / WHA | missing |
| Wildlife tree patches | missing (13% aspatial reduction embedded) |
| Community watersheds | missing |
| Caribou | missing |
| Grizzly | missing |
| Cultural heritage | missing |
| National park reserve | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 22 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | The published base case had an NRL error; the corrected base case is 28,663 m3/yr lower (2.62M first decade, 2.43M second, 2.26M remainder). | **deferred** | The AAC already reflects the corrected NRL; the tactical plan uses the compiled curves. |
| Permanent access structures | Class 2 roads misclassified as class 3 overestimated the THLB by 1,650 ha (0.22%). | **deferred** | The AAC already reflects the 0.22% reduction. |
| Armillaria root rot | Managed-stand OAFs did not account for armillaria; accounting for it reduces timber supply about 0.74%. | **deferred** | The AAC already reflects the 0.74% reduction. |
| Research areas | Harvesting is unlikely in research areas in the short term; this overestimates supply about 0.1%. | **deferred** | The AAC already reflects the 0.1% reduction. |
| Waste reporting / grade 4 | Some volume reported as waste should be charged to the AAC; grade 4 credit can allow harvesting above the AAC. No adjustment was made. | **deferred** | No waste/grade 4 adjustment is applied. |
| Cedar utilization | The appraisal manual uses a 15 cm minimum top diameter for cedar, but the analysis used 10 cm. | **deferred** | No cedar utilization adjustment is applied. |

## Not modelled

| Constraint | TSA 22 rule / value | Status | Consequence |
|---|---|---|---|
| Climate change | Projected warming and drying are expected to affect growth, fire and water; no adjustment was made. | **not modelled** | No climate adjustment is applied. |
| Partial harvesting / Syilx forestry standards | The base case is clearcut with reserves; Syilx alternative practices are only reflected through the Birch Creek reduction. | **not modelled** | No broad partial-cutting or Syilx-standard scenario is modelled. |
| Range and forage practices | Strip harvesting and grass seeding are used to meet forage objectives; no timber supply adjustment was made. | **not modelled** | No range/forage constraint is applied. |
| Carbon sequestration | A carbon analysis was completed; no adjustment was made to the AAC. | **not modelled** | No carbon objective is included. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Area-based tenures (community forest agreements, woodlots, First Nations woodland licences) |
| Parks and Crown reserves (188,759 ha; 12.5% of the CMFLB) |
| Permanent access structures and roads (1,650 ha overestimate; 0.22%) |
| Terrain stability and ESA1 (all unstable, 20% of potentially unstable, all ESA1 removed) |
| Non-merchantable forest types (excluded, except previously harvested stands) |
| Old growth management areas (spatially established, not legal, excluded) |
| Wildlife habitat areas (126) and ungulate winter ranges (5), including caribou WHAs 8-226 to 8-230, UWR u-3-005 and 12 grizzly WHAs (4,965 ha) |
| Very dry sites (Bunchgrass, Interior Douglas-fir and Ponderosa Pine) |
| Riparian management and wildlife tree retention (13% aspatial reduction; 109,887 ha) |
| Community watersheds (57; 358,371 ha; 153,252 ha or 20% of THLB) |
| National park reserve (945 ha THLB; 0.1%) |
| Research installations |
| MPB dead pine and grade 4 volume |

The official reconstructed THLB is **760,781 ha**;
AFLB is **1,505,437 ha**.

## Live/dead

**no_live_dead_partition** — No live/dead partition; MPB dead pine and grade 4 are separate operational matters.

## Conclusion

The TSA 22 land-base netdowns are embedded in the official THLB. Applied constraints are the 2,462,800 m3/yr AAC, the four-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. OGMA, WHA/UWR, caribou/grizzly, community watersheds, Peachland, Birch Creek, cultural heritage, sapsucker, the national park reserve and very dry sites are deferred because the local payloads are missing. NRL, roads, root rot, research areas, waste/grade 4 and cedar utilization are deferred aspatial constraints; climate, partial harvesting, range practices and carbon are not modelled.
