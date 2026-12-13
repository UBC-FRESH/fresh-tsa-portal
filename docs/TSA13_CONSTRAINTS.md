# TSA 13 constraint register — Kootenay Lake

Source: Kootenay Lake TSA AAC Rationale, June 2024; Kootenay Lake TSA Data Package, November 2020.

**Principle:** The official reconstructed THLB (168,501 ha) already embeds the land-base netdowns, including OGMA, caribou GAR orders, riparian, WTR, terrain-stability and inoperable exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 13 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 550,000 m3/yr effective 2024-06-04; 13.4% below the current 634,861 m3/yr. Base case 640,000 m3/yr. | **applied** | tsa13_tactical_partition/out/result.json |
| Old / non-old partition | Maximum 25,300 m3/yr (4.6%) from old forest and maximum 524,700 m3/yr (95.4%) from non-old forest. Enforced with a conservative age >140 proxy for old because NDT is not in the compiled dataset. | **applied** | tsa13_tactical_partition/out/result.json |
| Mill set | BC-SAW-1288 (Wynndel), BC-SAW-940 (Salmo), BC-SAW-904 (Creston), BC-SAW-915 (Slocan). | **applied** | scenarios/industrial/tsa13_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 5,500,000 m3 over 10 years at 550,000 m3/yr. | **applied** | tsa13_tactical_partition/out/result.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable ages and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 20,000 blocks, 371 component bridges (76.5 km), 3,903.0 km spurs, 4 mills. | **applied** | scenarios/industrial/tsa13_tactical/route_summary.json |

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2024-06-04 | **550,000 m³/yr** |
| Current AAC before determination | 634,861 m³/yr |
| Base case | 640,000 m³/yr |
| Old-forest maximum | 25,300 m³/yr |
| Non-old maximum | 524,700 m³/yr |
| Old proxy | age > 140 (conservative; NDT is not in the compiled dataset) |

The 2024 determination includes an old-forest maximum of 25,300 m3/yr and a non-old maximum of 524,700 m3/yr.

## Deferred spatial layers

| Constraint | TSA 13 rule / value | Status | Consequence |
|---|---|---|---|
| TAP at-risk old-growth deferral areas | 54,892 ha of AFLB (6,404 ha THLB) identified for deferral; licensees agreed not to harvest. Included in the base case; exclusion sensitivity reduces short-term timber supply 5.6% and long-term 3.8%. | **deferred** | The plan may harvest in areas under voluntary old-growth deferral. |
| Grizzly bear high-priority habitat and road density | High-priority habitat exclusion reduces THLB 5.7% and mid/long-term timber supply 6%; high+medium/low management reduces it 13.5%; road density in the grizzly WHA is 2.2 km/km2 vs a 0.6 threshold. | **deferred** | No grizzly habitat or road-density constraint is applied. |
| Caribou draft core and matrix | GAR orders (212,757 ha) are embedded; draft core exclusion plus 12% <40-year matrix constraint reduces short-term timber supply 4.7% and long-term 2.2%. | **deferred** | No draft caribou core/matrix constraint is applied. |
| Community watersheds | 54 community watersheds covering 84,063 ha; the base case models the current disturbance limit. | **deferred** | No community-watershed disturbance cap is applied. |
| Domestic watersheds | 48,609 ha (29% of THLB); no additional objectives in the base case; 37.7% of the first-decade harvest is projected from domestic watersheds. | **deferred** | No domestic-watershed harvest cap is applied. |
| Visual quality and ungulate winter range | Scenic resources/VQO and ungulate winter range are accepted factors and modelled in the base case. | **deferred** | No visual or UWR cap is applied. |
| OGMA, riparian and WTR verification | OGMA 44,147 ha net, riparian 9,179 ha net and WTR 5% are embedded in the THLB. | **deferred** | The official THLB is used as-is; these constraints are not re-verified spatially. |
| Qat'muk Indigenous Protected and Conserved Area | Proposed IPCA (Jumbo Valley) straddles the Kootenay Lake and Invermere TSAs; no adjustment was made in the 2024 determination. | **deferred** | No IPCA exclusion is applied. |
| Northern goshawk habitat | Habitat analyses were completed; high-suitability nesting areas decline 74% in the base case, but no legal constraint was applied. | **deferred** | No goshawk habitat constraint is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 13 2024 AAC rationale | present (13ts_ra_2024.pdf and extracted text, June 2024) |
| TSA 13 2020 data package | present (13ts_dpkg_2020_November.pdf and extracted text) |
| TSA 13 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | present (official 2024 THLB layer, 168,501 ha) |
| Visual quality objectives | missing |
| OGMA | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing |
| Wildlife tree patches | missing (5% base-case reduction embedded) |
| TAP deferral areas | missing |
| Grizzly habitat | missing |
| Caribou | missing (GAR orders embedded; draft core/matrix not local) |
| Community watersheds | missing |
| Domestic watersheds | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 13 rule / value | Status | Consequence |
|---|---|---|---|
| Landings / permanent access structures | The base case did not remove landings; 2.8% of the THLB is estimated as landings, reducing long-term timber supply 0.3%. | **deferred** | No landings reduction is applied to the tactical plan. |
| Wildlife tree retention (8.75% actual vs 5% base case) | RESULTS data show 12.8% retention; the equivalent THLB reduction is 8.75% vs 5% in the base case, reducing timber supply 4.2%. | **deferred** | The tactical plan uses the compiled TSR curves and does not apply the additional 3.75% retention. |
| Terrain stability and steep slopes | 12,181 ha (7.2% of THLB) of unstable/potentially unstable terrain on steep slopes; the base case harvest profile requires 50% of first-decade volume from steep slopes vs 26% historic. | **deferred** | The AAC accounts for the 7.2% overestimate; the tactical plan does not constrain steep-slope harvest. |
| Stand Development Monitoring (SDM) | Affected young lodgepole pine in the ICH have 22% less volume on 2,885 ha (1.7% THLB); long-term timber supply overestimated 0.4%. | **deferred** | The tactical plan uses the compiled TSR curves; the AAC accounts for the 0.4% long-term overestimate. |
| Archaeological sites | 266 known sites covering 121 ha; 28 ha remain in the THLB and were not excluded in the base case. | **deferred** | No archaeological-site exclusion is applied. |
| Climate change | Projected warming and summer drying imply lower future timber supply; the effect is not quantified in the determination. | **deferred** | No climate-change adjustment is applied to the tactical plan. |
| Managed-stand yield underestimate | YSM plots suggest TIPSY under-estimates managed-stand volume about 60 years out; the effect is not quantified. | **deferred** | No managed-stand yield adjustment is applied. |

