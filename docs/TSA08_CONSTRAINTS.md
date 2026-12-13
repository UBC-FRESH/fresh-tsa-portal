# TSA 08 constraint register — Fort Nelson

Source: Fort Nelson TSA Data Package, February 2017; Fort Nelson TSA AAC Rationale, November 2006.

**Principle:** The official reconstructed THLB (1,432,269 ha) already embeds the land-base netdowns, including caribou WHA/UWR, riparian, stand-level retention, ESA, low site, inoperable and future-road exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 08 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 2,582,350 m3/yr (effective 2019-07-16); no partitions. | **applied** | tsa08_tactical/summary.json |
| Mill set | BC-SAW-1171 (Fort St. John), BC-SAW-383 (Chetwynd), BC-SAW-609 (Chetwynd). | **applied** | scenarios/industrial/tsa08_tactical/facilities.csv |
| Ten-year tactical plan | 15,000-block sample; FHOPS optimal. 25,823,500 m3 over 10 years at 2,582,350 m3/yr. | **applied** | tsa08_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; minimum DBH 12.5 cm pine / 17.5 cm others; 30 cm stump; 10 cm top DIB. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 15,000 blocks, 480 component bridges (291.0 km), 24,079.4 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa08_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC | **2,582,350 m³/yr** |
| Partitions | None |

No partitions. The 2006 decision removed the earlier deciduous/conifer partitions.

## Deferred spatial layers

| Constraint | TSA 08 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 26 P2P ratios and VEG heights by slope class; Table 27 maximum alteration: preservation 0, retention 1.5x, partial retention 7x, modification 18x. About 800,000 ha of scenic areas. | **deferred** | No per-visual-polygon cap is applied. |
| Adjacency / green-up | Maximum 39% of the THLB below 3 m by landscape unit. | **deferred** | No green-up/adjacency cap is applied. |
| Old forest retention | Table 25 minimum old-forest retention: Alluvial 44% (conifer 140 yr / deciduous 100 yr); Northern Boreal Mountains 37% (140 yr); Boreal Plains Uplands 17% (conifer 140 yr / deciduous 100 yr). | **deferred** | No old-forest seral constraint is applied. |
| Boreal caribou WHA/UWR | WHA 9-074 to 9-088 and UWR BCAR-001 to BCAR-058 prohibit timber harvesting (629,104 ha gross). | **deferred** | The official THLB is used as-is; caribou habitat is not re-verified spatially. |
| Riparian and stand-level retention | Riparian RRZ/RMZ 18.72%; WTP 8.89%; other stand-level retention 5.52%. | **deferred** | The official THLB is used as-is; riparian/WTR is not re-verified spatially. |
| Fort Nelson West operability | The western portion is remote with questionable economic operability; the past AAC did not consider these stands to contribute to timber supply, and a new operability map is planned. | **deferred** | The tactical pool includes western stands; the plan may overstate economically accessible supply. |

### Data availability

| Layer | Status |
|---|---|
| TSA 08 data package | present (08tsdp_17.pdf and extracted text, February 2017) |
| TSA 08 2019 AAC rationale | not in the document index; guessed rationale URL returned 404 |
| TSA 08 2006 AAC rationale | present (08ts06ra.pdf, historical context) |
| TSA 08 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | partial: official 2022 THLB-factor grid covers 44% of the published THLB; remainder VRI-derived |
| Visual quality objectives | missing |
| OGMA / old forest | missing (old-forest retention embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing (embedded in THLB) |
| Wildlife tree patches | missing (embedded in THLB) |
| Caribou | missing (embedded in THLB) |
| Western operability | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 08 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 22: 82,835 m3/yr average annual unsalvaged loss (1999-2013). | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Deciduous / coniferous volume separation | The 2006 AAC determination removed the earlier deciduous and coniferous partitions. Aspen-leading stands are a large part of the land base and are harvested below their proportion. | **deferred** | The tactical plan uses one sawlog product and does not separate or constrain deciduous volume. |
| Dead potential volume | The 2016 data package does not report a dead-potential partition for the AAC. | **deferred** | No dead-potential recovery target or grade adjustment is applied. |

## Not modelled

| Constraint | TSA 08 rule / value | Status | Consequence |
|---|---|---|---|
| Patch size distribution | No specific patch size targets are modelled in the base case; licensees may alter adjacency rules to achieve target patch sizes. | **not modelled** | No patch-size or adjacency cap is enforced. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Tenures not managed within the TSA AAC (TFL, CFA, WL, FNWL, private, federal) |
| Protected areas, parks, conservancies, BMTA, UREP and miscellaneous reserves |
| Recreation sites and trails (2,624 ha) |
| Boreal caribou wildlife habitat areas 9-074 to 9-088 (208,656 ha) |
| Boreal caribou ungulate winter range BCAR-001 to BCAR-058 (420,448 ha) |
| Non-forest and non-productive VRI fmlb=N (3,786,000 ha) |
| Range burns (12,080 ha) |
| Existing roads, trails and landings (32,181 ha) |
| Agriculture land reserves (43,728 ha) |
| Oil/gas wells, pipelines and seismic lines (16,328 ha) |
| Environmentally sensitive areas and terrain stability (Ep1 304,032 ha at 100%) |
| Inoperable areas (elevation >664 m, slope >14.4%, cycle time >20.12 h) |
| Low site index (spruce <10 928,368 ha; pine <15 1,028,270 ha; deciduous <15 440,688 ha; balsam <10 112,992 ha) |
| Non-merchantable forest types |
| Riparian reserve and management zones (18.72%) |
| Domestic water licence intakes (9.4 ha) |
| Archaeological sites (3,760 ha) |
| Stand-level retention (WTP 8.89% + other 5.52%) |
| Future roads and seismic activities (4.6%) |

The official reconstructed THLB is **1,432,269 ha**;
AFLB is **5,741,212 ha**. The official 2022 THLB-factor
grid covers only 44% of the published THLB; the remainder is VRI-derived.

## Live/dead

**no_dead_partition** — The 2019 AAC has no live/dead partition; the data package reports no dead-potential partition.

## Conclusion

The TSA 08 land-base netdowns are embedded in the official THLB. Applied constraints are the AAC, the three-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. VQO, adjacency/green-up, old-forest retention, caribou WHA/UWR, riparian/stand-level retention and western operability are deferred because the local payloads are missing. NRL, deciduous/conifer separation and dead potential are deferred aspatial constraints; patch size is not modelled per the data package. The official THLB layer is partial (44% coverage).
