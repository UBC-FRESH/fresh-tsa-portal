# TSA 40 setup — Fort St. John

Status: **10-year tactical plan complete** with conifer/deciduous partitions.
The plan is a volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 40 — Fort St. John |
| Region | North |
| AAC | **2,115,000 m³/yr** |
| Effective date | 2018-05-10 |
| TSA area | 4,676,637 ha |
| AFLB | 2,757,161 ha |
| THLB | 1,020,817 ha |
| Model status | full |
| Model blocks | 557,446 |
| Base-case schedule | 20 × 10-year periods, **375,789,728 m³** |
| Base-case first-period rate | **2,115,323 m³/yr** |
| Base-case later rate | **1,800,000 m³/yr** |
| Base-case scheduled blocks | 44,138 |
| Base case vs AAC | 1.0002× in period 1 |

The base case starts at the AAC and steps down to 1.8M m³/yr. The first
period is close to the AAC; later periods are below it.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **Option A**: `BC-SAW-1171`, `BC-OSB-382`, `BC-SAW-383`, `BC-SAW-609` |
| Live/dead | **No live/dead partition** in the 2015 DPKG |
| Conifer partition | **1,200,000 m³/yr** |
| Deciduous partition | **915,000 m³/yr** |
| Horizon | **10-year first period**, 2026–2035 |
| AAC | 2,115,000 m³/yr |
| Candidate pool | all scheduled deciduous blocks + 5,000-block conifer sample |
| Transport | multi-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Product | Target (m³/yr) |
|---|---|---:|
| `BC-SAW-1171` | conifer | 436,800 |
| `BC-SAW-383` | conifer | 425,000 |
| `BC-SAW-609` | conifer | 338,200 |
| `BC-OSB-382` | deciduous | 837,334 |
| `DECIDUOUS_PARTITION` | deciduous | 77,666 |
| **Total** | | **2,115,000** |

## Constraint register

`docs/TSA40_CONSTRAINTS.md` and
`runtime/industrial/tsa40_setup/constraint_register.json` record the
Fort St. John stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC partitions, option A mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 7 | VQO, seral/early patch, WTP, riparian/ESA, caribou/UWR/WHA, OGMA, wildlife habitat |
| Deferred aspatial constraints | 3 | NRL 39,217 m³/yr, incidental deciduous, variable retention |
| Not modelled | 1 | cutblock adjacency (none in the SFMP) |

The deferred layers are documented, not satisfied. The local dataset contains
the model universe and THLB; the VQO/OGMA/riparian/NDU-seral/WTP/UWR/WHA
layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **15,421** |
| Candidate live volume | **55.95M m³** |
| Candidate area | **213,682 ha** |
| Deciduous blocks / volume | **10,421 / 38.20M m³** |
| Conifer blocks / volume | **5,000 / 17.74M m³** |
| Component bridges | **5,460** |
| Bridge length | **2,879.3 km** (max 5.84 km) |
| Spur length | **12,491 km** |
| Road components | 5,463 |
| Mills | 4 real mills + deciduous partition |

**Route data-quality flag:** 5,460 component bridges / 2,879 km is a major
fragmentation artifact. The bridges are straight-line connectors costed as
potential road, not surveyed bridges. Route costs are indicative and should be
rebuilt before operational use.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 15,421 |
| Options / transport arcs | 15,421 / 35,842 |
| Conifer | **12,000,000 m³** |
| Deciduous | **9,150,000 m³** |
| Total live | **21,150,000 m³** |
| Annual live | **2,115,000 m³/yr** |
| `BC-SAW-1171` | 4,368,000 m³ total |
| `BC-SAW-383` | 4,250,000 m³ total |
| `BC-SAW-609` | 3,382,000 m³ total |
| `BC-OSB-382` | 8,373,340 m³ total |
| `DECIDUOUS_PARTITION` | 776,660 m³ total |
| Objective | **737,471,901 CAD** |
| Termination | **optimal** |
| Solve time | 9.1 s |
| Build time | 298.9 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **2,089,148–2,140,852 m³** (98.8–101.2% of AAC).

## Caveats

- The 15,421-block pool is a tactical screen, not the full 557,446-block model
  universe.
- The route graph has 5,463 components; the 5,460 component bridges are a
  major data-quality flag.
- VQO, seral/early-patch, WTP, riparian/ESA, caribou/UWR/WHA, OGMA, and
  wildlife habitat constraints are **deferred**, not satisfied.
- NRL (39,217 m³/yr), incidental deciduous, and variable retention are not
  applied.
- The conifer mill targets are proportional to capacity; the OSB mill takes
  its capacity and the remaining deciduous volume goes to a partition
  facility.

## Evidence

- `runtime/industrial/tsa40_setup/verification.json`
- `runtime/industrial/tsa40_setup/constraint_register.json`
- `scenarios/industrial/tsa40_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa40_tactical/block_routes.csv`
- `scenarios/industrial/tsa40_tactical/route_summary.json`
- `scenarios/industrial/tsa40_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-40/ws4/build/tsa40_tactical/summary.json`
- `tsa-instances-consistent/tsa-40/ws4/build/tsa40_tactical/out/result.json`

## Next steps

1. Rebuild the TSA 40 road graph; the component-bridge count is too high for
   production use.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add NRL, incidental deciduous, and variable retention to a full
   NDY/strategic run.
4. Start the next available TSA using the same runbook.