## Not modelled

| Constraint | TSA 13 rule / value | Status | Consequence |
|---|---|---|---|
| Partial harvesting / climate adaptation | More than 93% of current silviculture systems are clearcut; partial harvesting is encouraged but not modelled. | **not modelled** | The tactical plan assumes clearcut-with-reserves systems. |
| Carbon sequestration | A carbon analysis was completed; no adjustment was made to the AAC. | **not modelled** | No carbon objective is included in the tactical plan. |
| Recreation and Dewdney heritage trail | Recreation areas are included in the THLB; harvest rates are likely lower than modelled. | **not modelled** | No recreation constraint is applied. |
| Domestic-watershed harvest cap | No additional objectives were modelled for domestic watersheds in the base case. | **not modelled** | No domestic-watershed harvest cap is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Parks, protected areas and reserves (220,128 ha) |
| Non-provincial lands and area-based tenures (AFLB 675,024 ha; THLB 168,501 ha) |
| Non-forest and non-productive forest |
| Terrain stability and ESA1 (127,902 ha AFLB unstable/potentially unstable/ESA1; 14,877 ha remain in THLB) |
| Future roads (936 ha) and landings (2.8% THLB; not removed in the base case) |
| Old growth management areas (264,791 ha gross; 44,147 ha net THLB exclusion) |
| Riparian buffers (36,407 ha gross; 9,179 ha net THLB exclusion) |
| Wildlife tree retention (5% of THLB, 9,831 ha, in the base case) |
| Caribou GAR orders (212,757 ha; THLB excludes the orders, 962 ha allowed until 2028) |
| Inoperable and low-site stands |
| Domestic watersheds (48,609 ha; 29% of THLB; forest cover constraint only) |
| Qat'muk IPCA (proposed; no adjustment in the base case) |

The official reconstructed THLB is **168,501 ha**;
AFLB is **675,024 ha**.

## Live/dead

**no_live_dead_partition** — No live/dead partition; the AAC has old/non-old forest partitions instead.

## Conclusion

The TSA 13 land-base netdowns are embedded in the official THLB. Applied constraints are the 550,000 m3/yr AAC, the old/non-old partition, the four-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. TAP old-growth deferrals, grizzly habitat/road density, caribou draft core/matrix, community and domestic watersheds, VQO/UWR, OGMA/riparian/WTR verification, Qat'muk IPCA and goshawk habitat are deferred because the local payloads are missing. Landings, additional WTR, steep slopes, SDM, archaeological sites, climate change and managed-stand yield are deferred aspatial constraints; partial harvesting, carbon, recreation and domestic-watershed caps are not modelled.
