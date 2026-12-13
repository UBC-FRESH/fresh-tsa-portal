# TSA 12 setup — Kispiox

Status: **10-year tactical plan complete**. The July 2026 AAC rationale is the
authoritative source; the 2007 data package provides historical layer detail.
Note: the bundle's TSA 12 is **Kispiox**, not Revelstoke; the previous next-step
label was wrong.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 12 — Kispiox |
| Region | North |
| AAC from 2026-07-02 | **496,000 m³/yr** |
| Current AAC before determination | 987,636 m³/yr |
| Base case | 654,200 m³/yr |
| Effective date | 2026-07-02 |
| TSA area | 1,301,316 ha (rationale: 1,301,337 ha) |
| AFLB | 762,961 ha |
| THLB | 265,619 ha |
| Model blocks | 61,186 |
| Base-case scheduled blocks | 7,425 |
| Candidate pool | 7,311 blocks |

The 2026 AAC is 49.8% below the current AAC and 24.2% below the base case. It
contains **no partitions**; the 2008 remote-area partition of 177,000 m³/yr was
not continued.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1437** (Kitwanga), **BC-SAW-352** (Smithers), **BC-SAW-680** (Houston, proxy for the Burns Lake direction) |
| Live/dead | No live/dead partition; dead potential 16.3% of green volume, not in the tactical plan |
| AAC | **496,000 m³/yr** |
| Partitions | None |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | all 7,311 scheduled blocks with positive live volume and geometry |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-1437` | 76,390 |
| `BC-SAW-352` | 179,078 |
| `BC-SAW-680` | 240,532 |
| **Total** | **496,000** |

## Constraint register

`docs/TSA12_CONSTRAINTS.md` and
`runtime/industrial/tsa12_setup/constraint_register.json` record the Kispiox
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 15 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 8 | TAP old-growth deferrals, moose UWR, grizzly road density/seral, hydrological ECA, VQO/patch size/ecosystem networks, OGMA/riparian/WTR verification, cedar management, cultural heritage |
| Deferred aspatial constraints | 4 | dead potential, inventory yield, WBB, remote-area harvest scheduling |
| Not modelled | 4 | AAC partitions, deciduous, listed species, pine mushroom habitat |

The deferred layers are documented, not satisfied. The local dataset contains
the 2026 rationale, 2007 data package, model universe and THLB; the TAP/moose/
grizzly/watershed/VQO/OGMA/riparian/WTR/cedar/cultural layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **7,311** |
| Candidate live volume | **105.22M m³** |
| Candidate area | **189,592 ha** |
| Component bridges | **128** |
| Bridge length | **26.4 km** (max 2.16 km) |
| Spur length | **9,897.8 km** |
| Road components | 131 |
| Mills | 3 |

The 9,898 km of spurs reflects the dispersed block pattern. The 128 component
bridges are straight-line connectors costed as potential road, not surveyed
bridges; route costs are indicative. Transport is 38% of the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 7,311 |
| Options / transport arcs | 7,311 / 21,933 |
| Sawlog production | **4,960,000 m³** |
| Annual live | **496,000 m³/yr** (exact every year) |
| `BC-SAW-1437` | 763,900 m³ total |
| `BC-SAW-352` | 1,790,780 m³ total |
| `BC-SAW-680` | 2,405,320 m³ total |
| Objective | **135,815,157 CAD** |
| Termination | **optimal** |
| Solve time | 4.5 s |
| Build time | 36.3 s |

Mill consumption and destination totals match the targets exactly every year,
with zero inventory carryover.

## Caveats

- The official 2007/2009 THLB layer covers only **49%** of the AFLB and its THLB
  is **35.9% above** the 2026 target; the instance is calibrated to 265,619 ha.
  This is the main land-base caveat.
- The candidate pool excludes **114 scheduled blocks with zero live volume** at
  current age.
- **TAP old-growth deferral areas (21,103 ha) are not excluded**; the plan may
  harvest in areas under voluntary deferral. The exclusion sensitivity is -6.9%.
- **Moose UWR 6-040** was approved in 2025 and was not in the base case; the AAC
  already accounts for a 6.9% overestimate.
- Cedar harvest is a sustainability concern: current harvest is 33,500 m³/yr vs
  about 15,000 m³/yr sustainable; no cedar partition is applied.
- The facility list lacks Burns Lake mills; `BC-SAW-680` (Houston) is a proxy.
- Dead potential (16.3% of green volume), inventory yield overestimate (3.8%),
  WBB (1.5%), and remote-area harvest scheduling are not applied.
- TAP, moose, grizzly, hydrology, VQO, patch size, OGMA/riparian/WTR, cedar and
  cultural heritage are **deferred**, not satisfied.
- AAC partitions, deciduous, listed species, and pine mushroom habitat are
  **not modelled**.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa12_setup/verification.json`
- `runtime/industrial/tsa12_setup/constraint_register.json`
- `data/tsr_reference/tsa-12/kispiox_aac_rationale.pdf`
- `data/tsr_reference/tsa-12/kispiox_data_package_v4.1.pdf`
- `scenarios/industrial/tsa12_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-12/ws4/build/tsa12_tactical/summary.json`

## Next steps

1. Fetch the TSA 12 TAP/moose/grizzly/hydrology/VQO/patch-size/OGMA/riparian/
   WTR/cedar/cultural payloads and apply the deferred constraints.
2. Add dead potential and grade 4 to a full NDY/strategic run.
3. Resolve the partial official THLB layer.
4. Confirm the mill set, especially the Houston proxy.
5. Start the next available TSA using the same runbook.
