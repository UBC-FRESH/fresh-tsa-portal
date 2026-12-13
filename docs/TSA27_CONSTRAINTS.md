# TSA 27 constraint register — Revelstoke

Source: Rationale for Allowable Annual Cut Determination, Revelstoke TSA, July 2011; Revelstoke TSR #4 Data Package, November 2009; BC TSA instance metadata for the 2022 Table 14 target.

**Principle:** The official reconstructed THLB (51,454 ha in the instance; 57,908 ha in the 2011 rationale) already embeds the land-base netdowns, including non-TSA ownership, non-forest, caribou reserves, OGMA/MOGMA, UWR, VQO, wildlife tree retention, grizzly buffers and the Revelstoke Mountain Resort boundary. Do not reapply them. Apply only constraints with a local payload and a clear tactical representation.

## Applied

| Constraint | TSA 27 rule / value | Status | Evidence |
|---|---|---|---|
| AAC | AAC 225,000 m3/yr from 2011-07-28. The determination has no AAC partitions. | **applied** | tsa27_tactical/summary.json |
| Mill set | BC-SAW-281 (Revelstoke, Gorman/Downie), BC-SAW-1704 (Revelstoke, Joe Kozek), BC-SAW-704 (Malakwa, Hyde). | **applied** | scenarios/industrial/tsa27_tactical/facilities.csv |
| Ten-year tactical plan | 3,142-block candidate pool; FHOPS optimal. 2,250,000 m3 over 10 years at 225,000 m3/yr. | **applied** | tsa27_tactical/summary.json |
| Native TSR harvest ages and utilization | Compiled-tsr curves; native minimum harvestable criteria and utilization; no prior-TSA age override. | **applied** | compiled-tsr/treatments.parquet |
| Multi-mill route | 3,142 blocks, 102 component bridges (18.8 km), 3,215.0 km spurs, 3 mills. | **applied** | scenarios/industrial/tsa27_tactical/route_summary.json |

## AAC and partitions

| Item | Value |
|---|---:|
| AAC from 2011-07-28 | **225,000 m³/yr** |
| AAC partitions | **no_aac_partitions** |
| Base case initial level | 207,000 m³/yr |
| Rationale-adjusted initial | 226,000 m³/yr |
| Base case mid-term | 135,900 m³/yr |
| Long-term level | 240,500 m³/yr |

The 2011 determination sets a single AAC of 225,000 m3/yr with no partitions. The base case initial level is 207,000 m3/yr; the rationale's VRI-audit, dead-potential and managed-stand adjustments imply about 226,000 m3/yr, and the AAC is 225,000. The tactical plan uses 225,000 m3/yr.

## THLB reconciliation

| Item | Value |
|---|---:|
| Rationale THLB | 57,908 ha |
| Rationale CFLB | 236,126 ha |
| Instance THLB | 51,454 ha |
| Instance AFLB | 216,217 ha |

The 2011 rationale's land-base section and the official 2009 layer give 57,908 ha THLB. The instance scales the 2009 layer down to the 2022 Table 14 target, giving 51,454 ha THLB (11.1% lower). The plan uses the smaller instance THLB. The rationale's base-case narrative also cites 78,018 ha, which is an intermediate/operable figure, not the final THLB.

## Deferred spatial layers

