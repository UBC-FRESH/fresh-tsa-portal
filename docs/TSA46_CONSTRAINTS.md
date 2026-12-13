# TSA 46 constraint register — GBR North

Status: **screening plan complete**. Source: Great Bear Rainforest (Forest Management) Regulation, B.C. Reg. 328/2016; FEMIC/VRI public full-fragment geometry; portal AAC/MAI-derived THLB.

**Principle:** The portal instance THLB is a public AAC/MAI-derived proxy, not an official TSR land base. The GBR Order land-base and constraint spatial layers are not local. Apply only constraints with a local payload and a clear tactical representation; label the result screening-only.

## Applied

| Constraint | Rule / value | Status |
|---|---|---|
| AAC | AAC 803,000 m3/yr from 2017-01-01 (B.C. Reg. 328/2016). | **applied** |
| Mill set | BC-SAW-488, BC-SAW-1153, BC-SAW-711. | **applied** |
| Ten-year tactical plan | 20,000-block candidate pool; FHOPS optimal. 8,030,000 m3 over 10 years at 803,000 m3/yr. | **applied** |
| Native TSR ages and utilization | FEMIC compiled curves; native minimum harvestable criteria and utilization. | **applied** |
| Multi-mill route | 20,000 blocks, 414 component bridges (331.9 km), 36,502.6 km spurs, 3 mills. | **applied** |

## AAC and partitions

| Item | Value |
|---|---:|
| AAC | **803,000 m³/yr** |
| Effective date | 2017-01-01 |
| Partition status | **published** |

| Partition | Volume | Area / species limitation |
|---|---:|---|
| Crown-land partition | 468,600 m³/yr | Crown land within the North Island Central Coast Forest District, outside the Owikeno Lake basin |
| Cedar partition | 113,200 m³/yr | Western redcedar and yellow cedar within the Coast Mountain Forest District |
| Unpartitioned | 221,200 m³/yr | remainder |

Source: B.C. Reg. 328/2016, s.6. The model universe lacks district, Owikeno Lake basin and cedar-species attributes, so these partitions are documented but not enforced spatially.

## THLB reconciliation

| Item | Value |
|---|---:|
| Derived instance THLB | 176,670.3 ha |
| Official FAIB GDB total (all active vintages) | 207,622.3 ha |
| Model AFLB | 2,375,677.4 ha |

The spatial THLB pattern is reconstructed from public FEMIC/VRI data and calibrated to the AAC/MAI target (176,670 ha). FEMIC reports 268,970 ha predecessor-derived managed area; the official FAIB GDB has three active old-TSA vintages totalling 207,622 ha (latest single version 113,294 ha). The official layer is Access Only and is used for comparison, not as the plan land base.

## Geometry reconstruction

| Item | Value |
|---|---:|
| FEMIC full VRI fragments | 169,554 |
| Model universe blocks | 169,554 |
| Compiled blocks | 169,554 |
| Compiled blocks with geometry | **169,554** (100.00%) |
| Compiled blocks without geometry | 0 |
| Candidate blocks | **20,000** |
| Candidate live volume | 62.27M m³ |
| Candidate area | 128,185.3 ha |

Source: `femic/external/femic-tsa46-instance/runtime/tsa46_full_vdyp_20261023/fragments_full.geojson + thlb_calibrated_checkpoint.feather`. The FEMIC GeoJSON is labelled EPSG:4326 but carries EPSG:3005 coordinates; centroids were computed in EPSG:3005 and transformed to EPSG:4326.

## Deferred spatial layers

| Constraint | Rule / value | Status | Consequence |
|---|---|---|---|
| GBR zoning and EBM spatial layers | The GBR Land Use Order defines protection, special management and general management zones, and ecosystem-based management objectives. | **deferred** | The plan does not enforce GBR zoning or EBM spatial targets. |
| OGMA and old-growth retention | The GBR Order and land-use objectives require old-forest retention and biodiversity conservation. | **deferred** | Old-growth retention is not re-verified spatially. |
| Riparian and fish habitat | Riparian reserves, management zones and fish-habitat protection apply under the GBR Order/FRPA. | **deferred** | Riparian buffers and fish-habitat constraints are not re-verified. |
| Wildlife habitat | Marbled murrelet, grizzly, moose, mountain goat and other species-at-risk habitat requirements apply. | **deferred** | Wildlife habitat constraints are not re-verified spatially. |
| Visual quality objectives | Scenic-area VQOs apply where legally established. | **deferred** | No visual disturbance cap is applied. |
| Cultural heritage and First Nations values | Archaeological sites, culturally modified trees and First Nations traditional-use values require protection and consultation. | **deferred** | Cultural and traditional-use constraints are not re-verified. |
| Community watersheds and hydrology | Community watershed and hydrological recovery objectives apply. | **deferred** | No community-watershed ECA or hydrology cap is applied. |
| AAC partition attributes | The published AAC partitions and species/area limitations are known, but the model universe lacks the district, Owikeno Lake basin and cedar-species attributes. | **deferred** | The published partitions are not enforced spatially. |
| Adjacency, cutblock size and patch size | FPPR and GBR patch-size/adjacency objectives apply. | **deferred** | No green-up or patch-size constraint is applied. |

