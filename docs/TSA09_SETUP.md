# TSA 09 setup — Invermere

Status: **10-year tactical plan complete**. The October 2015 data package and
June 2017 AAC rationale are local and were used for the constraint register. The
plan is a volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 09 — Invermere |
| Region | South |
| AAC from 2022-06-30 | **424,800 m³/yr** |
| AAC 2017–2022 | 496,720 m³/yr |
| Effective date | 2022-06-30 |
| TSA area | 1,315,602 ha |
| AFLB | 577,004 ha |
| THLB | 195,614 ha |
| Model blocks | 199,062 |
| Base-case scheduled blocks | 15,022 |
| Base-case harvest target | 447,158 m³/yr (20-period TSR base case) |

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-141** (Radium Hot Springs), **BC-SAW-132** (Elko), **BC-SAW-456** (Cranbrook) |
| Live/dead | No live/dead partition; dead potential about 5.8% of cut-accountable volume, embedded in the AAC |
| AAC | **424,800 m³/yr** |
| Partitions | None (FMER partition removed in 2017; PFT is a harvest priority, not an AAC partition) |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 12,689 of 15,022 scheduled blocks with positive live volume |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-141` | 206,281 |
| `BC-SAW-132` | 209,340 |
| `BC-SAW-456` | 9,179 |
| **Total** | **424,800** |

## Constraint register

`docs/TSA09_CONSTRAINTS.md` and
`runtime/industrial/tsa09_setup/constraint_register.json` record the Invermere
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 17 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 7 | VQO, green-up/adjacency, mature/old seral, UWR U-4-006, community watersheds, steep-slope distribution, riparian/WTR/WHA |
| Deferred aspatial constraints | 2 | NRL 14,811 m³/yr, dead potential/grade 4 |
| Not modelled | 5 | harvest priority sequence, PFT priority, FMER priority, patch size, grizzly habitat |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, AAC rationale, model universe and THLB; the VQO/seral/UWR/
community-watershed/slope/riparian/WHA layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **12,689** |
| Candidate live volume | **23.66M m³** |
| Candidate area | **118,708 ha** |
| Component bridges | **613** |
| Bridge length | **69.8 km** (max 3.74 km) |
| Spur length | **7,162.9 km** |
| Road components | 616 |
| Mills | 3 |

Transport is 34% of the objective. The 613 component bridges are straight-line
connectors costed as potential road, not surveyed bridges; route costs are
indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 12,689 |
| Options / transport arcs | 12,689 / 38,067 |
| Sawlog production | **4,248,000 m³** |
| Annual live | **424,800 m³/yr** (exact every year) |
| `BC-SAW-141` | 2,062,810 m³ total |
| `BC-SAW-132` | 2,093,400 m³ total |
| `BC-SAW-456` | 91,790 m³ total |
| Objective | **108,972,888 CAD** |
| Termination | **optimal** |
| Solve time | 7.2 s |
| Build time | 111.8 s |

Destination totals over 10 years match the targets exactly. Annual production is
exactly 424,800 m³ in all ten years.

## Caveats

- The 12,689-block pool excludes **2,333 scheduled blocks with zero live volume**
  at current age; the full 15,022-block scheduled universe is not harvested.
- The plan is a tactical volume/route screen, not a spatial harvest schedule.
- VQO, green-up/adjacency, mature/old seral, UWR U-4-006, community-watershed
  cover, steep-slope distribution, and riparian/WTR/WHA verification are
  **deferred**, not satisfied.
- NRL (14,811 m³/yr) and dead potential/grade 4 are not applied.
- The harvest priority sequence, PFT/FMER priorities, patch size, and grizzly
  habitat are **not modelled**.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa09_setup/verification.json`
- `runtime/industrial/tsa09_setup/constraint_register.json`
- `data/tsr_reference/tsa-09/09tsdp15.pdf`
- `data/tsr_reference/tsa-09/09ts2017ra.pdf`
- `scenarios/industrial/tsa09_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-09/ws4/build/tsa09_tactical/summary.json`

## Next steps

1. Fetch the TSA 09 VQO/green-up/seral/UWR/community-watershed/slope/riparian
   payloads and apply the deferred constraints.
2. Add NRL 14,811 m³/yr and dead potential to a full NDY/strategic run.
3. Check the 2,333 scheduled blocks with zero live volume.
4. Start the next available TSA using the same runbook.
