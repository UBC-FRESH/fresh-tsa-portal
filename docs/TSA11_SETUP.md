# TSA 11 setup — Kamloops

Status: **10-year tactical plan complete**, with the 200,000 m³/yr
cedar/hemlock partition enforced. The September 2014 data package and May 2016
AAC rationale are local. Note: the bundle's TSA 11 is **Kamloops**, not
Okanagan; the previous next-step label was wrong.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 11 — Kamloops |
| Region | South |
| AAC from 2021-05-05 | **2,100,000 m³/yr** |
| AAC 2016–2021 | 2,300,000 m³/yr |
| Cedar/hemlock partition | **200,000 m³/yr** (stands older than 140 years) |
| Effective date | 2021-05-05 |
| TSA area | 2,769,477 ha |
| AFLB | 1,686,363 ha |
| THLB | 931,373 ha |
| Model blocks | 305,481 |
| Base-case scheduled blocks | 55,687 |
| Candidate sample | 20,000 blocks |

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-979**, **BC-SAW-167**, **BC-SAW-66**, **BC-SAW-551** (all Barriere), **BC-PAP-963** (Kamloops) |
| Live/dead | No live/dead partition; dead pine and grade 4 embedded in the AAC but not in the live tactical plan |
| AAC | **2,100,000 m³/yr** (1,900,000 sawlog + 200,000 cedar/hemlock) |
| Partition | Cedar/hemlock partition enforced at 200,000 m³/yr |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000 blocks: all 1,715 CW/HW-leading blocks >140 years plus 18,285 random other blocks |
| Transport | five-mill route with one spur per block and component bridges |

Sawlog mill targets:

| Mill | Sawlog target (m³/yr) | Cedar/hemlock target (m³/yr) |
|---|---:|---:|
| `BC-SAW-979` | 614,485 | — |
| `BC-SAW-167` | 48,940 | **200,000** |
| `BC-SAW-66` | 169,205 | — |
| `BC-SAW-551` | 82,587 | — |
| `BC-PAP-963` | 984,783 | — |
| **Total** | **1,900,000** | **200,000** |

The 200,000 m³/yr partition is assigned to `BC-SAW-167` (Gilbert Smith, Barriere),
the local mill that expressed interest in old cedar/hemlock stands; its sawlog
target is reduced accordingly.

## Constraint register

`docs/TSA11_CONSTRAINTS.md` and
`runtime/industrial/tsa11_setup/constraint_register.json` record the Kamloops
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC, five mills, 10-year plan, native TSR ages/utilization, multi-mill route, cedar/hemlock partition |
| Deferred spatial layers | 7 | VQO, adjacency/patch size, community watersheds, mule deer UWR, caribou modified/corridor, FSW, riparian/WTR/WHA |
| Deferred aspatial constraints | 2 | NRL 116,000 m³/yr, dead pine/grade 4 |
| Not modelled | 3 | deciduous partition, natural disturbance outside THLB, draft mule deer GAR order |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, AAC rationale, model universe and THLB; the VQO/adjacency/
watershed/UWR/caribou/FSW/riparian/WHA layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **49.84M m³** |
| Candidate area | **299,667 ha** |
| Component bridges | **1,543** |
| Bridge length | **303.9 km** (max 4.95 km) |
| Spur length | **5,559.4 km** |
| Road components | 1,546 |
| Mills | 5 |

The 1,543 component bridges are straight-line connectors costed as potential
road, not surveyed bridges; route costs are indicative. Transport is 29% of the
partition objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 93,140 |
| Sawlog production | **19,000,000 m³** |
| Cedar/hemlock production | **2,000,000 m³** |
| Total production | **21,000,000 m³** |
| Annual total | **2,100,000 m³/yr** (1.9M sawlog + 0.2M C/H, exact every year) |
| `BC-SAW-979` | 6,144,850 m³ total |
| `BC-SAW-167` | 2,489,400 m³ total (489,400 sawlog + 2,000,000 C/H) |
| `BC-SAW-66` | 1,692,050 m³ total |
| `BC-SAW-551` | 825,870 m³ total |
| `BC-PAP-963` | 9,847,830 m³ total |
| Objective | **496,888,190 CAD** |
| Termination | **optimal** |
| Solve time | 19.2 s |
| Build time | 545.1 s |

Mill consumption, product totals, and annual harvest are exact, with zero
inventory carryover.

## No-partition sensitivity

The same 20,000-block pool without the partition constraint gives an objective
of **478,382,268 CAD** but harvests only **10,974 m³/yr** from CW/HW-leading
stands older than 140 years — 5.5% of the 200,000 m³/yr partition. This is why
the partition-enforced variant is the primary plan.

## Caveats

- The facility list contains no Kamloops sawmills other than the Barriere
  sawmills and the Kruger Kamloops pulp mill. `BC-PAP-963` therefore takes
  **984,783 m³/yr (47% of the AAC)**; this is a data limitation, not a mill
  apportionment finding.
- The 200,000 m³/yr partition is apportioned to NRFLs and BCTS, not to a
  specific mill; assigning it to `BC-SAW-167` is a modelling assumption.
- The candidate pool is a 20,000-block sample of 39,850 scheduled blocks with
  positive live volume, not the full 55,687-block scheduled universe.
- The 2014 data package leaves NRL Table 28 TBD; the 2016 rationale uses
  116,000 m³/yr from the district review.
- VQO, adjacency/patch size, community watersheds, mule deer UWR, caribou
  modified/corridor, FSW, and riparian/WTR/WHA verification are **deferred**,
  not satisfied.
- NRL, dead pine, and grade 4 are not applied.
- The deciduous partition, natural disturbance outside the THLB, and the draft
  mule deer GAR order are **not modelled**.
- The plan uses two products (sawlog and cedar/hemlock); other species and grade
  mix are aggregated.

## Evidence

- `runtime/industrial/tsa11_setup/verification.json`
- `runtime/industrial/tsa11_setup/constraint_register.json`
- `data/tsr_reference/tsa-11/11tsdp_14.pdf`
- `data/tsr_reference/tsa-11/11tsra2016_2.pdf`
- `scenarios/industrial/tsa11_tactical/route_summary.json`
- `scenarios/industrial/tsa11_tactical_partition/scenario.yaml`
- `tsa-instances-consistent/tsa-11/ws4/build/tsa11_tactical_partition/out/result.json`
- `tsa-instances-consistent/tsa-11/ws4/build/tsa11_tactical/out/result.json` (sensitivity)

## Next steps

1. Fetch the TSA 11 VQO/adjacency/community-watershed/UWR/caribou/FSW/riparian/
   WTR/WHA payloads and apply the deferred constraints.
2. Add NRL 116,000 m³/yr and dead pine/grade 4 to a full NDY/strategic run.
3. Confirm the mill set and the partition assignment to `BC-SAW-167`.
4. Review the partition enforcement as an operating assumption.
5. Start the next available TSA using the same runbook.
