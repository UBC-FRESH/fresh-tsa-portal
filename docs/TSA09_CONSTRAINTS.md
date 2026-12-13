# TSA 09 constraint register — Invermere

Source: Invermere TSA Data Package, October 2015; Invermere TSA AAC Rationale, June 2017.

**Principle:** The official reconstructed THLB (195,614 ha) already embeds the land-base netdowns, including OGMA, caribou UWR, no-harvest WHA, riparian, terrain stability, low-site, inoperable and road exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 09 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 424,800 m3/yr from 2022-06-30; 496,720 m3/yr for 2017-2022. No AAC partitions. The determination accounts for a 4.8% PFT overestimate and a 5.8% dead-potential underestimate. | **applied** | tsa09_tactical/summary.json |
| Mill set | BC-SAW-141 (Radium Hot Springs), BC-SAW-132 (Elko), BC-SAW-456 (Cranbrook). | **applied** | scenarios/industrial/tsa09_tactical/facilities.csv |
| Ten-year tactical plan | 12,689-block pool; FHOPS optimal. 4,248,000 m3 over 10 years at 424,800 m3/yr. | **applied** | tsa09_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; Table 21 utilization and Table 22 minimum harvestable ages; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 12,689 blocks, 613 component bridges (69.8 km), 7,162.9 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa09_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC from 2022-06-30 | **424,800 m³/yr** |
| AAC 2017-2022 | 496,720 m³/yr |
| Partitions | None |

No AAC partitions. The FMER partition was removed in 2017; PFT is a harvest priority, not an AAC partition.

## Deferred spatial layers

| Constraint | TSA 09 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 30 maximum alteration by VAC: retention 0.1/0.7/1.5%, partial retention 1.6/4.3/7.0%, modification 7.1/12.5/18.0%; Table 31 P2P ratios and VEG heights by slope class. | **deferred** | No per-visual-polygon cap is applied. |
| Green-up and adjacency | Table 29: ERDZ timber zone maximum 33% below 2 years; IRM zones maximum 33% below 12 years (2.5 m trees). | **deferred** | No green-up/adjacency cap is applied. |
| Mature plus old and old seral | Table 32 mature/old seral targets by BEC subzone and NDT (e.g. ESSF wm/wmu old 19/36/54%, IDF dm2 old 17/34/51%). | **deferred** | The official THLB is used as-is; mature/old seral targets are not verified. |
| UWR U-4-006 forest cover | Table 34: mature cover 10-20% >100 years and snow-interception cover 10-30% >60 years by habitat type. | **deferred** | No UWR forest-cover constraint is applied. |
| Community and domestic watershed forest cover | Maximum 30% of the CFLB below 6 m within each community or domestic watershed. | **deferred** | No equivalent-clearcut-area cap is applied. |
| Steep-slope harvest distribution | The rationale expects future harvesting to resume a distribution that matches the terrain profile of the THLB (class 2 slopes 40-70%). | **deferred** | The plan may concentrate harvest on flatter terrain, as the rationale warns. |
| Riparian, WTR and WHA verification | Riparian reserve/management zones, 6% wildlife tree retention and no-harvest WHA are embedded in the THLB or yield curves. | **deferred** | The official THLB is used as-is; these constraints are not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 09 data package | present (09tsdp15.pdf and extracted text, October 2015) |
| TSA 09 AAC rationale | present (09ts2017ra.pdf and extracted text, June 2017) |
| TSA 09 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2016 THLB layer) |
| Visual quality objectives | missing |
| OGMA / seral | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing (U-4-013 embedded; U-4-006 not local) |
| Wildlife tree patches | missing (6% yield reduction embedded) |
| Community watersheds | missing (terrain netdown embedded; forest cover not local) |
| Slope class | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 09 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 24: 14,811 m3/yr average annual unsalvaged loss. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential / grade 4 volume | The rationale estimates dead potential at about 5.8% of cut-accountable volume and accounts for it in the AAC; the live yield tables do not record it. | **deferred** | The tactical plan uses live volume only and does not model grade 4/dead recovery. |

## Not modelled

| Constraint | TSA 09 rule / value | Status | Consequence |
|---|---|---|---|
| Harvest priority sequence | Table 23: first stands with >50% lodgepole pine, second open range/open forest restoration, third oldest first. | **not modelled** | The tactical plan optimizes delivered cost and does not enforce the TSR harvest priority sequence. |
| Problem forest type (PFT) partition / priority | The data package created a PFT partition to encourage rehabilitation; the 2017 rationale concluded all PFT classes should have been excluded and adjusted the AAC downward by 4.8%. | **not modelled** | No PFT volume target or priority is enforced; the AAC already reflects the PFT overestimate. |
| Fire-maintained ecosystem restoration (FMER) partition | The previous 5,000 m3/yr FMER partition was removed in the 2017 determination; restoration remains a harvest priority. | **not modelled** | No FMER volume partition or priority is enforced. |
| Patch size distribution | Green-up requirements can be waived when licensees manage for KBLUPO patch-size distribution; patch size is not modelled directly. | **not modelled** | No patch-size cap is enforced. |
| Grizzly bear habitat and connectivity | The data package states there will be no explicit modelling of bear habitat; it is managed through ground operations. | **not modelled** | No grizzly habitat or road-density constraint is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Area-based tenures not managed within the TSA AAC (TFL 14, CFAs, WL, FNWL, private, federal) |
| Protected areas, parks, conservancies, UREP and miscellaneous reserves |
| Non-forest and non-productive forest |
| Non-commercial cover |
| Inoperable areas (slope >70% 100%; slope 40-70% 50%) |
| Low-site stands by leading species and slope (Table 14) |
| Minimum stand criteria for timber harvesting (Table 13) |
| Non-merchantable forest types: deciduous 100%, whitebark pine 100%, cedar/hemlock >200 yr 100%, subalpine fir >200 yr 100% |
| Problem forest types: class 1 80%, class 2 35%, class 3 18%, class 4 29% removed; classes 2-4 partly retained with extended rotations |
| Terrain stability: P/IV in community watersheds 95%, U/V in community watersheds 100%, P/IV outside 5%, U/V outside 95% |
| Roads, trails and landings (10,059 ha existing + 3,629 ha future) |
| Old growth management areas (100%) |
| Woodland caribou UWR U-4-013 (100%) |
| No-harvest wildlife habitat areas 4-002 and 4-081 to 4-085 (100%) |
| Riparian reserve and management zones (streams, wetlands, lakes) |
| Community watershed terrain classes (P/IV 95%, U/V 100%) |
| Wildlife tree retention (6% yield-curve reduction) |

The official reconstructed THLB is **195,614 ha**;
AFLB is **577,004 ha**.

## Live/dead

**no_live_dead_partition** — The AAC has no live/dead partition; dead potential is about 5.8% of cut-accountable volume and is embedded in the determination.

## Conclusion

The TSA 09 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC, the three-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. VQO, green-up/adjacency, mature/old seral, UWR U-4-006, community-watershed cover, steep-slope distribution and riparian/WTR/WHA verification are deferred because the local payloads are missing. NRL and dead potential are deferred aspatial constraints; the harvest priority sequence, PFT/FMER priorities, patch size and grizzly habitat are not modelled.
