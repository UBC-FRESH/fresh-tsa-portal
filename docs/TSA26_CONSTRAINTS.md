# TSA 26 constraint register — Quesnel

Source: AAC Rationale for the Quesnel TSA, June 2017; Quesnel TSA Data Package, 2015; BC TSA page for the 2024 Three Rivers CFA adjustment.

**Principle:** The official reconstructed THLB (1,020,699 ha) already embeds the land-base netdowns, including non-Crown land, roads, operability, OGMA, VQO, mule deer and caribou habitat, riparian areas, trails, cultural heritage and non-productive forest. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 26 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 2,537,081 m3/yr from 2024-09-01 after the Three Rivers CFA. The tactical plan uses the live conifer partition of 1,207,150 m3/yr (2017: 1,250,000 less the 42,850 CFA conifer allocation). | **applied** | tsa26_tactical/summary.json |
| Mill set | BC-SAW-1253 (Quesnel, West Fraser) and BC-SAW-1387 (Hixon, Dunkley Lumber). | **applied** | scenarios/industrial/tsa26_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 12,071,500 m3 over 10 years at 1,207,150 m3/yr. | **applied** | tsa26_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 2,159 component bridges (548.5 km), 16,782.9 km spurs, 2 mills. | **applied** | scenarios/industrial/tsa26_tactical/route_summary.json |

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2024-09-01 | **2,537,081 m³/yr** |
| 2017 AAC | 2,607,000 m³/yr |
| 2017 live conifer | 1,250,000 m³/yr |
| 2017 dead | 1,230,000 m³/yr |
| 2017 deciduous-leading | 127,000 m³/yr |
| Three Rivers CFA conifer | 42,850 m³/yr |
| Three Rivers CFA deciduous | 10,000 m³/yr |
| Residual dead reduction | 17,069 m³/yr |
| Adopted live conifer | **1,207,150 m³/yr** |
| Adopted dead | 1,212,931 m³/yr |
| Adopted deciduous-leading | 117,000 m³/yr |

The 2024 Three Rivers CFA reduced the TSA AAC by 69,919 m3/yr. The CFA carries 42,850 m3/yr conifer and 10,000 m3/yr deciduous; the residual 17,069 m3/yr is attributed to the dead-tree partition. This gives live conifer 1,250,000 - 42,850 = 1,207,150, deciduous 127,000 - 10,000 = 117,000 and dead 1,230,000 - 17,069 = 1,212,931, which sum to 2,537,081. The partition-level split is inferred, not published.

## Deferred spatial layers

