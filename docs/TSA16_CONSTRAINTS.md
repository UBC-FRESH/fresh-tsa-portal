# TSA 16 constraint register — Mackenzie

Source: Mackenzie TSA AAC Rationale, May 2023; Klinse-za / Twin Sisters Park AAC Reduction Rationale, June 2024.

**Principle:** The official reconstructed THLB already embeds the land-base netdowns, including OGMA, UWR, riparian, WTR, low-productivity, roads and the Klinse-za park. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 16 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 2,321,476 m3/yr effective 2024-06-20; the May 2023 AAC was 2.39 million m3/yr, reduced by 68,524 m3/yr for the Klinse-za / Twin Sisters Park expansion. | **applied** | tsa16_tactical/summary.json |
| Mill set | BC-SAW-210 (Mackenzie), BC-SAW-1472 (Fort St. James), BC-SAW-383 (Chetwynd), BC-SAW-389 (Prince George). | **applied** | scenarios/industrial/tsa16_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 23,214,760 m3 over 10 years at 2,321,476 m3/yr. | **applied** | tsa16_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 1,068 component bridges (180.1 km), 34,505.3 km spurs, 4 mills. | **applied** | scenarios/industrial/tsa16_tactical/route_summary.json |
| Klinse-za park reduction | The 2024 AAC already excludes the 25,310 ha THLB inside the expanded park; the tactical plan uses the post-park AAC. | **applied** | klinse_za_aac.pdf |

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2024-06-20 | **2,321,476 m³/yr** |
| 2023 AAC | 2,390,000 m³/yr |
| Klinse-za park reduction | 68,524 m³/yr |
| Southwestern partition maximum | 1,170,000 m³/yr |

The southwestern partition cap is 1.17 million m3/yr. The 2024 park reduction removed 25,310 ha of THLB and reduced the AAC by 68,524 m3/yr.

## Deferred spatial layers

| Constraint | TSA 16 rule / value | Status | Consequence |
|---|---|---|---|
| Southwestern geographic partition | A maximum of 1.17 million m3/yr may be harvested in the southwestern partition zone (west of Williston Reservoir and south of Omineca Provincial Park). Historically 72% of the harvest came from this zone, and licensees exceeded the prior partition limit by about 65%. | **deferred** | The cost-minimizing plan is likely to overconcentrate harvest in the southwest; the 1.17 million m3/yr cap is not enforced. |
| OGMA and TAP old-growth areas | OGMA 46,293 ha net is embedded; the Old Growth Technical Advisory Panel identified additional areas in October 2021, and a government decision on their status is pending. | **deferred** | The plan may harvest in TAP-identified old-growth areas. |
| M-KMA, Ingenika IPCA and Chuyaza conservancy | The M-KMA access-management area, the proposed Ingenika IPCA and the Chuyaza (Helicopter Lakes) conservancy are included in the THLB; sensitivities reduce short-term supply 8.3% (M-KMA) and 10% (Ingenika IPCA). | **deferred** | No IPCA/conservancy exclusion is applied. |
| Caribou, fisher and grizzly habitat | Caribou herds (Wolverine, Scott, Kennedy Siding, Graham, Chase, Moberly, Finlay) are at risk; fisher occupancy is low in the southwest; grizzly core security and road density are below/above recovery thresholds in many assessment units. | **deferred** | No species-specific habitat constraint is applied. |
| Fisheries sensitive watersheds | 44 draft FSWs cover about 25% of the THLB; enhanced small-stream retention and ECA thresholds would reduce the harvest 2.5% to 18% depending on the natural-disturbance assumption. The FSWs are not legally established. | **deferred** | No FSW constraint is applied. |
| UWR, VQO and community watersheds | Ungulate winter range, scenic resources/VQOs and community watersheds are accepted factors; local polygons are not in the tactical dataset. | **deferred** | No UWR, visual or watershed cap is applied. |
| Riparian and WTR verification | Riparian reserve/management areas and wildlife tree retention are embedded as aspatial reductions. | **deferred** | The official THLB is used as-is; riparian/WTR are not re-verified spatially. |
| Cable and mixed operability | Cable/mixed systems comprise about 25% of the THLB (35% in the north) but only 11% of the historic harvest; excluding cable-only areas reduces the initial harvest 3%, and excluding cable+mixed in the north reduces it 18%. | **deferred** | The plan does not enforce the cable/mixed harvest profile. |
| Aspen-leading stand partition | Aspen-leading stands are included in the THLB; a separate timber type with >75% deciduous could sustain 63,000 m3/yr. | **deferred** | No aspen partition or priority is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 16 2023 AAC rationale | present (16ts_ra_2023.pdf and extracted text, May 2023) |
| TSA 16 2024 Klinse-za rationale | present (klinse_za_aac.pdf and extracted text, June 2024) |
| TSA 16 2012 data package | present (tsa16_DP_DMK_September_2012_final.pdf and extracted text) |
| TSA 16 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | partial: official 2023 layer covers 81.9% of the target THLB; the instance is 1,500,726 ha vs 1,228,612 ha in the 2023 rationale |
| Southwestern partition | missing |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing |
| Wildlife tree patches | missing (aspatial reduction embedded) |
| Caribou | missing |
| Grizzly | missing |
| Fisher | missing |
| Fisheries sensitive watersheds | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 16 rule / value | Status | Consequence |
|---|---|---|---|
| Blister rust and gall rust | Improved rust estimates reduce mid-term timber supply by about 3.5%. | **deferred** | The tactical plan uses the compiled curves; the AAC already reflects the rust adjustment. |
| Site productivity estimates | Young stand monitoring indicates regenerating spruce site productivity is underestimated; correcting it increases short-term supply 3% and long-term up to 14%. | **deferred** | The tactical plan uses the compiled curves; the AAC already reflects the productivity adjustment. |
| Net quantified adjustment | The 2023 determination found a net underestimation of short-term supply of about 3% (site productivity +3%, rust -3.5% mid-term). | **deferred** | The AAC already reflects the net adjustment; the tactical plan does not reapply it. |
| Genetic worth | Select seed genetic worth is greater than modelled; the long-term benefit is unquantified. | **deferred** | No genetic-gain adjustment is applied. |
| Climate change | Warming and changing precipitation are expected to increase disturbance and reduce future supply; the effect is unquantified. | **deferred** | No climate adjustment is applied. |
| Harvest concentration / risk classes | The TSA has four access/risk classes; the southwest has the highest historic concentration and the lowest fisher occupancy. | **deferred** | The plan does not constrain harvest by risk class. |

