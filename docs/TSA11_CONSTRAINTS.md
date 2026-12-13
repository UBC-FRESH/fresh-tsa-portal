# TSA 11 constraint register — Kamloops

Source: Kamloops TSA Data Package, September 2014; Kamloops TSA AAC Rationale, May 2016.

**Principle:** The official reconstructed THLB (931,373 ha) already embeds the land-base netdowns, including OGMA, mountain caribou no-harvest, WHA, riparian, unstable terrain, low-site and deciduous exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 11 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 2,100,000 m3/yr from 2021-05-05; 2,300,000 m3/yr for 2016-2021. The 200,000 m3/yr cedar/hemlock partition is maintained. | **applied** | tsa11_tactical/summary.json |
| Mill set | BC-SAW-979 (Barriere), BC-SAW-167 (Barriere), BC-SAW-66 (Barriere), BC-SAW-551 (Barriere), BC-PAP-963 (Kamloops). | **applied** | scenarios/industrial/tsa11_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 21,000,000 m3 over 10 years at 2,100,000 m3/yr. | **applied** | tsa11_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable ages and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 1,543 component bridges (303.9 km), 5,559.4 km spurs, 5 mills. | **applied** | scenarios/industrial/tsa11_tactical/route_summary.json |
| Cedar/hemlock partition | 200,000 m3/yr from CW/HW-leading stands older than 140 years, assigned to BC-SAW-167; the five mill sawlog targets total 1,900,000 m3/yr and the partition adds 200,000 m3/yr. | **applied** | tsa11_tactical_partition/out/result.json |

## AAC

| Item | Value |
|---|---:|
| AAC from 2021-05-05 | **2,100,000 m³/yr** |
| AAC 2016-2021 | 2,300,000 m³/yr |
| Cedar/hemlock partition | 200,000 m³/yr |
| Partition enforced | **True** |

The 200,000 m3/yr cedar/hemlock partition is maintained; the deciduous partition was discontinued in 2016.

## Deferred spatial layers

| Constraint | TSA 11 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 26 planimetric alteration by VQO/VAC: preservation 0.17/0.50/0.83%; retention 2/3/4%; partial retention 6.7/10/13.3%; modification 16.7/20/23.3%; Table 27 VEG heights. | **deferred** | No per-visual-polygon cap is applied. |
| Adjacency and patch size | Maximum 33% of the THLB below 3 m by landscape unit/BEC subzone, outside other constrained areas; default maximum cutblock size 40 ha. | **deferred** | No adjacency/patch-size cap is applied. |
| Community watersheds | Maximum 25.2% of the gross area below 6.6 m in each of 16 community watersheds (97,037 ha). | **deferred** | No equivalent-clearcut-area cap is applied. |
| Mule deer winter range | At least 25% of the DWR zone >20 m thermal cover and less than 20% of the DWR zone <3 m (173,446 ha). | **deferred** | No mule deer thermal-cover constraint is applied. |
| Mountain caribou modified harvest and corridor | GAR U-3-004 modified harvest zone 68,112 ha (at least 1,800 ha excluded) and corridor 5,692 ha (33% suitable habitat); no-harvest zones are embedded. | **deferred** | No modified-harvest or corridor constraint is applied. |
| Fisheries sensitive watersheds | Proposed FSWs (Sinmax, Barriere, Louis, Lemieux, Deadman, Adams upstream) with a maximum 20% below 3 m; not legally established, sensitivity only. | **deferred** | No FSW constraint is applied. |
| OGMA, riparian, WTR and WHA verification | OGMA 234,400 ha, riparian buffers, 1.9% WTR and 412 ha WHA are embedded in the THLB or yield curves. | **deferred** | The official THLB is used as-is; these constraints are not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 11 data package | present (11tsdp_14.pdf and extracted text, September 2014) |
| TSA 11 AAC rationale | present (11tsra2016_2.pdf and extracted text, May 2016) |
| TSA 11 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official TSA 11 model universe) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing (mule deer and caribou layers not local) |
| Wildlife tree patches | missing (1.9% aspatial reduction embedded) |
| Community watersheds | missing |
| Fisheries sensitive watersheds | missing |
| Caribou | missing (no-harvest netdown embedded) |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 11 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | The 2014 data package leaves Table 28 TBD; the 2016 rationale states 116,000 m3/yr from the district review, versus 100,000 m3/yr used in the base case (16,000 m3/yr underestimate). | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead pine and grade 4 | The base case harvested 450,000 m3/yr from dead pine in the first decade and the rationale reduced the short-term forecast by 150,000 m3 for grade 4 credits. | **deferred** | The tactical plan uses live volume only and does not model dead pine or grade 4. |

## Not modelled

| Constraint | TSA 11 rule / value | Status | Consequence |
|---|---|---|---|
| Deciduous-leading stand partition | The 2008 AAC had a 20,000 m3/yr deciduous partition; the 2016 rationale discontinued it and deciduous-leading stands remain excluded from the THLB. | **not modelled** | No deciduous partition is enforced; deciduous volume is not in the tactical plan. |
| Natural disturbance outside the THLB | The base case does not model natural disturbance outside the THLB; a sensitivity analysis uses Biodiversity Guidebook return intervals. | **not modelled** | Forest cover constraints are not adjusted for natural disturbance outside the THLB. |
| Mule deer GAR order (2014 draft) | A new mule deer GAR order was expected in 2014; the base case models the KLRMP thermal-cover requirement and the GAR order is a sensitivity. | **not modelled** | No draft GAR order constraint is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Tenures not managed within the TSA AAC (TFLs 110,854 ha; woodlots 30,909 ha; community forests 38,065 ha; CRAs 6,354 ha) |
| Protected areas (ecological reserves 259 ha; protected areas 35,554 ha; Class A parks 588,875 ha) |
| Non-forest and non-productive forest |
| Unstable terrain and environmentally sensitive areas |
| Low-site stands |
| Problem forest types (non-deciduous criteria) |
| Deciduous-leading stands (83,681 ha, 100%) |
| Old growth management areas (234,400 ha, 100%) |
| Mountain caribou no-harvest zones (207,255 + 14,276 ha) and 1,800 ha modified-harvest exclusion |
| Wildlife habitat areas (412 ha THLB, 100%) |
| Riparian reserve and management areas (aspatial) |
| Roads, trails and landings (existing and future) |
| Wildlife tree retention (1.9% aspatial THLB reduction) |

The official reconstructed THLB is **931,373 ha**;
AFLB is **1,686,363 ha**.

## Live/dead

**no_live_dead_partition** — No live/dead partition. Dead pine (450,000 m3/yr in the first decade) and grade 4 (150,000 m3) are embedded in the AAC but not in the live-volume tactical plan.

## Conclusion

The TSA 11 land-base netdowns are embedded in the official THLB. Applied constraints are the 2,100,000 m3/yr AAC, the five-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. The 200,000 m3/yr cedar/hemlock partition is enforced in a separate partition variant. VQO, adjacency/patch size, community watersheds, mule deer winter range, mountain caribou modified/corridor, FSW and riparian/WTR/WHA verification are deferred because the local payloads are missing. NRL and dead pine/grade 4 are deferred aspatial constraints; the deciduous partition, natural disturbance outside the THLB and the draft mule deer GAR order are not modelled.
