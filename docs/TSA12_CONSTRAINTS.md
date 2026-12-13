# TSA 12 constraint register — Kispiox

Source: Kispiox TSA AAC Rationale, July 2026; Kispiox TSA Data Package v4.1, 2007.

**Principle:** The official reconstructed THLB (265,619 ha) already embeds the land-base netdowns, including OGMA, core ecosystems, goat UWR, riparian, WTR, archaeological sites, inoperable and low-site exclusions. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 12 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 496,000 m3/yr effective 2026-07-02; no partitions. The current AAC before the determination was 987,636 m3/yr after FNWL N3A. | **applied** | tsa12_tactical/summary.json |
| Mill set | BC-SAW-1437 (Kitwanga), BC-SAW-352 (Smithers), BC-SAW-680 (Houston, proxy for the Burns Lake direction). | **applied** | scenarios/industrial/tsa12_tactical/facilities.csv |
| Ten-year tactical plan | 7,311-block pool; FHOPS optimal. 4,960,000 m3 over 10 years at 496,000 m3/yr. | **applied** | tsa12_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable ages and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 7,311 blocks, 128 component bridges (26.4 km), 9,897.8 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa12_tactical/route_summary.json |

## AAC

| Item | Value |
|---|---:|
| AAC from 2026-07-02 | **496,000 m³/yr** |
| Current AAC before determination | 987,636 m³/yr |
| Base case | 654,200 m³/yr |
| Partitions | None |

No partitions in the 2026 determination. The 2008 remote-area partition of 177,000 m3/yr was not continued.

## Deferred spatial layers

| Constraint | TSA 12 rule / value | Status | Consequence |
|---|---|---|---|
| TAP priority old-growth deferral areas | 21,103 ha of supported deferral areas (18,442 ha unprotected); about 30% of old forest in the THLB. Included in the THLB in the base case; exclusion sensitivity reduces timber supply 6.9%. | **deferred** | The plan may harvest in areas that are under voluntary old-growth deferral. |
| Moose UWR 6-040 (Xadda Moose - Cranberry, Kitwanga, Nangeese) | Approved March 20, 2025; not in the base case. Core winter habitat exclusion plus retention and managed-stand yield reductions reduce timber supply by 6.9%. | **deferred** | No moose winter-range constraint is applied; the AAC already accounts for the 6.9% overestimate. |
| Grizzly bear road density and seral habitat | Kispiox/West Babine SRMP legal objectives (100 m no-alteration buffers, mature seral, 20% road density >0.6 km/km2 in Shedin/Hanawald) are partially modelled; sensitivity reduces timber supply 13.7% (road density) or 14.3% (seral). | **deferred** | No grizzly road-density or seral cap is applied. |
| Hydrological integrity / equivalent clearcut area | ECA maximums in 4th Order Watersheds, community watersheds and mid-sized watersheds per the KEWP and SRMPs. | **deferred** | No ECA cap is applied. |
| Visual quality, patch size and ecosystem networks | Visual quality objectives, patch-size distribution and ecosystem-network cover constraints are listed as accepted factors and modelled in the base case. | **deferred** | No visual, patch-size or ecosystem-network cap is applied. |
| OGMA, core ecosystem, riparian and WTR verification | OGMA 81,612 ha, core ecosystems 19,664 ha, riparian 4,865 ha net and WTR 7,927 ha existing are embedded in the THLB. | **deferred** | The official THLB is used as-is; these constraints are not re-verified spatially. |
| Cedar management and Gitanyow cedar stands | About 697 ha of Gitanyow Cedar Stand Reserves are retained in the THLB with no more than 15% below 40 years; current cedar harvest is 33,500 m3/yr vs about 15,000 m3/yr sustainable; no cedar partition. | **deferred** | No cedar volume cap or partition is applied. |
| Post-1846 cultural heritage and Wilp boundaries | A 50 m no-harvest reserve on Wilp boundaries reduces timber supply 1.5%; post-1846 cultural features are not explicitly excluded. | **deferred** | No cultural-heritage or Wilp-boundary reserve is applied. |

### Data availability

