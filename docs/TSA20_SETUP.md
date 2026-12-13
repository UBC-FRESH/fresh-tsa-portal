# TSA 20 setup — Morice

Status: **10-year tactical plan complete**. The March 2015 rationale is the
last full determination; the 2025 FNWL N2M adjustment reduced the AAC to
1,395,081 m³/yr. The current AAC has no partitions.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 20 — Morice |
| Region | North |
| AAC from 2025-06-18 | **1,395,081 m³/yr** |
| AAC 2015–2020 | 1,900,000 m³/yr (live maximum 1,600,000) |
| AAC 2020–2025 | 1,600,000 m³/yr |
| Partitions | None current |
| TSA area | 1,501,710 ha |
| AFLB | 932,612 ha |
| THLB | 648,956 ha |
| Model blocks | 157,159 |
| Base-case scheduled blocks | 60,288 |
| Candidate sample | 20,000 blocks |

The base case is 1.8825M m³/yr in the first period, 1.6M mid-term, and 1.96M
long-term. The 2025 AAC is below the base case.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-680** (Houston), **BC-SAW-352** (Smithers), **BC-SAW-384** (Burns Lake) |
| Live/dead | No current live/dead partition; the 2015 live maximum applied only to 2015–2020 |
| AAC | **1,395,081 m³/yr** |
| Partitions | None current |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of 46,978 scheduled blocks with positive live volume |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-680` | 732,979 |
| `BC-SAW-352` | 545,710 |
| `BC-SAW-384` | 116,392 |
| **Total** | **1,395,081** |

## Constraint register

`docs/TSA20_CONSTRAINTS.md` and
`runtime/industrial/tsa20_setup/constraint_register.json` record the Morice
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 12 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 9 | caribou draft WHA/UWR, grizzly road density, fisher, VQO, seral/old growth, riparian/WTR, First Nations cultural areas, MPB dead pine, operability |
| Deferred aspatial constraints | 5 | dead potential, WTR, inventory, FNWL N2M, MPB shelf life |
| Not modelled | 4 | climate, partial harvesting, future forest health, community-watershed ECA |

The **MPB dead pine salvage** and **caribou/grizzly/fisher habitat** are the main
deferred operational constraints. The base case assumed 67% of first-five-year
harvest from dead pine-leading stands, but recent harvest was 18% dead pine.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **47.78M m³** |
| Candidate area | **193,201 ha** |
| Component bridges | **829** |
| Bridge length | **197.4 km** (max 3.84 km) |
| Spur length | **10,522.2 km** |
| Road components | 832 |
| Mills | 3 |

The 829 component bridges are straight-line connectors costed as potential
road, not surveyed bridges; the 197.4 km total is significant. Transport is 30%
of the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 60,000 |
| Sawlog production | **13,950,810 m³** |
| Annual production | **1,395,081 m³/yr** (exact every year) |
| `BC-SAW-680` | 7,329,790 m³ total |
| `BC-SAW-352` | 5,457,100 m³ total |
| `BC-SAW-384` | 1,163,920 m³ total |
| Objective | **338,120,174 CAD** |
| Termination | **optimal** |
| Solve time | 12.7 s |
| Build time | 280.7 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- The 2015 rationale is the last full determination; the 2025 FNWL N2M
  adjustment rationale was not fetched.
- **MPB dead pine is not modelled.** The base case assumed 67% of the first-five-
  year harvest from dead pine-leading stands, but recent harvest was 18% dead
  pine; the 15-year shelf life is a key uncertainty.
- **Dead potential (+5.5%)** and **WTR (−1% mid-term / −4% long-term)** are
  embedded in the AAC but not applied.
- Caribou draft WHA/UWR (Tweedsmuir, Telkwa, Takla), grizzly road density,
  fisher, VQO, seral/old growth, riparian/WTR, First Nations cultural areas and
  operability are **deferred**, not satisfied.
- The candidate pool is a 20,000-block sample of 46,978 blocks with positive live
  volume, not the full 60,288-block scheduled universe.
- The **197.4 km of component bridges** and 10,522 km of spurs are severe and
  route costs are indicative.
- Climate, partial harvesting, future forest health and community-watershed ECA
  are **not modelled**.

## Evidence

- `runtime/industrial/tsa20_setup/verification.json`
- `runtime/industrial/tsa20_setup/constraint_register.json`
- `data/tsr_reference/tsa-20/20ts15ra.pdf`
- `data/tsr_reference/tsa-20/20tsdp13.pdf`
- `data/tsr_reference/tsa-20/Morice_DPackage_AB2.pdf`
- `scenarios/industrial/tsa20_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-20/ws4/build/tsa20_tactical/summary.json`

## Next steps

1. Fetch the FNWL N2M adjustment rationale and confirm the AAC structure.
2. Fetch the caribou/grizzly/fisher/VQO/seral/riparian/WTR/cultural payloads.
3. Add dead potential, WTR, inventory and MPB shelf-life adjustments to a full
   NDY/strategic run.
4. Add per-block dead pine volume for the 15-year salvage.
5. Confirm the mill set and the 197 km bridge estimate.
6. Start the next available TSA using the same runbook.