| Constraint | TSA 27 rule / value | Status | Consequence |
|---|---|---|---|
| OGMA and MOGMA spatial biodiversity | The RHLPO spatially defines old and mature-plus-old retention. OGMAs/MOGMAs are applied for the first 10 years, then aspatial forest-cover constraints. Within the THLB, 23,000 ha of old and 11,000 ha of mature-plus-old are tightly constrained. | **deferred** | Old/mature-plus-old retention is not re-verified spatially. |
| Caribou reserves | GAR order U-3-005 (2009, amended 2010) established status-quo and incremental no-harvest reserves for the Revelstoke-Shuswap herd, excluding 18,909 ha from the THLB. | **deferred** | Caribou reserves are not re-verified spatially. |
| Ungulate winter range | GAR order U-4-001 (2007) requires 10-40% of each UWR management unit above a 60-100 year threshold and no more than 40% below 21 years. | **deferred** | Mule deer and moose winter-range structure is not re-verified. |
| Visual quality objectives | VQOs cover 16,222 ha (about 28% of the THLB). They are modelled as maximum disturbance constraints; visual design is expected to improve as harvest shifts into scenic areas. | **deferred** | No visual disturbance cap is applied. |
| Grizzly bear avalanche chute buffers | The RHLPO requires a 50 m forested buffer on one side of avalanche chutes in high-value grizzly habitat; about 70% of the mapping was complete and unvalidated at the time of the analysis. | **deferred** | Grizzly bear buffers are not re-verified spatially. |
| Wildlife tree retention | Existing WTPs were excluded from the THLB; future retention uses the 7% default and a 500 m maximum spacing, reducing future yields by 0.41%. | **deferred** | Existing and future wildlife tree retention is not re-verified spatially. |
| Problem forest types | Balsam-leading (>80% balsam) and hemlock-leading (>80% hemlock) stands were included in the THLB based on 2002-2007 harvest performance; hemlock harvest later declined. Excluding hemlock-leading stands would reduce short/mid supply about 6% and long-term supply about 5%. | **deferred** | The plan may over-harvest hemlock-leading stands relative to recent performance. |
| Deciduous-leading stands | Deciduous species are not harvested extensively; the base case yield tables should have excluded deciduous volume, which overestimated short-term supply by 2.6-3.5%. | **deferred** | The deciduous volume overestimate is removed from the plan by excluding deciduous-leading stands, but mixed stands may still carry some deciduous volume. |
| Riparian, watersheds, trails and cultural heritage | Riparian reserves, community watersheds, trails and archaeological/cultural values are managed through the RHLPO, FRPA and FSPs; known sites are assumed to overlap other reserves. | **deferred** | Riparian, watershed, trail and cultural constraints are not re-verified spatially. |

### Data availability

| Layer | Status |
|---|---|
| TSA 27 2011 AAC rationale | present (27ts11ra.pdf and extracted text, July 2011) |
| TSA 27 2010 data package | present (Revelstoke_TSR4_Data_Package_23_Nov_09.pdf and extracted text) |
| TSA 27 2010 analysis report | not fetched; the rationale references the Forsite TSR #4 analysis report |
| TSA 27 TSR instance | present (compiled-tsr, base_case_tsr) |
| Spatial THLB | present: official 2009 binary THLB surface (236,125.5 ha AFLB / 57,907.5 ha THLB), scaled to the 2022 Table 14 target (216,217 ha AFLB / 51,454 ha THLB); 8,144 polygons |
| VRI | present: 53,380 VRI rows / 216,217 ha |
| Deciduous | species-leading present (ACT/EP/AT); deciduous-leading stands excluded from the candidate pool |
| Dead potential | not separately attributed; the compiled-tsr is a live-volume model |
| OGMA/MOGMA | missing |
| Visual quality objectives | missing |
| Ungulate winter range | missing |
| Caribou | missing |
| Grizzly | missing |
| Wildlife tree retention | missing |
| Riparian | missing |
| Watersheds | missing |
| Trails | missing |
| Cultural heritage | missing |

The deferred layers are documented, not satisfied. Fetching the spatial
payloads is a manual DataLad/BCGW step.

## Deferred aspatial constraints

| Constraint | TSA 27 rule / value | Status | Consequence |
|---|---|---|---|
| Deciduous volume adjustment | Removing deciduous volume from existing stand yield tables reduced short-term supply by 2.6-3.5%; the determination accounted for about a 3% overestimate. | **deferred** | The AAC already embeds the adjustment; the plan excludes deciduous-leading stands but does not subtract mixed-stand deciduous volume. |
| VRI audit volume adjustment | The VRI audit found inventory volumes underestimated by about 17% overall; applying audit-corrected volumes for hemlock, cedar and spruce-balsam increased short- and mid-term supply by 7% and 4%. | **deferred** | The AAC embeds the adjustment; the compiled-tsr yields are used as-is. |
| Interior log grade and dead potential | The 2006 interior log grade change means Grade 3/5 dead and dry volume counts against the AAC; dead potential is 3.7-5.1% of green volume in existing stands older than 60 years, and the base case omitted it. | **deferred** | The AAC includes an allowance, but dead potential is not separately attributed in the live-volume model. |
| Managed stand age and genetic gain | Incorrect age assignments for some managed stands and overestimation of average genetic gain resulted in about a 3% mid-term underestimation. | **deferred** | The AAC embeds the adjustment; the compiled curves are used as-is. |
| Problem forest type harvest performance | Hemlock-leading stands were included based on 2002-2007 harvest, but harvest later declined; excluding them would reduce short/mid supply about 6% and long-term supply about 5%. | **deferred** | The plan does not model the hemlock harvest decline. |
| Climate change and cumulative effects | Climate change and cumulative watershed effects are not quantified in the determination. | **deferred** | No climate or cumulative-effects adjustment is applied. |
| Harvest performance and economic operability | The base case initial level is 207,000 m3/yr; the rationale's adjustments imply about 226,000 m3/yr, and the AAC is 225,000. Recent harvest performance and mill economics are not modelled. | **deferred** | The plan is a physical-volume plan, not a market-feasibility test. |