## Deferred aspatial constraints

| Constraint | Rule / value | Status | Consequence |
|---|---|---|---|
| EBM aspatial old/mature seral targets | The GBR Order sets ecosystem-based management biodiversity and old/mature seral objectives. | **deferred** | Aspatial seral targets are not modelled. |
| VRI/inventory volume uncertainty | The VRI is photo-interpreted and has known volume bias; no local audit correction is applied. | **deferred** | The plan uses the compiled yield curves as-is. |
| Species proxy and yield-curve uncertainty | FEMIC uses TIPSY/VDYP curves and species proxies where tables are missing. | **deferred** | Species-level volumes are uncertain. |
| Dead volume and forest health | Dead volume, spruce beetle, windthrow and unsalvaged losses are not separately attributed. | **deferred** | No dead-volume or forest-health adjustment is applied. |
| Grade 4 and waste | Grade 4 cut-control credit and waste assessment affect effective harvest. | **deferred** | No grade 4 or waste adjustment is applied. |
| Climate change and cumulative effects | Climate and cumulative watershed effects are not quantified in the GBR Order. | **deferred** | No climate or cumulative-effects adjustment is applied. |
| Harvest performance and economic operability | Log markets, export access, mill economics and recent harvest performance are not modelled. | **deferred** | The plan is a physical-volume screening run, not a market-feasibility test. |

## Not modelled

| Constraint | Rule / value | Status | Consequence |
|---|---|---|---|
| Partial harvesting / alternative silviculture | The base case assumes clearcuts with reserves; selection and other partial systems are not modelled. | **not modelled** | No partial-cutting system is modelled. |
| Future forest health | Future forest health and disturbance are not modelled beyond existing conditions. | **not modelled** | No future forest-health adjustment is applied. |
| Carbon objectives | No forest management objectives for carbon were modelled. | **not modelled** | No carbon objective is included. |
| Community watershed ECA | Community watershed constraints are managed through the GBR Order/FSP requirements; no separate ECA model is applied. | **not modelled** | No community-watershed ECA cap is applied. |

## Embedded THLB netdowns (do not reapply)

| Embedded THLB netdown |
|---|
| GBR Land Use Order protection and special forest management zones, protected areas and conservancies |
| Non-Crown land, private land, Indian reserves and area-based tenures (TFLs, woodlots, community forests, FNWLs) |
| Non-forested, non-productive, alpine and low-productivity forest |
| Old-growth management areas and EBM old-forest retention |
| Riparian reserves, riparian management zones, fish habitat and lakeshore areas |
| Wildlife habitat areas and ungulate winter range (marbled murrelet, grizzly, moose, mountain goat, species at risk) |
| Visual quality objectives and scenic areas |
| Wildlife tree retention and stand-level retention |
| Cultural heritage, archaeological sites and First Nations traditional-use values |
| Community watersheds and hydrological constraints |
| Roads, trails, landings, operability and steep slopes |
| Problem forest types and low-volume stands |
| Deciduous-leading stands and non-merchantable volume |

## Route and plan

| KPI | Value |
|---|---:|
| Candidate blocks | 20,000 |
| Component bridges | 414 |
| Bridge length | 331.9 km (max 5.91 km) |
| Spur length | 36,502.6 km |
| Transport share of objective | 75.0% |
| 10-year production | 8,030,000 m³ |
| Annual production | 803,000 m³/yr |
| Objective | 541,419,977 CAD |
| Termination | optimal |
| Solve / build | 13.96 s / 275.46 s |

## Conclusion

TSA 46 (GBR North) has a screening 10-year tactical plan built on the public FEMIC/VRI full-fragment geometry and the portal AAC/MAI-derived THLB. The plan covers 169,554 of 169,554 scheduled blocks (100.00%) and produces 8,030,000 m3 at exactly 803,000 m3/yr. The GBR zoning/EBM, OGMA, riparian, wildlife, VQO, cultural, watershed and adjacency layers are deferred; the official partitions are documented but not enforced spatially. The plan is screening-only: not a TSR base case or an operational plan.