| Constraint | TSA 26 rule / value | Status | Consequence |
|---|---|---|---|
| Dead conifer partition | The 2017 AAC attributes 1,230,000 m3/yr to dead trees; after the CFA the residual is 1,212,931 m3/yr. Dead pine is assumed to fall over 15 years, with the majority gone five years into the forecast; the base case assumes dead pine is commercially viable only for the first five years. | **deferred** | The dead partition is not planned; the 10-year plan covers live conifer only. |
| Deciduous-leading partition | The 2017 AAC caps deciduous-leading stand volume at 127,000 m3/yr; after the CFA the residual is 117,000 m3/yr. The partition prevents overharvest of conifer stands. | **deferred** | The deciduous partition is not planned; deciduous-leading stands are reserved from this live conifer run. |
| OGMA and old-seral spatial | 83,881 ha of Permanent-Static and former Permanent-Rotating OGMAs were excluded; Transition OGMAs with >50% dead volume remain salvageable until 2030. Sixteen landscape unit/BEC units are in mature-plus-old deficit. | **deferred** | Old-seral recruitment and Transition OGMA salvage are not modelled. |
| Visual quality objectives | VQOs were established under the CCLUP; 66,144 ha (6.5% of the THLB) is visually sensitive. Disturbance limits were exceeded for about 40% of retention/partial-retention areas and 19% of modification areas during the MPB salvage period. | **deferred** | No visual disturbance cap is applied. |
| Mule deer winter range | MDWR is legally designated UWR (2004) with GWM (2007); 1.2% of the THLB. Selection systems are prescribed by snowpack zone and stand structure. | **deferred** | Selection harvesting in MDWR is not modelled. |
| Caribou habitat | Itcha-Ilgachuz northern caribou and mountain caribou WHAs are legally established; restricted areas and 25% of the enhanced conventional WHA were excluded. Group selection, irregular shelterwood or clearcut with reserves are prescribed. | **deferred** | Caribou habitat and silvicultural systems are not re-verified spatially. |
| Other wildlife habitat | Blue heron core/buffer, American white pelican WHA access restrictions, moose high-value wetlands, grizzly critical foraging habitat, fisher and marten habitat are managed through the LUO, CCLUP and FSPs. | **deferred** | Wildlife constraints are not re-verified spatially. |
| Riparian and community watersheds | Riparian reserves/management zones, critical fish habitat and lakeshore management areas are embedded in the THLB. The cumulative effects assessment found elevated riparian and streamflow risk in central watersheds and the Cottonwood system. | **deferred** | No community-watershed ECA or riparian buffer is re-verified. |
| Recreation trails and cultural heritage | The LUO defines 50 m management zones on regionally important trails (85% basal area). The Nuxalk-Carrier Grease Trail has a 200 m buffer that was not fully accounted (about 979 ha / 0.1% of THLB). Known archaeological sites are assumed to overlap riparian/WTR reserves. | **deferred** | Trail buffers and cultural heritage sites are not re-verified spatially. |
| Adjacency, cutblock size and patch size | FPPR sections 64/65 require green-up and limit cutblocks to 60 ha, but Quesnel licensees hold exemptions. CCLUP patch-size targets apply. | **deferred** | No green-up or patch-size constraint is applied; the plan may exceed operational adjacency limits. |

### Data availability

| Layer | Status |
|---|---|
| TSA 26 2017 AAC rationale | present (quesnel_tsa_rationale.pdf and extracted text, June 2017) |
| TSA 26 2015 data package | present (26ts15dp.pdf and extracted text, 2015) |
| TSA 26 2024 CFA adjustment | documented on the BC TSA page and in the Three Rivers CFA announcement; no separate partition order fetched, so the partition split is inferred |
| TSA 26 TSR instance | present (compiled-tsr, base_case_tsr) |
| Spatial THLB | present: official stand-level THLB overlay (1,020,699 ha); model universe 134,955 rows |
| Dead volume | not separately attributed; the compiled-tsr is a live-volume model |
| Deciduous | species-leading present (AT/AC/ACT/EP); deciduous-leading stands excluded from the live conifer pool |
| OGMA | missing |
| Visual quality objectives | missing |
| Mule deer winter range | missing |
| Caribou | missing |
| Other wildlife | missing |
| Riparian | missing |
| Watersheds | missing |
| Trails | missing |
| Cultural heritage | missing |
| Adjacency | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 26 rule / value | Status | Consequence |
|---|---|---|---|
| Non-pine partition | The pre-2017 AAC included a 650,000 m3/yr non-pine partition. The 2017 determination replaced the partition structure with live conifer, dead and deciduous partitions. | **deferred** | The historical non-pine partition is not enforced. |
| MPB unsalvaged losses | Unsalvaged losses are 128,526 m3/yr in the base case, reflected by disturbing that volume each year. | **deferred** | No unsalvaged-loss deduction is applied to the tactical plan. |
| Spruce beetle | Spruce beetle losses are increasing in cruise data but were not significant in the overview flight record; the base case has no explicit spruce-beetle adjustment. | **deferred** | No spruce-beetle mortality or shelf-life adjustment is applied. |
| Grade 4 and waste | Grade 4 cut-control credit has no cap; the draft fibre strategy recommends a 100,000 m3/yr cap. Waste assessment shifts from cruise-based to scale-based as live harvest increases. | **deferred** | No grade 4 or waste adjustment is applied. |
| Genetic gain and managed-stand yield | Managed-stand yields include genetic gain and OAF1; the base case uses VDYP for natural stands and managed-stand curves for regenerated stands. | **deferred** | The compiled curves already embed the assumptions; no additional gain is applied. |
| Climate change and cumulative effects | Climate change is expected to affect ecosystems and disturbance; the cumulative effects assessment identifies hydrological recovery and ECA as priorities. | **deferred** | No climate or cumulative-effects adjustment is applied. |
| Harvest performance and undercut | About 4.5 million m3 of potential harvest accumulated after the 2011 apportionment; recent harvest has been below 3.0 million m3/yr. | **deferred** | The tactical plan does not model the undercut or the transition from salvage to live harvest. |

