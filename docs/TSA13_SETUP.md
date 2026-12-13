# TSA 13 setup — Kootenay Lake

Status: **10-year tactical plan complete**, with the old/non-old partition
enforced. The June 2024 AAC rationale is authoritative; the November 2020 data
package provides layer detail. Note: the bundle's TSA 13 is **Kootenay Lake**,
not Boundary; the previous next-step label was wrong.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 13 — Kootenay Lake |
| Region | South |
| AAC from 2024-06-04 | **550,000 m³/yr** |
| Current AAC before determination | 634,861 m³/yr |
| Base case | 640,000 m³/yr |
| Old-forest maximum | **25,300 m³/yr** (4.6%) |
| Non-old maximum | **524,700 m³/yr** (95.4%) |
| Effective date | 2024-06-04 |
| TSA area | 1,240,904 ha |
| AFLB | 675,024 ha |
| THLB | 168,501 ha |
| Model blocks | 194,930 |
| Base-case scheduled blocks | 61,261 |
| Candidate sample | 20,000 blocks |

The new AAC is 13.4% below the current AAC. The 2024 determination found a net
overestimate of about 11.4% from landings, steep slopes, stand-level
biodiversity and SDM, plus unquantified risks from riparian buffers, domestic
watersheds, cultural heritage, recreation and climate change.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-1288** (Wynndel), **BC-SAW-940** (Salmo), **BC-SAW-904** (Creston), **BC-SAW-915** (Slocan) |
| Live/dead | No live/dead partition; old/non-old forest partitions instead |
| AAC | **550,000 m³/yr** (25,300 old + 524,700 non-old) |
| Old proxy | **age > 140** (conservative; NDT is not in the compiled dataset) |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000 blocks: all 8,639 blocks >140 years plus 11,361 random younger blocks |
| Transport | four-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Old target (m³/yr) | Sawlog target (m³/yr) |
|---|---:|---:|
| `BC-SAW-1288` | **25,300** | 196,022 |
| `BC-SAW-940` | — | 164,111 |
| `BC-SAW-904` | — | 120,804 |
| `BC-SAW-915` | — | 43,763 |
| **Total** | **25,300** | **524,700** |

The old partition is assigned to `BC-SAW-1288` (Wynndel) as an accounting and
routing assumption.

## Constraint register

`docs/TSA13_CONSTRAINTS.md` and
`runtime/industrial/tsa13_setup/constraint_register.json` record the Kootenay
Lake stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 12 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC, old/non-old partition, four mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 9 | TAP old-growth deferrals, grizzly habitat/road density, caribou draft core/matrix, community watersheds, domestic watersheds, VQO/UWR, OGMA/riparian/WTR verification, Qat'muk IPCA, goshawk habitat |
| Deferred aspatial constraints | 7 | landings, additional WTR, steep slopes, SDM, archaeological sites, climate change, managed-stand yield |
| Not modelled | 4 | partial harvesting, carbon, recreation/Dewdney trail, domestic-watershed cap |

The deferred layers are documented, not satisfied. The local dataset contains
the 2024 rationale, 2020 data package, model universe and THLB; the TAP/
grizzly/caribou/watershed/VQO/UWR/OGMA/riparian/WTR/cultural layers are not
local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **12.54M m³** |
| Candidate area | **44,932 ha** |
| Component bridges | **371** |
| Bridge length | **76.5 km** (max 3.59 km) |
| Spur length | **3,903.0 km** |
| Road components | 374 |
| Mills | 4 |

The 371 component bridges are straight-line connectors costed as potential
road, not surveyed bridges; route costs are indicative. Transport is 33% of the
partition objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 54,083 |
| Old-forest production | **253,000 m³** |
| Non-old production | **5,247,000 m³** |
| Total production | **5,500,000 m³** |
| Annual total | **550,000 m³/yr** (25,300 old + 524,700 non-old, exact every year) |
| `BC-SAW-1288` | 2,213,220 m³ total |
| `BC-SAW-940` | 1,641,110 m³ total |
| `BC-SAW-904` | 1,208,040 m³ total |
| `BC-SAW-915` | 437,630 m³ total |
| Objective | **138,640,762 CAD** |
| Termination | **optimal** |
| Solve time | 13.5 s |
| Build time | 537.7 s |

Mill consumption, product totals, and annual harvest are exact, with
effectively zero inventory.

## No-partition sensitivity

The same pool without the old/non-old partition gives an objective of
**130,735,975 CAD** but harvests about **242,509 m³/yr** from stands older than
140 years — 9.6× the 25,300 m³/yr old-forest maximum. Stands older than 250
years contribute 24,302 m³/yr, close to but sometimes above the cap. This is why
the partition-enforced variant is the primary plan.

## Caveats

- **NDT is not in the compiled dataset.** The legal old threshold is >250 years
  for NDT 1/2/4 and >140 years for NDT 3. The plan uses age >140 as a
  conservative proxy, so the true old harvest is at most 25,300 m³/yr, but some
  140–250-year NDT 1/2/4 stands are unnecessarily capped.
- **TAP at-risk old-growth deferral areas (6,404 ha THLB) are not excluded**;
  the plan may harvest in areas under voluntary deferral. The exclusion
  sensitivity is −5.6% short term and −3.8% long term.
- The candidate pool is a 20,000-block sample of 54,553 blocks with positive
  live volume, not the full 61,261-block scheduled universe.
- Grizzly high-priority habitat, caribou draft core/matrix, community and
  domestic watersheds, VQO/UWR, Qat'muk IPCA and goshawk habitat are
  **deferred**, not satisfied.
- Landings (2.8% THLB), additional WTR (8.75% vs 5%), steep slopes (7.2%), SDM
  (0.4%), archaeological sites (28 ha), climate change and managed-stand yield
  are not applied to the tactical plan; the AAC already accounts for the
  quantifiable adjustments.
- The plan uses two products (old and sawlog); species and grade mix are
  aggregated.

## Evidence

- `runtime/industrial/tsa13_setup/verification.json`
- `runtime/industrial/tsa13_setup/constraint_register.json`
- `data/tsr_reference/tsa-13/13ts_ra_2024.pdf`
- `data/tsr_reference/tsa-13/13ts_dpkg_2020_November.pdf`
- `scenarios/industrial/tsa13_tactical/route_summary.json`
- `scenarios/industrial/tsa13_tactical_partition/scenario.yaml`
- `tsa-instances-consistent/tsa-13/ws4/build/tsa13_tactical_partition/out/result.json`
- `tsa-instances-consistent/tsa-13/ws4/build/tsa13_tactical/out/result.json` (sensitivity)

## Next steps

1. Fetch the TSA 13 TAP/grizzly/caribou/watershed/VQO/UWR/OGMA/riparian/WTR/
   cultural payloads and apply the deferred constraints.
2. Resolve the NDT attribute so the partition can use the legal thresholds.
3. Add landings, additional WTR, steep-slope and SDM adjustments to a full
   NDY/strategic run.
4. Confirm the mill set and the old-partition assignment to `BC-SAW-1288`.
5. Start the next available TSA using the same runbook.
