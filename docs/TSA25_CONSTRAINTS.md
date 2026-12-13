# TSA 25 constraint register — Haida Gwaii

Source: Haida Gwaii AAC Rationale, October 2020; Haida Gwaii TSR Data Package, November 2011; BC TSA page for the 2021 FNWL N1G adjustment.

**Principle:** The official reconstructed THLB (91,091 ha) already embeds the land-base netdowns, including area-based tenures, municipal lands, economic operability, isolated areas, karst, VQO, stand-level retention, OGMA, cedar, wildlife and cultural exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 25 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 272,061 m3/yr from 2021-09-28 after FNWL N1G. The October 2020 AAC was 398,000 m3/yr, with red/yellow cedar capped at 145,000 m3/yr. | **applied** | tsa25_tactical/summary.json |
| Mill set | BC-SAW-5 (Port Clements) and BC-SAW-1316 (Port Clements). | **applied** | scenarios/industrial/tsa25_tactical/facilities.csv |
| Ten-year tactical plan | 20,000-block sample; FHOPS optimal. 2,720,610 m3 over 10 years at 272,061 m3/yr. | **applied** | tsa25_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-btc curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-btc/treatments.parquet |
| Multi-mill route | 20,000 blocks, 325 component bridges (61.8 km), 16,697.7 km spurs, 2 mills. | **applied** | scenarios/industrial/tsa25_tactical/route_summary.json |

## AAC and cedar cap

| Item | Value |
|---|---:|
| AAC from 2021-09-28 | **272,061 m³/yr** |
| 2020 AAC | 398,000 m³/yr |
| 2020 red/yellow cedar cap | 145,000 m³/yr |
| Historical cedar harvest (2013-2019) | 226,530 m³/yr |
| Plan cedar-leading harvest | 36,685 m³/yr |

The 2021 FNWL N1G adjustment reduced the AAC to 272,061; the post-adjustment cedar cap is undocumented. The 2020 cap was 145,000 m3/yr.

## Deferred spatial layers

| Constraint | TSA 25 rule / value | Status | Consequence |
|---|---|---|---|
| Red/yellow cedar partition | The 2020 AAC caps red- and yellow-cedar at 145,000 m3/yr in TSA 25; the post-2021 FNWL level is undocumented. | **deferred** | The 145,000 m3/yr cedar cap is not enforced; the plan is not cedar-representative. |
| Mosquito Lake and Slatechuck Creek | Removing Mosquito Lake would reduce supply 2.3%; removing Slatechuck would reduce it 0.6%. Both were retained in the base case pending a land-use decision. | **deferred** | The plan may harvest in the Mosquito Lake/Slatechuck watersheds. |
| Karst verification | 100% of the Sadler formation was excluded (2,574 ha net) although only about 50% may be karst. | **deferred** | The karst netdown is not re-verified. |
| Visual quality objectives | VQOs were legally established in 2005 under a GAR order and modelled in the base case. | **deferred** | No visual quality cap is applied. |
| OGMA and old-forest retention | LUOO old-forest retention and OGMA requirements are modelled; the spatial and aspatial targets are not local. | **deferred** | Old-forest constraints are not re-verified spatially. |
| Stand-level retention | 7% retention in younger forest (42,289 ha); no retention reduction in old forest because LUOO retention already exceeds the FPPR minimum. | **deferred** | Stand-level retention is not re-verified spatially. |
| Wildlife habitat and goshawk reserves | 23 goshawk reserves (3,286 ha), 730 ha saw-whet owl, heron reserves and UWR/WHA are modelled; additional goshawk nests and foraging habitat are uncertain. | **deferred** | Wildlife constraints are not re-verified spatially. |
| Cultural heritage and monumental cedar | LUOO protects monumental cedar >100 cm DBH and Haida Traditional Heritage Features; CFIv.5 standards have implementation uncertainty. | **deferred** | No cultural/monumental cedar constraint is applied. |
| Geographically isolated areas | Isolated operating areas such as Sewell Inlet are included in the THLB but may be inaccessible; continued access is uncertain. | **deferred** | The plan may select blocks in isolated areas. |

### Data availability