## Not modelled

| Constraint | TSA 26 rule / value | Status | Consequence |
|---|---|---|---|
| Partial harvesting / alternative silviculture | The base case assumes clearcuts with reserves; selection and shelterwood systems in MDWR and caribou WHAs are represented only through area netdowns. | **not modelled** | No partial-cutting system is modelled. |
| Future forest health | Future forest health and disturbance are not modelled beyond existing conditions. | **not modelled** | No future forest-health adjustment is applied. |
| Carbon objectives | No forest management objectives for carbon were modelled. | **not modelled** | No carbon objective is included. |
| Community watershed ECA | Community watershed constraints are managed through LUO/FSP requirements; no separate ECA model is applied. | **not modelled** | No community-watershed ECA cap is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Non-Crown land, private land, Indian reserves, woodlots and the Three Rivers CFA area (2024) |
| Existing roads, trails and landings (15,354 ha) |
| Future roads (3,670 ha over the analysis horizon) |
| Economic operability and steep slopes (8,071 ha; >40% in the west, >70% in the east) |
| Old growth management areas (83,881 ha; Permanent-Static and former Permanent-Rotating; Transition OGMA salvage until 2030) |
| Visual quality objectives (66,144 ha visually sensitive area; 6.5% of the THLB) |
| Mule deer winter range (1.2% of the THLB; UWR/GAR 2004; selection systems) |
| Caribou habitat (Itcha-Ilgachuz and mountain caribou WHAs; restricted areas and 25% of the enhanced conventional WHA excluded) |
| Other wildlife habitat (blue heron core/buffer, pelican WHA access, moose/grizzly LUO measures, fisher/marten biodiversity) |
| Riparian reserves, riparian management zones, critical fish habitat and lakeshore management areas |
| Recreation and historic trails (50 m LUO management zones at 85% basal area; Nuxalk-Carrier Grease Trail 200 m buffer not fully accounted) |
| Cultural heritage and archaeological resources (overlaid with riparian reserves and wildlife tree retention; no additional netdown) |
| Non-forest, non-productive forest, alpine and low-productivity/problem forest types |

The official reconstructed THLB is **1,020,699 ha**;
AFLB is **1,375,613 ha**.

## Live/dead

**live_conifer_plan_dead_and_deciduous_deferred** — The 10-year plan covers the live conifer partition only (1,207,150 m3/yr). The dead conifer partition (1,212,931) has a five-year shelf life and is deferred; the deciduous-leading partition (117,000) is deferred and deciduous-leading stands are excluded from the live conifer candidate pool.

## Conclusion

The TSA 26 land-base netdowns are embedded in the official THLB. Applied constraints are the 2024 CFA-adjusted live conifer partition (1,207,150 m3/yr), the two-mill set, native TSR ages and utilization, the multi-mill route, and the 10-year FHOPS tactical plan. The dead conifer partition (1,212,931 m3/yr), the deciduous-leading partition (117,000 m3/yr), OGMA/old-seral, VQO, mule deer, caribou, other wildlife, riparian/community watersheds, trails/cultural heritage and adjacency are deferred because the local payloads are missing. Non-pine partition, MPB unsalvaged losses, spruce beetle, grade 4/waste, genetic gain, climate/cumulative effects and harvest performance are deferred aspatial constraints; partial harvesting, future forest health, carbon and community-watershed ECA are not modelled. The partition-level CFA split is inferred from the 69,919 m3/yr reduction and the CFA's 42,850 conifer + 10,000 deciduous allocation.