| Layer | Status |
|---|---|
| TSA 12 2026 AAC rationale | present (kispiox_aac_rationale.pdf and extracted text, July 2026) |
| TSA 12 2007 data package | present (kispiox_data_package_v4.1.pdf and extracted text) |
| TSA 12 TSR instance | present (model universe, AFLB/LHLB checkpoints) |
| Spatial THLB | partial: official 2007/2009 THLB layer covers 49% of AFLB and is 35.9% above the 2026 THLB; instance calibrated to 265,619 ha |
| Visual quality objectives | missing |
| OGMA / core ecosystems | missing (embedded in THLB) |
| Riparian | missing (embedded in THLB) |
| UWR / WHA | missing (goat embedded; moose UWR not local) |
| Wildlife tree patches | missing (embedded in THLB) |
| TAP deferral areas | missing |
| Grizzly habitat | missing |
| Hydrology / ECA | missing |
| Cultural heritage | missing |
| Cedar | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 12 rule / value | Status | Consequence |
|---|---|---|---|
| Dead potential volume | Dead potential is estimated at an additional 16.3% of green volume; about 11.4% of cut-accountable volume historically; cedar is about 2.8% of dead potential and the short-term harvest may be underestimated by up to 0.5%. | **deferred** | The tactical plan uses live volume only and does not model dead potential or grade 4. |
| Forest inventory yield overestimate | The 2026 rationale concludes natural-stand yields are overestimated by 3.8%. | **deferred** | The tactical plan uses the compiled TSR curves; the AAC already accounts for the 3.8% overestimate. |
| Western balsam bark beetle (WBB) | Not accounting for the full WBB impact overestimates timber supply by 1.5%. | **deferred** | The tactical plan does not model future WBB mortality; the AAC already accounts for 1.5%. |
| Harvest scheduling / two remote geographic areas | Two geographic areas with high infrastructure costs were assumed to contribute to timber supply in the base case; excluding them is an unquantified overestimate. | **deferred** | The tactical plan may select blocks in areas that are not economically accessible. |

## Not modelled

| Constraint | TSA 12 rule / value | Status | Consequence |
|---|---|---|---|
| AAC partitions | The 2008 determination included a 177,000 m3/yr partition for geographically remote areas; the 2026 determination includes no partitions. | **not modelled** | No remote-area, cedar, old-growth or sawlog partition is enforced. |
| Deciduous / cottonwood partition | Deciduous and cottonwood are present but no deciduous partition is included in the 2026 AAC. | **not modelled** | Deciduous volume is not separated or constrained. |
| Red- and blue-listed plants and animals | No legal objectives for individual red- and blue-listed plants and animals; licensees protect occurrences operationally. | **not modelled** | No species-specific constraint is applied beyond the ecological-community THLB exclusion. |
| Pine mushroom habitat | Pine mushroom habitat is listed as an accepted factor; the 2026 rationale does not quantify a separate constraint. | **not modelled** | No pine mushroom habitat constraint is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| Non-provincial lands (FNWLs, TFLs, community forests, woodlots, private, federal, Nisga'a) |
| FNWL N3A overlap (26,318 ha; base case THLB overestimated 9.9%, accounted in AAC) |
| Physically inoperable areas (163,025 ha) |
| Economically inoperable and remote areas (218,971 ha; 372,611 ha excluded after overlap) |
| Old growth management areas (81,612 ha) |
| Core ecosystems in the West Babine SRMP (19,664 ha) |
| Red- and blue-listed ecological communities (1,231 ha; excluded in error, AAC +0.5%) |
| Riparian management areas (33,148 ha gross; 4,865 ha net THLB exclusion) |
| Mountain goat UWR U-6-006 (100% of forested area) |
| Existing wildlife tree retention areas (10,979 ha gross; 7,927 ha net) |
| Archaeological sites protected under the Heritage Conservation Act (4,149 ha) |
| Dominion Telegraph Trail and Gitanyow Grease Trail corridors (75% excluded; 25% of 200 m corridor retained) |
| Low-site and problem forest types |
| Roads, trails and landings |
| Future wildlife tree retention (7,775 ha over the analysis horizon) |

The official reconstructed THLB is **265,619 ha**;
AFLB is **762,961 ha**. The official 2007/2009 THLB layer
covers only 49% of the AFLB and is 35.9% above the 2026 THLB; the instance is
calibrated to 265,619 ha.

## Live/dead

**no_live_dead_partition** — No live/dead partition. Dead potential is 16.3% of green volume, but the base case assumed no contribution; cedar is about 2.8% of dead potential.

## Conclusion

The TSA 12 land-base netdowns are embedded in the official THLB. Applied constraints are the 496,000 m3/yr AAC, the three-mill set, native TSR ages/utilization, the multi-mill route, and the 10-year FHOPS tactical plan. TAP old-growth deferrals, moose UWR 6-040, grizzly road density/seral, hydrological ECA, visual/patch-size/ecosystem-network, OGMA/riparian/WTR verification, cedar management and cultural heritage are deferred because the local payloads are missing. Dead potential, inventory yield, WBB and remote-area harvest scheduling are deferred aspatial constraints; AAC partitions, deciduous, listed species and pine mushroom habitat are not modelled.
