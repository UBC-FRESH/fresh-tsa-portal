# TSA 15 setup — Lillooet

Status: **10-year live tactical plan complete**. The October 2023 AAC rationale
and January 2021 data package are local. The AAC has a 300,000 m³/yr live
maximum (including a 180,000 m³/yr live-slope<40% maximum) and a 75,000 m³/yr
dead component; the compiled dataset has neither dead volume nor slope class, so
the plan covers the 300,000 m³/yr live portion and defers both partitions.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 15 — Lillooet |
| Region | South |
| AAC from 2023-10-12 | **375,000 m³/yr** |
| Current AAC before determination | 570,000 m³/yr |
| Live maximum | 300,000 m³/yr |
| Live slope <40% maximum | 180,000 m³/yr |
| Dead component | **75,000 m³/yr** |
| Live plan target | **300,000 m³/yr** |
| Effective date | 2023-10-12 |
| TSA area | 1,125,025 ha |
| AFLB | 513,859 ha |
| THLB | 163,040 ha |
| Model blocks | 210,795 |
| Base-case scheduled blocks | 28,046 |
| Candidate pool | 27,370 blocks |

The live AAC is 3.6% below the 311,359 m³/yr base case and 47% below the
current AAC. The 75,000 m³/yr dead component is added to encourage salvage.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-PLY-168** (Lillooet), **BC-PLY-813** (Savona), **BC-SAW-535** (Merritt) |
| Live/dead | Live plan only; the 75,000 m³/yr dead component is deferred |
| AAC | **375,000 m³/yr** (300,000 live + 75,000 dead) |
| Live plan | **300,000 m³/yr** enforced |
| Slope partition | 180,000 m³/yr live-slope<40% maximum, deferred |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | all 27,370 scheduled blocks with positive live volume and geometry |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-PLY-168` | 42,315 |
| `BC-PLY-813` | 60,375 |
| `BC-SAW-535` | 197,310 |
| **Total** | **300,000** |

## Constraint register

`docs/TSA15_CONSTRAINTS.md` and
`runtime/industrial/tsa15_setup/constraint_register.json` record the Lillooet
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 12 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC, live maximum, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 8 | live-slope partition, dead-volume partition, TAP old growth, OGMA/WHA, grizzly, UWR/community watersheds, riparian/WTR, dry sites/low-volume stands |
| Deferred aspatial constraints | 5 | dead potential, cultural heritage, net quantified adjustment, wildfire/forest health, WUI |
| Not modelled | 4 | low-volume partition, partial cutting, climate, WUI fuel treatments |

The **75,000 m³/yr dead component** and the **180,000 m³/yr live-slope<40%
maximum** are deferred because the compiled dataset has no dead volume or slope
class.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **27,370** |
| Candidate live volume | **22.64M m³** |
| Candidate area | **107,102 ha** |
| Component bridges | **150** |
| Bridge length | **36.8 km** (max 2.2 km) |
| Spur length | **28,808.5 km** |
| Road components | 153 |
| Mills | 3 |

The **28,809 km of spurs** reflects a very dispersed small-block pattern; the
150 component bridges are straight-line connectors costed as potential road, not
surveyed bridges. Transport is 34% of the objective.

## 10-year FHOPS live tactical plan

| KPI | Value |
|---|---:|
| Planning units | 27,370 |
| Options / transport arcs | 27,370 / 82,110 |
| Live production | **3,000,000 m³** |
| Annual live | **300,000 m³/yr** (exact every year, 80% of AAC) |
| `BC-PLY-168` | 423,150 m³ total |
| `BC-PLY-813` | 603,750 m³ total |
| `BC-SAW-535` | 1,973,100 m³ total |
| Objective | **76,478,727 CAD** |
| Termination | **optimal** |
| Solve time | 21.2 s |
| Build time | 558.1 s |

Mill consumption and destination totals match the targets exactly every year,
with zero inventory carryover.

## Caveats

- **The 75,000 m³/yr dead component (20% of the AAC) is not modelled.** The
  compiled dataset has live volume only.
- **The 180,000 m³/yr live-slope<40% maximum is not enforced.** The partition
  also implies at least 120,000 m³/yr from slopes ≥40%; no slope class is in the
  compiled dataset.
- The 28,809 km of spurs is very high and suggests the economically accessible
  block pool may be smaller than the full scheduled universe.
- The candidate pool excludes **676 scheduled blocks with zero live volume** at
  current age.
- The AAC depends on shifting harvest to low-volume stands (150–220 m³/ha,
  49–85% of short-term harvest vs 25% historically); no low-volume partition is
  enforced.
- TAP old growth (72,000 ha), OGMA/WHA, grizzly GAR (3.5% long-term), UWR,
  community watersheds (24, 40,974 ha), riparian/WTR, dry-belt sites and
  cultural heritage are **deferred**, not satisfied.
- Dead potential (up to 9.3%), cultural heritage (−7%), wildfire/forest health
  and WUI (10,923 ha THLB) are not applied.
- Low-volume partition, partial cutting, climate and WUI fuel treatments are
  **not modelled**.

## Evidence

- `runtime/industrial/tsa15_setup/verification.json`
- `runtime/industrial/tsa15_setup/constraint_register.json`
- `data/tsr_reference/tsa-15/15ts_ra_2023.pdf`
- `data/tsr_reference/tsa-15/15ts_dpkg_Jan2021.pdf`
- `scenarios/industrial/tsa15_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-15/ws4/build/tsa15_tactical/summary.json`

## Next steps

1. Add per-block dead volume so the 75,000 m³/yr dead component can be modelled.
2. Add a per-block slope class so the 180,000 m³/yr live-slope<40% maximum and
   the 120,000 m³/yr steep-slope minimum can be enforced.
3. Fetch the TAP/OGMA/WHA/grizzly/UWR/watershed/riparian/WTR/dry-site/cultural
   payloads and apply the deferred constraints.
4. Add dead potential, cultural heritage, wildfire/forest-health and WUI
   adjustments to a full NDY/strategic run.
5. Confirm the mill set and the 28,809 km spur estimate.
6. Start the next available TSA using the same runbook.