## Not modelled

| Constraint | TSA 16 rule / value | Status | Consequence |
|---|---|---|---|
| Partial harvesting / cable expansion | The base case assumes clearcuts with reserves; cable and mixed systems are under-represented in the historic harvest. | **not modelled** | No partial-cutting or cable-expansion scenario is modelled. |
| Carbon sequestration | A carbon analysis was completed; no adjustment was made to the AAC. | **not modelled** | No carbon objective is included. |
| Community watershed ECA | Community watersheds are managed through FSP hydrologic assessments; no explicit ECA constraint was modelled. | **not modelled** | No community-watershed ECA cap is applied. |
| Grade 4 credit | Grade 4 volume delivered to a non-sawlog facility can be adjusted in cut control; the effect is not modelled. | **not modelled** | No grade 4 credit or volume adjustment is modelled. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Excluded and private lands |
| Area-based tenures (CFAs, woodlots, FNWLs) |
| Old growth management areas (62,192 ha gross; 46,293 ha net THLB) |
| Ungulate winter range (high-elevation caribou/goat and other UWR) |
| Wildlife tree retention and reserves (aspatial) |
| Riparian reserve and management areas (aspatial) |
| Low-productivity and inoperable stands |
| Roads, trails and landings |
| Cottonwood-, birch- and willow-leading stands (excluded) |
| Klinse-za / Twin Sisters Park expansion (25,310 ha THLB; 2.1% of THLB; AAC reduced 68,524 m3/yr) |
| Aspen-leading stands (included in the THLB) |
| Cable/mixed operability (about 25% of THLB; not a netdown but a harvest-cost constraint) |

The official reconstructed THLB is **1,500,726 ha**;
AFLB is **3,312,997 ha**. The 2023 rationale reports a
THLB of 1,228,612 ha; the instance's 1,500,726 ha is 22% higher, reflecting the
partial official layer and VRI-derived additions.

## Live/dead

**no_live_dead_partition** — No live/dead partition; the AAC has a southwestern geographic partition instead.

## Conclusion

The TSA 16 land-base netdowns are embedded in the official THLB. Applied constraints are the 2,321,476 m3/yr AAC, the four-mill set, native TSR ages/utilization, the multi-mill route, the Klinse-za park reduction, and the 10-year FHOPS tactical plan. The 1.17 million m3/yr southwestern partition, TAP old growth, M-KMA/Ingenika/Chuyaza, caribou/fisher/grizzly, draft FSWs, UWR/VQO/watersheds, riparian/WTR, cable/mixed operability and aspen are deferred because the local payloads are missing. Rust, site productivity, genetic worth, climate and harvest concentration are deferred aspatial constraints; partial harvesting, carbon, community-watershed ECA and grade 4 are not modelled.