| Layer | Status |
|---|---|
| TSA 25 2020 AAC rationale | present (HG_MU_ra_2020.pdf and extracted text, October 2020) |
| TSA 25 2011 data package | present (Haida_Gwaii_TSR_data_package_nov_2011.pdf and extracted text) |
| TSA 25 2021 FNWL adjustment | documented on the BC TSA page; no separate rationale fetched |
| TSA 25 TSR instance | present (compiled-btc, base_case_btc) |
| Spatial THLB | partial: official 1-ha THLB grid (231,751 ha / 88,099 ha THLB); VRI coverage sparse (1,426 stands / 13,937 ha) |
| Cedar | present but severely undercounted (36,685 m3/yr plan vs 226,530 m3/yr historical average) |
| Visual quality objectives | missing |
| OGMA | missing |
| Riparian | missing (7% stand-level retention embedded) |
| UWR / WHA | missing |
| Wildlife tree patches | missing |
| Karst | missing |
| Watersheds | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 25 rule / value | Status | Consequence |
|---|---|---|---|
| Woodlot Schedule B contribution | Schedule B woodlot lands contributed about 6,000 m3/yr to the base case but are excluded from the TSA AAC. | **deferred** | The AAC already removes the 6,000 m3/yr; the tactical plan uses the compiled curves. |
| Municipal lands | Municipal forest lands contribute 1,600-3,500 m3/yr; 1,600 m3/yr was added to the AAC. | **deferred** | The plan may include municipal forest land. |
| Economic operability | Low log prices reduce the economically available land base by 3.4%; high prices add little. | **deferred** | No price/operability adjustment is applied. |
| Genetic gains and managed-stand yields | Genetic gain and managed-stand yield estimates have uncertainty; the effect is not quantified. | **deferred** | The AAC and compiled curves already reflect the assumptions. |
| Residual waste and grade 4 | Residual waste and grade 4 credit can affect cut control and effective harvest. | **deferred** | No waste/grade 4 adjustment is applied. |
| Unused volume (undercut) | 70,000 m3 of unused BCTS volume is to be disposed at 7,000 m3/yr for the first decade. | **deferred** | The tactical plan does not model the undercut disposition. |
| Climate and carbon | Forest carbon is projected to decline 5-9% in the THLB over 100 years; climate effects are not quantified. | **deferred** | No climate/carbon adjustment is applied. |

## Not modelled

| Constraint | TSA 25 rule / value | Status | Consequence |
|---|---|---|---|
| Partial harvesting / alternative silviculture | The base case assumes clearcuts with reserves; partial harvesting is not modelled. | **not modelled** | No partial-cutting system is modelled. |
| Future forest health | Future forest health and disturbance are not modelled beyond existing conditions. | **not modelled** | No future forest-health adjustment is applied. |
| Carbon objectives | No forest management objectives for carbon were modelled. | **not modelled** | No carbon objective is included. |
| Community watershed ECA | Community watershed constraints are managed through LUOO/FSP requirements; no separate ECA model is applied. | **not modelled** | No community-watershed ECA cap is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Area-based tenures (woodlot Schedule B included; private woodlot land and FNWL N1G excluded) |
| Municipal lands (about 1,055 ha THLB; 1,600 m3/yr adjustment) |
| Economic operability and high-cost access (about 4% of THLB) |
| Geographically isolated areas and roads (7,488 km / 9,100 ha removed) |
| Karst (Sadler formation 7,179 ha gross / 2,574 ha net) |
| Visual quality objectives (GAR Order, 2005) |
| Mosquito Lake and Slatechuck Creek watersheds (retained in THLB in the base case) |
| Stand-level retention (7% in younger forest; 42,289 ha; old forest via LUOO) |
| Old growth management areas and old-forest retention (LUOO) |
| Cedar stewardship and monumental cedar (LUOO; 100 cm DBH protection) |
| Wildlife habitat (23 goshawk reserves 3,286 ha; saw-whet owl 730 ha; heron; UWR/WHA) |
| Cultural heritage and Haida Traditional Heritage Features |
| Non-forest and non-productive forest |

The official reconstructed THLB is **91,091 ha**;
AFLB is **286,964 ha**.

## Live/dead

**no_live_dead_partition** — No live/dead partition; the AAC has a red/yellow cedar cap instead.

## Conclusion

The TSA 25 land-base netdowns are embedded in the official THLB. Applied constraints are the 272,061 m3/yr AAC, the two-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. The cedar cap, Mosquito Lake/Slatechuck, karst, VQO, OGMA/old forest, stand-level retention, wildlife, cultural/monumental cedar and isolated areas are deferred because the local payloads are missing. Woodlots, municipal lands, economic operability, genetic gain, waste/grade 4, undercut and climate are deferred aspatial constraints; partial harvesting, future forest health, carbon and community-watershed ECA are not modelled. The compiled species data severely undercounts cedar, so the plan is not cedar-representative.
