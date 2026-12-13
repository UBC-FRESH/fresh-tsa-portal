# TSA 23 setup — 100 Mile House

Status: **10-year live tactical plan complete**. The November 2013 rationale and
2012 data package are local. The current AAC is 967,805 m³/yr from 2018-11-07,
of which no more than **477,707 m³/yr is live**; the remaining 490,098 m³/yr is
dead volume. The compiled dataset is live-only, so the plan covers the live
partition and defers the dead component.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 23 — 100 Mile House |
| Region | South |
| AAC from 2018-11-07 | **967,805 m³/yr** |
| AAC 2013–2018 | 2,000,000 m³/yr (live max 500,000) |
| Live maximum | **477,707 m³/yr** |
| Dead component | **490,098 m³/yr** |
| Partitions | Live/dead |
| TSA area | 1,235,979 ha |
| AFLB | 839,789 ha |
| THLB | 670,372 ha |
| Model blocks | 213,750 |
| Base-case scheduled blocks | 36,010 |
| Candidate sample | 20,000 blocks |

The 2013 determination set 2.0M for 2013–2018 and 1.0M thereafter, both with a
500,000 m³/yr live maximum. The 2014 Clinton CFA reduced the AAC to 967,805 and
the live maximum to 477,707.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-697** (100 Mile House), **BC-SAW-810** (100 Mile House) |
| Live/dead | Live plan only; the 490,098 m³/yr dead component is deferred |
| AAC | **967,805 m³/yr** (live max 477,707) |
| Live plan | **477,707 m³/yr** enforced |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of 31,290 scheduled blocks with positive live volume |
| Transport | two-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-697` | 212,314 |
| `BC-SAW-810` | 265,393 |
| **Total** | **477,707** |

## Constraint register

`docs/TSA23_CONSTRAINTS.md` and
`runtime/industrial/tsa23_setup/constraint_register.json` record the 100 Mile
House stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 12 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC, live maximum, two mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 10 | dead component, OGMA, riparian/lakeshore, UWR, VQO, community watershed, seral, First Nations cultural areas, MPB dead pine, marginally economic types |
| Deferred aspatial constraints | 6 | NRL, area-based tenures, MPB mortality, log grade, future roads, site productivity |
| Not modelled | 4 | spatial block patterns, climate, partial harvesting, future forest health |

The **490,098 m³/yr dead component** is 50.6% of the AAC and is the largest gap
in the plan.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **47.45M m³** |
| Candidate area | **270,953 ha** |
| Component bridges | **1,188** |
| Bridge length | **291.6 km** (max 3.45 km) |
| Spur length | **7,782.5 km** |
| Road components | 1,190 |
| Mills | 2 |

The 1,188 component bridges are straight-line connectors costed as potential
road, not surveyed bridges; the 291.6 km total is severe. Transport is 14% of
the objective.

## 10-year FHOPS live tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 40,000 |
| Live production | **4,777,070 m³** |
| Annual live | **477,707 m³/yr** (exact every year, 49.4% of AAC) |
| `BC-SAW-697` | 2,123,140 m³ total |
| `BC-SAW-810` | 2,653,930 m³ total |
| Objective | **93,278,922 CAD** |
| Termination | **optimal** |
| Solve time | 10.8 s |
| Build time | 277.7 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **The 490,098 m³/yr dead component (50.6% of the AAC) is not modelled.**
  Dead pine has a 15-year shelf life and 41 million m³ was killed.
- The candidate pool is a 20,000-block sample of 31,290 blocks with positive live
  volume, not the full 36,010-block scheduled universe.
- OGMA (7,859 ha in THLB; 1% overestimate), riparian/lakeshore, UWR U-5-003,
  VQO, community watershed, seral, First Nations cultural areas and marginally
  economic types are **deferred**, not satisfied.
- NRL (15,000 m³/yr), area-based tenures (+22,000 m³/yr), MPB mortality
  (+20,000 m³/yr), log grade (+5%), future road density and site productivity are
  embedded in the AAC but not applied.
- The **291.6 km of component bridges** and 7,783 km of spurs are severe; route
  costs are indicative.
- Spatial block patterns, climate, partial harvesting and future forest health
  are **not modelled**.

## Evidence

- `runtime/industrial/tsa23_setup/verification.json`
- `runtime/industrial/tsa23_setup/constraint_register.json`
- `data/tsr_reference/tsa-23/100_mile_house_tsa_rationale.pdf`
- `data/tsr_reference/tsa-23/23tsdp12.pdf`
- `scenarios/industrial/tsa23_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-23/ws4/build/tsa23_tactical/summary.json`

## Next steps

1. Add per-block dead volume and a 15-year shelf life for the 490,098 m³/yr dead
   component.
2. Fetch the OGMA/riparian/UWR/VQO/watershed/seral/cultural payloads.
3. Add NRL, area-based tenure, MPB mortality, log grade and future-road
   adjustments to a full NDY/strategic run.
4. Confirm the two-mill set and the 292 km bridge estimate.
5. Start the next available TSA using the same runbook.
