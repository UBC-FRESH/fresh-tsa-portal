# TSA 43 setup — Nass

Status: **10-year tactical accessible-conifer plan complete**. The Upper Nass
partition is deferred because there is no road access. The plan is a
volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 43 — Nass |
| Region | North |
| AAC | **865,000 m³/yr** |
| Effective date | 2013-09-06 |
| TSA area | 1,711,685 ha |
| AFLB | 639,368 ha |
| THLB | 189,174 ha |
| Model status | full |
| Model blocks | 35,995 |
| Base-case schedule | 20 × 10-year periods, **95,954,458 m³** |
| Base-case first-period rate | **825,482 m³/yr** |
| Base-case later rate | **407,000 m³/yr** |
| Base-case scheduled blocks | 2,816 |
| Base case vs AAC | 0.954× in period 1 |

The base case starts below the AAC and declines to about 407,000 m³/yr.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **Option A**: `BC-SAW-1437` (Kitwanga) + `BC-SAW-987` (Terrace) |
| Live/dead | **No live/dead partition** in the 2019 DPKG |
| Total AAC | **865,000 m³/yr** |
| Upper Nass partition | **200,000 m³/yr**, deferred (no road access) |
| Accessible plan | **665,000 m³/yr** |
| Deciduous | Deciduous-leading stands excluded from the THLB |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 1,676 conifer-leading scheduled blocks with geometry |
| Transport | two-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-1437` | 273,700 |
| `BC-SAW-987` | 391,300 |
| **Total** | **665,000** |

## Constraint register

`docs/TSA43_CONSTRAINTS.md` and
`runtime/industrial/tsa43_setup/constraint_register.json` record the Nass
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 16 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | accessible AAC, deciduous exclusion, option A mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 9 | Upper Nass access, VQO, adjacency, hydrology/ECA, UWR, grizzly, old growth/seral, WTR, riparian/ESA |
| Deferred aspatial constraints | 3 | NRL 6,284 m³/yr, mixed deciduous, dead potential |
| Not modelled | 1 | pine mushroom habitat |

The deferred layers are documented, not satisfied. The local dataset contains
the model universe and THLB; the VQO/OGMA/riparian/UWR/WHA/WTR/ECA and Upper
Nass layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **1,676** |
| Candidate live volume | **33.08M m³** |
| Candidate area | **85,076 ha** |
| Component bridges | **108** |
| Bridge length | **23.7 km** (max 2.27 km) |
| Spur length | **2,023 km** |
| Road components | 111 |
| Mills | 2 |

The 108 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 1,676 |
| Options / transport arcs | 1,676 / 3,352 |
| Conifer production | **6,650,000 m³** |
| Annual accessible live | **665,000 m³/yr** |
| `BC-SAW-1437` | 2,737,000 m³ total |
| `BC-SAW-987` | 3,913,000 m³ total |
| Objective | **222,129,595 CAD** |
| Termination | **optimal** |
| Solve time | 0.84 s |
| Build time | 1.27 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **631,750–698,250 m³** (95.0–105.0% of the accessible AAC).

## Caveats

- The **200,000 m³/yr Upper Nass partition is not included**. The DPKG says
  there is no road access and access development has been historically
  prohibitive. The plan covers the accessible 665,000 m³/yr.
- The 1,676-block pool is a tactical screen, not the full 35,995-block model
  universe.
- Deciduous-leading stands are excluded per the DPKG.
- VQO, adjacency, hydrology/ECA, UWR, grizzly, old growth/seral, WTR, and
  riparian/ESA constraints are **deferred**, not satisfied.
- NRL (6,284 m³/yr), mixed-deciduous reduction, and dead-potential volume are
  not applied.

## Evidence

- `runtime/industrial/tsa43_setup/verification.json`
- `runtime/industrial/tsa43_setup/constraint_register.json`
- `scenarios/industrial/tsa43_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa43_tactical/block_routes.csv`
- `scenarios/industrial/tsa43_tactical/route_summary.json`
- `scenarios/industrial/tsa43_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-43/ws4/build/tsa43_tactical/summary.json`
- `tsa-instances-consistent/tsa-43/ws4/build/tsa43_tactical/out/result.json`

## Next steps

1. Confirm and spatially delineate the Upper Nass partition and access plan.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add NRL, mixed-deciduous reduction, and dead-potential volume to a full
   NDY/strategic run.
4. Start the next available TSA using the same runbook.
