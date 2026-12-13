# TSA 14 setup — Lakes

Status: **10-year live tactical plan complete**. The November 2019 AAC rationale
and June 2018 data package are local. The AAC has live conifer, live deciduous
and dead partitions; the compiled dataset is live-only, so the plan covers the
420,000 m³/yr live partition and defers the 550,000 m³/yr dead partition. Note:
the bundle's TSA 14 is **Lakes**, not Merritt; the previous next-step label was
wrong.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 14 — Lakes |
| Region | North |
| AAC from 2019-11-21 | **970,000 m³/yr** |
| Current AAC before determination | 1,648,660 m³/yr |
| Live conifer maximum | 400,000 m³/yr |
| Live deciduous maximum | 20,000 m³/yr |
| Dead maximum | **550,000 m³/yr** |
| Live plan target | **420,000 m³/yr** |
| Effective date | 2019-11-21 |
| TSA area | 1,577,482 ha |
| AFLB | 552,983 ha |
| THLB | 363,194 ha |
| Model blocks | 326,241 |
| Base-case scheduled blocks | 110,936 |
| Candidate sample | 20,000 blocks |

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1014**, **BC-SAW-1377**, **BC-SAW-1731** (all Burns Lake) |
| Live/dead | Live plan only; the dead partition is deferred |
| AAC | **970,000 m³/yr** (400,000 live conifer + 20,000 live deciduous + 550,000 dead) |
| Live plan | **420,000 m³/yr** enforced |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000 blocks: all 7,038 deciduous-leading blocks plus 12,962 random others |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Conifer target (m³/yr) | Deciduous target (m³/yr) |
|---|---:|---:|
| `BC-SAW-1014` | 345,852 | **20,000** |
| `BC-SAW-1377` | 25,269 | — |
| `BC-SAW-1731` | 28,879 | — |
| **Total** | **400,000** | **20,000** |

## Constraint register

`docs/TSA14_CONSTRAINTS.md` and
`runtime/industrial/tsa14_setup/constraint_register.json` record the Lakes
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 12 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC, live conifer/deciduous partition, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 7 | dead-volume partition, OGMA/riparian/WTR/UWR, seral/caribou, grizzly/moose/deer, VQO, hydrological ECA, low-live-volume performance |
| Deferred aspatial constraints | 5 | dead potential, deciduous by-catch, fire-impacted dead, settlement/FNWL adjustment, grade 4 |
| Not modelled | 4 | low-volume partition, partial harvesting, climate/carbon, watershed constraints |

The **550,000 m³/yr dead partition is deferred** because the compiled dataset
has no dead-volume attribute or curve. The plan covers only the 420,000 m³/yr
live partition.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **10.03M m³** |
| Candidate area | **54,606 ha** |
| Component bridges | **714** |
| Bridge length | **150.3 km** (max 2.86 km) |
| Spur length | **8,717.8 km** |
| Road components | 717 |
| Mills | 3 |

The 714 component bridges are straight-line connectors costed as potential
road, not surveyed bridges; route costs are indicative. Transport is 36% of the
partition objective.

## 10-year FHOPS live tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 54,006 |
| Live conifer production | **4,000,000 m³** |
| Live deciduous production | **200,000 m³** |
| Total live production | **4,200,000 m³** |
| Annual live | **420,000 m³/yr** (400,000 conifer + 20,000 deciduous, exact every year) |
| `BC-SAW-1014` | 3,658,520 m³ total |
| `BC-SAW-1377` | 252,690 m³ total |
| `BC-SAW-1731` | 288,790 m³ total |
| Objective | **110,316,962 CAD** |
| Termination | **optimal** |
| Solve time | 14.0 s |
| Build time | 515.7 s |

Mill consumption, product totals, and annual harvest are exact, with zero
inventory carryover.

## No-partition sensitivity

The same pool without the live conifer/deciduous partition gives an objective
of **108,852,264 CAD** but harvests about **62,806 m³/yr** from deciduous-leading
stands — 3.1× the 20,000 m³/yr deciduous maximum. This is why the
partition-enforced variant is the primary plan.

## Caveats

- **The 550,000 m³/yr dead partition is not modelled.** The compiled dataset has
  live volume only; the dead partition is 57% of the AAC. This is the largest
  gap in the TSA 14 plan.
- The candidate pool is a 20,000-block sample of 92,843 blocks with positive live
  volume, not the full 110,936-block scheduled universe.
- The AAC depends on shifting harvest to **low live-volume stands** (<170 m³/ha;
  beetle-affected 125 balsam / 80 pine / 82 spruce); no low-volume partition is
  enforced.
- OGMA (86,864 ha), riparian (19,619 ha net), WTR, mountain goat UWR, seral,
  caribou, grizzly/moose/deer, VQO, hydrological ECA and cultural layers are
  **deferred**, not satisfied.
- Dead potential (3%), deciduous by-catch (5%), fire-impacted dead (150,000
  m³/yr) and the settlement/FNWL net adjustment are embedded in the AAC but not
  applied to the tactical plan.
- The low-volume partition, partial harvesting, climate/carbon and watershed
  constraints are **not modelled**.
- The plan uses two live products (conifer and deciduous); species and grade mix
  are aggregated.

## Evidence

- `runtime/industrial/tsa14_setup/verification.json`
- `runtime/industrial/tsa14_setup/constraint_register.json`
- `data/tsr_reference/tsa-14/14tsra_2019.pdf`
- `data/tsr_reference/tsa-14/14tsdp_2018.pdf`
- `scenarios/industrial/tsa14_tactical/route_summary.json`
- `scenarios/industrial/tsa14_tactical_partition/scenario.yaml`
- `tsa-instances-consistent/tsa-14/ws4/build/tsa14_tactical_partition/out/result.json`
- `tsa-instances-consistent/tsa-14/ws4/build/tsa14_tactical/out/result.json` (sensitivity)

## Next steps

1. Add per-block dead volume and MPB/fire shelf-life attributes so the 550,000
   m³/yr dead partition can be modelled.
2. Fetch the OGMA/riparian/WTR/UWR/seral/caribou/grizzly/moose/deer/VQO/ECA/
   cultural payloads and apply the deferred constraints.
3. Add dead potential, deciduous by-catch, fire-impacted dead and the settlement/
   FNWL adjustment to a full NDY/strategic run.
4. Confirm the three-Burns Lake mill set.
5. Start the next available TSA using the same runbook.