## Not modelled

| Constraint | TSA 27 rule / value | Status | Consequence |
|---|---|---|---|
| Partial harvesting / alternative silviculture | The base case assumes clearcuts with reserves; selection and other partial systems are not modelled. | **not modelled** | No partial-cutting system is modelled. |
| Future forest health | Future forest health and disturbance are not modelled beyond existing conditions. | **not modelled** | No future forest-health adjustment is applied. |
| Carbon objectives | No forest management objectives for carbon were modelled. | **not modelled** | No carbon objective is included. |
| Community watershed ECA | Community watershed constraints are managed through RHLPO/FSP requirements; no separate ECA model is applied. | **not modelled** | No community-watershed ECA cap is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| TFLs and non-TSA ownership classes (TFL 23, TFL 55, TFL 56, Mount Revelstoke and Glacier National Parks, private land, Indian reserves) |
| Non-forested and non-productive forest (about 55% of the 527,005 ha analysis area) |
| Caribou GAR order U-3-005 reserves (18,909 ha of status-quo and incremental reserves, plus inoperable caribou management areas) |
| OGMA and MOGMA spatial biodiversity reserves under the Revelstoke Higher Level Plan Order (23,000 ha old and 11,000 ha mature-plus-old tightly constrained) |
| Ungulate winter range U-4-001 for mule deer and moose (10-40% above the threshold age, maximum 40% below 21 years) |
| Visual quality objectives (16,222 ha, about 28% of the THLB; legally established in 2000 and updated in 2007) |
| Existing wildlife tree patches |
| Future wildlife tree retention (7% default cutblock retention; 0.41% future yield reduction) |
| Grizzly bear high-value avalanche chute buffers (50 m forested buffer under the RHLPO) |
| Revelstoke Mountain Resort boundary (excluded) |
| Problem forest types (balsam-leading >80% balsam; hemlock-leading >80% hemlock; included in the THLB but harvest-monitored) |
| Deciduous-leading stands (included in the base case, but deciduous volume should be excluded; about a 3% short-term overestimate) |
| Roads, trails, landings, operability/steep slopes, riparian reserves, community watersheds, cultural heritage and First Nations values |

The instance THLB is **51,454 ha**; AFLB is
**216,217 ha**. The 2011 rationale THLB is
**57,908 ha**; the instance scales the 2009 layer down to the
2022 Table 14 target.

## Live/dead

**no_live_dead_partition** — No live/dead partition. The AAC includes an allowance for dead potential (3.7-5.1% of green volume in stands older than 60 years), but the compiled-tsr is a live-volume model.

## Conclusion

The TSA 27 land-base netdowns are embedded in the official THLB. Applied constraints are the 225,000 m3/yr AAC, the three-mill set, native TSR ages and utilization, the multi-mill route, and the 10-year FHOPS tactical plan. OGMA/MOGMA, caribou, UWR, VQO, grizzly, wildlife tree retention, problem forest types, deciduous leading stands and riparian/trail/cultural values are deferred because the local payloads are missing. Deciduous volume, VRI audit, dead potential, managed-stand age/genetic gain, hemlock harvest decline, climate/cumulative effects and harvest performance are deferred aspatial constraints; partial harvesting, future forest health, carbon and community-watershed ECA are not modelled. The instance THLB is 51,454 ha versus 57,908 ha in the 2011 rationale, so the plan is conservative on land base.
