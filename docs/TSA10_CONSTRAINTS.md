# TSA 10 constraint register — Kalum

Source: Kalum TSA Data Package, 2009; Kalum TSA AAC Rationale, February 2011; Kitsumkalum-Kitselas Designated Area No. 1 AAC Reduction Rationale, June 2018; Chief Forester Order, August 2023.

**Principle:** The official reconstructed THLB (80,820 ha) already embeds the land-base netdowns, including OGMA, mountain goat UWR, tailed frog WHA, riparian, ESA, low-site, inoperable and road exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 10 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 329,024 m3/yr from 2018-06-12: 2011 TSR AAC 424,000 less a 94,976 m3/yr Part 13 reduction for the Kitsumkalum-Kitselas Designated Area No. 1. No AAC partitions. | **applied** | tsa10_tactical/summary.json |
| Mill set | BC-SAW-987 (Terrace), BC-SAW-1437 (Kitwanga), BC-SAW-1736 (Terrace). | **applied** | scenarios/industrial/tsa10_tactical/facilities.csv |
| Ten-year tactical plan | 5,887-block pool; FHOPS optimal. 3,290,240 m3 over 10 years at 329,024 m3/yr. | **applied** | tsa10_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable ages and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 5,887 blocks, 289 component bridges (102.3 km), 3,535.9 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa10_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC from 2018-06-12 | **329,024 m³/yr** |
| 2011 TSR AAC | 424,000 m³/yr |
| Part 13 reduction | 94,976 m³/yr |
| Partitions | None |

The 2018 reduction is a temporary Part 13 order for the Kitsumkalum-Kitselas Designated Area No. 1, not a new TSR land base. No AAC partitions.

## Deferred spatial layers

| Constraint | TSA 10 rule / value | Status | Consequence |
|---|---|---|---|
| Visual quality objectives | Table 22 maximum alteration by VAC: retention 0.1/0.7/1.5%, partial retention 1.6/4.3/7.0%, modification 7.1/12.5/18.0%; Table 23 P2P ratios and VEG heights. | **deferred** | No per-visual-polygon cap is applied. |
| Patch size and adjacency | Maximum 35% of the THLB below 3 m by landscape unit in the IRM area outside special management zones, community watersheds and VQOs. | **deferred** | No patch-size/adjacency cap is applied. |
| Community watersheds | Maximum 30% below 5 m in community watersheds >250 ha; Lakelse River SRMZ subzone 2 maximum 27% below 40 years. | **deferred** | No community-watershed cover constraint is applied. |
| Grizzly bear mid-seral habitat | 30% of the coniferous Crown forested land base between 25 and 100 years in the McKay-Davies and Copper watersheds. | **deferred** | No grizzly mid-seral constraint is applied. |
| Seral stage distribution and old forest | Tables 24-26 early, mature+old and old seral targets by landscape unit/BEC; Table 27 old forest retention in the Jesse-Emsley undeveloped watershed. | **deferred** | The official THLB is used as-is; early/mature seral targets are not verified. |
| Kitsumkalum-Kitselas Designated Area No. 1 | Part 13 order suspends cutting and road permits in the designated area; the AAC was reduced by 94,976 m3/yr in 2018. | **deferred** | The plan cannot verify that every selected block lies outside the suspended area. |
| Riparian, WTR, UWR and WHA verification | Riparian RRZ/RMZ, wildlife tree retention and no-harvest caribou/goat/tailed-frog areas are embedded in the THLB or yield curves. | **deferred** | The official THLB is used as-is; these constraints are not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 10 data package | present (10ts09dp.pdf and extracted text, 2009) |
| TSA 10 2011 AAC rationale | present (10ts11ra.pdf and extracted text) |
| TSA 10 2018 Part 13 rationale | present (designated_area_rationale.pdf and extracted text) |
| TSA 10 2023 Part 13 order | present (10ts_part_13_2023.pdf) |
| TSA 10 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2010 THLB layer, calibrated to 80,820 ha) |
| Visual quality objectives | missing |
| OGMA / seral | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing (embedded in THLB) |
| Wildlife tree patches | missing (embedded in THLB) |
| Seral classification | missing |
| Community watersheds | missing |
| Designated area | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 10 rule / value | Status | Consequence |
|---|---|---|---|
| Non-recoverable losses (NRL) | Table 17: fire 2,500 + wind 2,500 + MPB 12,200 = 17,200 m3/yr in the first 5-year period; MPB rises to 116,500 m3/yr in the second period. The published total range (14,800-894,200 m3/yr) is internally inconsistent and is flagged. | **deferred** | The 10-year harvest partition does not model growing stock, so NRL is not deducted. |
| Dead potential / log grade | About 3.2% of harvested volume originated from dead trees after the 2006 log-grade change; the AAC accounts for it, but the live yield tables do not record it. | **deferred** | The tactical plan uses live volume only and does not model dead recovery. |

## Not modelled

| Constraint | TSA 10 rule / value | Status | Consequence |
|---|---|---|---|
| Sawlog / pulplog partition | A potential sawlog/non-sawlog partition was explored; the 2011 rationale found insufficient information to define one and asked district staff to monitor harvest patterns. | **not modelled** | The plan does not partition the AAC by stand quality or enforce a low-quality stand priority. |
| Harvest priority sequence | The base case targets pine-leading stands first, then other stands; second-growth transition is a sensitivity issue. | **not modelled** | The tactical plan optimizes delivered cost and does not enforce the TSR harvest sequence. |
| Grizzly bear wildlife habitat areas (proposed) | No habitat exclusions for grizzly bear exist; proposed WHAs were tested in sensitivity only. | **not modelled** | No grizzly WHA exclusion is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Land not administered by the BC Forest Service for TSA timber supply (TFL 1 and 41, Nisga'a private land, federal land, area-based tenures) |
| Non-forest and non-productive forest |
| Environmentally sensitive areas: avalanche 100%, S1 soil 50%, S2 soil 30%, TSM class V 90%, TSM class IV 10% |
| UREP/recreation reserves and recreation sites/trails |
| Inoperable areas: inaccessible 100%, HMM inoperable 100%, aerial pulplog 100% |
| Low-site stands by inventory type group, FIZ and age (Table 7) |
| Problem forest types: non-cottonwood deciduous 100%, open-grown 100%, stocking problems 100% |
| Tailed frog WHA 6-058/6-059 core and SMZ 100%; WHA 6-060 to 6-067 core 100%, SMZ 70% |
| Mountain goat ungulate winter range 100% |
| Culturally modified tree area (50% of 132 ha) |
| Lakelse River SRMZ subzone 1, Kiteen-Cedar corridor polygon A, OGMA, research installations, Skeena Islands rare ecosystem |
| Riparian reserve and management zones by stream/wetland/lake class (Table 12) |
| Roads, trails and landings (8.8% existing; 8.8% future) |

The official reconstructed THLB is **80,820 ha**;
AFLB is **158,318 ha**.

## Live/dead

**no_live_dead_partition** — No live/dead partition. Dead potential is about 3.2% of harvested volume and is embedded in the AAC determination.

## Conclusion

The TSA 10 land-base netdowns are embedded in the official THLB. Applied constraints are the 329,024 m3/yr AAC, the three-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. VQO, patch size/adjacency, community watersheds, grizzly mid-seral habitat, seral distribution, the Kitsumkalum-Kitselas designated area and riparian/WTR/UWR/WHA verification are deferred because the local payloads are missing. NRL and dead potential are deferred aspatial constraints; the sawlog/pulplog partition, harvest sequence and proposed grizzly WHAs are not modelled.
